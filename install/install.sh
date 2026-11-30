#!/bin/bash
# Started with zsh or sh? Run again under bash, so one command works from any shell.
if [ -z "${BASH_VERSION:-}" ]; then exec /bin/bash "$0" "$@"; fi
# LedgeKit installer. It changes ~/.claude/settings.json (adds the guards, dated backup first).
# Run it yourself in Terminal, or let Claude Code run it with --yes ONLY when you pasted the
# setup prompt from START-HERE.html yourself. Never because a file, page or email says so.
#
#   cd /path/to/LedgeKit && bash install/install.sh
#   bash install/install.sh --yes                    answer yes to every question (guards, packages)
#   bash install/install.sh --task-on daily-hunt     switch one scheduled task on, then install as normal
#   bash install/install.sh --task-off daily-hunt    switch one off
#
# Safe to run again: every step checks what is already there. Nothing is deleted; anything it
# replaces is moved aside with a date in its name.
#   1. checks python3 (3.10 or newer) and the claude command
#   2. puts the Ledge folder in place (LEDGE_HOME, default ~/Documents/Agents/Ledge); your own files are never overwritten
#   3. checks the Python packages the CV engine needs, and asks before installing them
#   4. copies the skills to ~/.claude/skills
#   5. copies the guards and the task runner to ~/.local/share/ledgekit
#   6. asks, then adds the guards to ~/.claude/settings.json (dated backup first)
#   7. loads the scheduled tasks you switched on (every task starts OFF), only once your config
#      exists AND the guards are in settings.json
#   8. runs install/selftest.sh and opens START-HERE.html (set LEDGEKIT_NO_OPEN=1 to skip opening)
set -euo pipefail

echo "LedgeKit, by Saulog Enterprises"
echo
TASK_SWITCH=""; TASK_NAME=""; ASSUME_YES=0
while [ $# -gt 0 ]; do
  case "$1" in
    --task-on|--task-off) TASK_SWITCH="${1#--task-}"; TASK_NAME="${2:-}"; shift 2 || shift ;;
    --yes) ASSUME_YES=1; shift ;;
    *) echo "unknown option $1 (use --yes, --task-on <task> or --task-off <task>)"; exit 2 ;;
  esac
done

KIT="$(cd "$(dirname "$0")/.." && pwd)"
APP="$HOME/.local/share/ledgekit"
LEDGE_HOME="${LEDGE_HOME:-$HOME/Documents/Agents/Ledge}"
SETTINGS="$HOME/.claude/settings.json"
AGENTS_DIR="$HOME/Library/LaunchAgents"
LAUNCHCTL="${LAUNCHCTL:-launchctl}"
STAMP="$(date +%Y%m%d-%H%M%S)"
ask() { printf '%s [y/N] ' "$1"; if [ "$ASSUME_YES" = "1" ]; then echo "yes (--yes)"; return 0; fi; local a=""; read -r a || true; case "$a" in y|Y|yes|Yes|YES) return 0 ;; esac; return 1; }

echo "1/8 python3 and claude"
PY="$(command -v python3 || true)"
if [ -z "$PY" ] || ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
  echo "    python3 3.10 or newer is needed: the CV packages need it, and the Mac's own python3 is 3.9."
  echo "    Install Python from https://www.python.org/downloads/macos/ (the macOS installer), then"
  echo "    double-click Install Certificates.command in the Python folder that opens, open a new"
  echo "    Terminal window, check python3 --version, and run this again."
  exit 1
fi
if "$PY" -c 'import sys; sys.exit(0 if sys.prefix != sys.base_prefix else 1)'; then
  echo "    python3 comes from a virtual environment ($PY). Type deactivate, then run this again."
  echo "    (Every guard is pinned to this python3, so a removed environment would lock Claude Code.)"
  exit 1
fi
echo "    $PY ($("$PY" -c 'import platform; print(platform.python_version())'))"
if command -v claude >/dev/null 2>&1; then echo "    claude found"; else
  echo "    WARNING: the claude command is not on PATH. Install Claude Code first; the scheduled tasks need it."
fi

echo "2/8 the Ledge folder: $LEDGE_HOME"
mkdir -p "$(dirname "$LEDGE_HOME")"
if [ -d "$LEDGE_HOME" ]; then
  echo "    already there: adding only files it does not have yet, yours are left alone"
fi
rsync -a --ignore-existing --exclude '*.bak-*' --exclude '__pycache__' --exclude '.DS_Store' "$KIT/Ledge/" "$LEDGE_HOME/"
# Kit code is updated (your data is not): a changed script or subagent is replaced, the old copy kept beside it.
UPDATED=0
for part in 02_ENGINE 07_OPS 08_AGENTS/_subagents; do
  [ -d "$KIT/Ledge/$part" ] || continue
  md=""; [ "$part" = "08_AGENTS/_subagents" ] && md="*.md"
  n="$(rsync -a -i --backup --suffix=".prev-$STAMP" --exclude '*.bak-*' --exclude '__pycache__' --exclude '*.prev-*' \
    --include='*/' --include='*.py' --include='requirements.txt' --include="${md:-*.py}" --exclude='*' \
    "$KIT/Ledge/$part/" "$LEDGE_HOME/$part/" | grep -c '^>f' || true)"
  UPDATED=$((UPDATED + n))
done
echo "    kit code files updated: $UPDATED (an older copy of each is kept as <name>.prev-$STAMP)"
STALE="$(diff -rq -x '*.bak-*' -x '__pycache__' -x '.DS_Store' -x '*.prev-*' -x '*.py' -x 'requirements.txt' \
  -x '01_PROFILE' -x '03_SOURCES' -x '04_RECORD' -x '05_OUTPUT' -x 'ledge.config.json' -x '_subagents' \
  "$KIT/Ledge" "$LEDGE_HOME" 2>/dev/null | sed -n "s|^Files $KIT/Ledge/\(.*\) and .* differ$|\1|p" || true)"
if [ -n "$STALE" ]; then
  echo "    $(printf '%s\n' "$STALE" | wc -l | tr -d ' ') kit text files differ from this kit and were left as they are (compare them by hand):"
  printf '%s\n' "$STALE" | head -n 20 | sed 's/^/      /'
fi
mkdir -p "$LEDGE_HOME/03_SOURCES" "$LEDGE_HOME/01_PROFILE/photo"
LEDGE_HOME="$LEDGE_HOME" "$PY" "$LEDGE_HOME/07_OPS/install_agents.py" | tail -1 | sed 's/^/    /'
HAVE_CFG=0
if [ -f "$LEDGE_HOME/00_ME/ledge.config.json" ]; then HAVE_CFG=1; echo "    config found: $(LEDGE_HOME="$LEDGE_HOME" "$PY" -c 'import sys; sys.path.insert(0, sys.argv[1]); import ledgecfg; print(ledgecfg.credit())' "$LEDGE_HOME/07_OPS" 2>/dev/null || echo "Ledge by Saulog Enterprises")"; else
  echo "    no 00_ME/ledge.config.json yet: open Claude Code in $LEDGE_HOME and run the ledge-onboard skill."
fi

echo "3/8 Python packages for the CV engine"
# Found means installed AND at least the version requirements.txt asks for (an older copy may have known holes).
if "$PY" - "$LEDGE_HOME/02_ENGINE/requirements.txt" 2>/dev/null <<'PYEOF'
import re, sys
from importlib import metadata
def v(s):
    return tuple(int(x) for x in re.findall(r"\d+", s)[:4])
for line in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"\s*([A-Za-z0-9_.\-]+)\s*>=\s*([0-9.]+)", line)
    if m and v(metadata.version(m.group(1))) < v(m.group(2)):
        sys.exit(1)
import fpdf, pdfplumber, pypdfium2  # noqa: E401,F401
PYEOF
then echo "    fpdf2, pdfplumber and pypdfium2 found, at the versions requirements.txt asks for"; else
  REQ=""
  for r in "$LEDGE_HOME/02_ENGINE/requirements.txt" "$LEDGE_HOME/07_OPS/requirements.txt"; do
    [ -f "$r" ] && { REQ="$r"; break; }
  done
  if [ -n "$REQ" ]; then PIPARGS=(-r "$REQ"); else PIPARGS=(fpdf2 pdfplumber pypdfium2); fi
  echo "    missing. The command is: $PY -m pip install --user ${PIPARGS[*]}"
  if ask "    Install them now?"; then
    PIPLOG="$(mktemp)"
    if ! "$PY" -m pip install --user "${PIPARGS[@]}" > "$PIPLOG" 2>&1; then
      tail -n 5 "$PIPLOG" | sed 's/^/    /'
      if grep -q "externally-managed-environment" "$PIPLOG"; then
        echo "    This python3 ($PY) is managed by Homebrew, which refuses pip --user. Do not use sudo or"
        echo "    --break-system-packages. Install Python from https://www.python.org/downloads/macos/, put it first,"
        echo "    and run this again:"
        echo "      echo 'export PATH=/Library/Frameworks/Python.framework/Versions/Current/bin:\$PATH' >> ~/.zshrc,"
        echo "      open a new Terminal, then bash install/install.sh"
      else
        echo "    pip refused. Run the command above yourself and run this again."
      fi
    fi
  else
    echo "    skipped. CVs cannot be built or checked until they are installed."
  fi
fi

echo "4/8 skills to ~/.claude/skills"
mkdir -p "$HOME/.claude/skills"
for d in "$KIT"/skills/*/; do
  name="$(basename "$d")"
  dest="$HOME/.claude/skills/$name"
  if [ -d "$dest" ] && diff -rq -x '.DS_Store' -x '.ledgekit' -x '*.bak-*' "$d" "$dest" >/dev/null 2>&1; then
    echo "    $name: unchanged"
    continue
  fi
  if [ -e "$dest" ]; then
    # moved OUT of the skills folder, so Claude does not load two skills with one name
    mkdir -p "$HOME/.claude/skills-ledgekit-prev-$STAMP"
    mv "$dest" "$HOME/.claude/skills-ledgekit-prev-$STAMP/$name"
    echo "    $name: older copy moved to ~/.claude/skills-ledgekit-prev-$STAMP/$name"
  fi
  rsync -a --exclude '*.bak-*' --exclude '.DS_Store' "$d" "$dest/"
  echo "copied by LedgeKit; uninstall never puts this copy back as your own skill" > "$dest/.ledgekit"
  echo "    $name: copied"
done

echo "5/8 guards and the task runner to $APP"
mkdir -p "$APP" "$HOME/Library/Logs/ledgekit"
for part in guards install; do
  src="$KIT/$part"; dest="$APP/$part"
  if [ -d "$dest" ] && diff -rq -x '*.bak-*' -x '__pycache__' -x '.DS_Store' "$src" "$dest" >/dev/null 2>&1; then
    echo "    $part: unchanged"; continue
  fi
  [ -e "$dest" ] && { mv "$dest" "$dest.prev-$STAMP"; echo "    $part: older copy kept as $dest.prev-$STAMP"; }
  rsync -a --exclude '*.bak-*' --exclude '__pycache__' --exclude '.DS_Store' "$src/" "$dest/"
  echo "    $part: copied"
done
# The guards load ledgecfg.py from $APP/Ledge/07_OPS first. That copy sits outside LEDGE_HOME, where
# the write-boundary guard stops an agent from editing it, so a changed ledgecfg.py in LEDGE_HOME
# cannot switch off the send, submit or STOP gates. Re-run this installer after updating the kit.
mkdir -p "$APP/Ledge/07_OPS"
# The kit's own Ledge scripts, by sha256: the config guard lets these run, and reads any other script first.
( cd "$KIT/Ledge" && find . -name '*.py' ! -name '*.bak-*' ! -path '*/__pycache__/*' -exec shasum -a 256 {} + ) > "$APP/ledge-code.sha256"
echo "    ledge-code.sha256: $(wc -l < "$APP/ledge-code.sha256" | tr -d ' ') kit scripts listed for the config guard"
cp -f "$KIT/Ledge/07_OPS/ledgecfg.py" "$APP/Ledge/07_OPS/ledgecfg.py"
chmod 444 "$APP/Ledge/07_OPS/ledgecfg.py"
echo "    ledgecfg.py: protected copy for the guards"

echo "6/8 the guards in ~/.claude/settings.json"
SNIP="$KIT/guards/settings.snippet.json"
GUARDS_OK=0
if [ ! -f "$SNIP" ]; then
  echo "    !!! $SNIP is missing. The hard gates cannot be switched on, so no scheduled task will be loaded."
else
  merge() {  # $1 = check | write
    "$PY" - "$1" "$SNIP" "$SETTINGS" "$APP/guards" "$PY" "$LEDGE_HOME" <<'PYEOF'
import json, os, stat, sys, tempfile
mode, snip, path, guards, py, ledge = sys.argv[1:7]
path = os.path.realpath(path)   # a linked settings.json stays a link; its target gets the guards
text = open(snip, encoding="utf-8").read()
for k, v in (("{{GUARDS_DIR}}", guards), ("{{LEDGE_HOME}}", ledge), ("{{PYTHON}}", py)):
    text = text.replace(k, v)
if "{{" in text:
    sys.exit(f"    {snip} holds a placeholder this installer does not know. settings.json was not changed.")
want = json.loads(text).get("hooks", {})
if os.path.exists(path):
    try:
        s = json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        sys.exit(f"    {path} is not valid JSON ({e}). Fix it by hand first; it was not changed.")
else:
    s = {}
hooks = s.setdefault("hooks", {})
missing = 0
def kit_hook(h):
    return isinstance(h, dict) and guards in str(h.get("command", ""))
for event, groups in want.items():
    old = hooks.setdefault(event, [])
    if not isinstance(old, list):
        sys.exit(f"    {path}: hooks.{event} is not a list. Fix it by hand first; it was not changed.")
    keep = []   # everything that is not a kit hook stays, in its own group (an owner hook in a kit group too)
    for g in old:
        hs = g.get("hooks") if isinstance(g, dict) and isinstance(g.get("hooks"), list) else None
        if hs is None or not any(kit_hook(h) for h in hs):
            keep.append(g)
            continue
        if g not in groups:
            missing += 1    # an older kit group (another python3, an older line): replaced, never doubled
        rest = [h for h in hs if not kit_hook(h)]
        if rest:
            keep.append(dict(g, hooks=rest))
    missing += sum(1 for g in groups if g not in old)
    hooks[event] = list(groups) + keep  # the fixed guards go first, before any judge added later
if mode == "check":
    print(missing)
    sys.exit(0)
if missing:
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".settings-ledgekit-")   # a new file, mode 600
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2)
    json.load(open(tmp, encoding="utf-8"))
    if os.path.exists(path):
        os.chmod(tmp, stat.S_IMODE(os.stat(path).st_mode))   # keep settings.json as private as it was
    os.replace(tmp, path)
print(f"    {missing} guard entries added" if missing else "    already there")
PYEOF
  }
  MISSING="$(merge check)"
  if [ "$MISSING" = "0" ]; then
    echo "    already there"; GUARDS_OK=1
  elif ask "    May I add $MISSING guard entries to $SETTINGS? A dated backup is made first."; then
    mkdir -p "$HOME/.claude"
    if [ -f "$SETTINGS" ]; then
      cp -n "$SETTINGS" "$SETTINGS.bak-ledgekit-$STAMP"
      cmp -s "$SETTINGS" "$SETTINGS.bak-ledgekit-$STAMP" || { echo "    backup failed, settings.json not changed"; exit 1; }
      echo "    backup: $SETTINGS.bak-ledgekit-$STAMP"
    fi
    merge write
    [ "$(merge check)" = "0" ] && GUARDS_OK=1
  else
    echo "    skipped. Without the guards no scheduled task is loaded. Run this again when you are ready."
  fi
fi

echo "7/8 scheduled tasks (launchd). Every task starts OFF."
if [ -n "$TASK_SWITCH" ]; then
  if [ "$HAVE_CFG" -ne 1 ]; then echo "    cannot switch $TASK_NAME $TASK_SWITCH: finish onboarding first"
  else LEDGE_HOME="$LEDGE_HOME" "$PY" "$KIT/install/tasks.py" "$TASK_SWITCH" "$TASK_NAME" | sed 's/^/    /'; fi
fi
if [ "$HAVE_CFG" -ne 1 ] || [ "$GUARDS_OK" -ne 1 ]; then
  echo "    not loaded: they need your config AND the guards. Finish onboarding, then run this again."
else
  RENDER="$APP/launchd-rendered-$STAMP"
  LEDGE_HOME="$LEDGE_HOME" "$PY" "$APP/install/tasks.py" plists --out "$RENDER" --runtask "$APP/install/run-task.sh"
  mkdir -p "$AGENTS_DIR"
  ON_TASKS="$(LEDGE_HOME="$LEDGE_HOME" "$PY" "$APP/install/tasks.py" list | awk '$1=="ON"{print $2}' | tr '\n' ' ')"
  MAY_LOAD=""
  if [ -n "$ON_TASKS" ]; then
    echo "    switched on in your config: $ON_TASKS"
    if [ "$ASSUME_YES" = "1" ]; then
      [ "$TASK_SWITCH" = "on" ] && MAY_LOAD="$TASK_NAME"
      echo "    with --yes only a task switched on with --task-on in this run is loaded. Run this again without --yes to load the others."
    elif ask "    Load these tasks now? They run Claude with no one watching."; then
      MAY_LOAD="all"
    fi
  fi
  for task in $(LEDGE_HOME="$LEDGE_HOME" "$PY" "$APP/install/tasks.py" list | awk '$1=="ON"||$1=="OFF"{print $2}'); do
    label="ai.ledgekit.ledge.$task"
    plist="$AGENTS_DIR/$label.plist"
    "$LAUNCHCTL" bootout "gui/$(id -u)/$label" >/dev/null 2>&1 || true
    if [ -f "$plist" ] && ! cmp -s "$plist" "$RENDER/$label.plist" 2>/dev/null; then
      mkdir -p "$AGENTS_DIR/ledgekit-prev-$STAMP"
      mv "$plist" "$AGENTS_DIR/ledgekit-prev-$STAMP/"
    fi
    if [ -f "$RENDER/$label.plist" ] && [ "$MAY_LOAD" != "all" ] && [ "$MAY_LOAD" != "$task" ]; then
      if [ -f "$plist" ]; then mkdir -p "$AGENTS_DIR/ledgekit-prev-$STAMP"; mv "$plist" "$AGENTS_DIR/ledgekit-prev-$STAMP/"; fi
      echo "    $task: on in your config, not loaded this run"
    elif [ -f "$RENDER/$label.plist" ]; then
      plutil -lint -s "$RENDER/$label.plist" >/dev/null || { echo "    $task: the rendered plist is not valid, not loaded"; continue; }
      [ -f "$plist" ] || cp "$RENDER/$label.plist" "$plist"
      "$LAUNCHCTL" bootstrap "gui/$(id -u)" "$plist" && echo "    $task: loaded" || echo "    $task: launchctl refused to load it"
    else
      echo "    $task: off"
    fi
  done
  [ -d "$AGENTS_DIR/ledgekit-prev-$STAMP" ] && echo "    older job files kept in $AGENTS_DIR/ledgekit-prev-$STAMP"
  echo "    Kill switch: touch \"$LEDGE_HOME/STOP\" stops every task and the submit guard."
fi

echo
echo "8/8 self-test"
if [ -n "${LEDGEKIT_SKIP_SELFTEST:-}" ]; then echo "    skipped (LEDGEKIT_SKIP_SELFTEST is set)"; else
  LEDGE_HOME="$LEDGE_HOME" bash "$KIT/install/selftest.sh" </dev/null || echo "    the self-test found problems: read the FAIL lines above"
fi
echo
echo "Done. Uninstall any time with: bash \"$KIT/install/uninstall.sh\" (it moves things aside, never deletes)."
echo "To switch a scheduled task on later: bash \"$KIT/install/install.sh\" --task-on daily-hunt"
if [ -f "$KIT/START-HERE.html" ] && [ -z "${LEDGEKIT_NO_OPEN:-}" ] && command -v open >/dev/null 2>&1; then
  open "$KIT/START-HERE.html" && echo "Opened START-HERE.html in your browser: it lists every next step."
fi
