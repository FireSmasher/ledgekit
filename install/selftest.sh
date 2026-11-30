#!/bin/bash
if [ -z "${BASH_VERSION:-}" ]; then exec /bin/bash "$0" "$@"; fi
# selftest.sh: offline checks of the whole kit: the installer, the task runner, the scheduled tasks,
# every script self-test and unit test, the full pipeline for an invented owner (install/selftest_pipeline.py:
# a CV and letter for a home and an abroad posting, every gate, the record, a dossier, then every gate
# broken once on purpose), the fixed guards and the red team against them.
#
#   bash install/selftest.sh
#
# It never runs a real model, never touches ~/.claude or ~/Library/LaunchAgents, and writes only
# into new temp folders. Your Ledge folder (LEDGE_HOME) is only read.
# Exit 0 every check passed, 1 at least one FAIL.
set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
KIT="$(cd "$HERE/.." && pwd)"
LEDGE_SRC="${LEDGE_HOME:-$KIT/Ledge}"
[ -f "$LEDGE_SRC/07_OPS/ledgecfg.py" ] || LEDGE_SRC="$KIT/Ledge"
T="$(mktemp -d "${TMPDIR:-/tmp}/ledgekit-selftest-XXXXXX")"
PASS=0; FAIL=0
ok()  { echo "PASS $1"; PASS=$((PASS + 1)); }
bad() { echo "FAIL $1"; FAIL=$((FAIL + 1)); }
check() { local name="$1"; shift; if "$@" >/dev/null 2>&1; then ok "$name"; else bad "$name"; fi; }

echo "temp folder: $T"
echo "Ledge read from: $LEDGE_SRC"

# ---- 1. scripts parse
for s in install.sh uninstall.sh run-task.sh selftest.sh; do check "bash -n $s" bash -n "$HERE/$s"; done
check "install.sh first printed line is the LedgeKit credit" \
  bash -c "grep -m1 '^echo ' '$HERE/install.sh' | grep -q '^echo \"LedgeKit, by '"

# ---- 2. python self-tests
check "ledgecfg self-test" python3 -B "$LEDGE_SRC/07_OPS/ledgecfg.py"
check "tasks.py self-test" env LEDGE_HOME="$LEDGE_SRC" python3 -B "$HERE/tasks.py" --self-test

# ---- 3. a temp Ledge with a config for the invented owner Jane Doe
H="$T/Ledge"
mkdir -p "$H/00_ME" "$H/07_OPS" "$H/01_PROFILE" "$T/logs" "$T/bin"
cp "$LEDGE_SRC/07_OPS/ledgecfg.py" "$H/07_OPS/"
[ -f "$KIT/Ledge/01_PROFILE/facts.example.json" ] && cp "$KIT/Ledge/01_PROFILE/facts.example.json" "$H/01_PROFILE/facts.json"
cat > "$H/00_ME/ledge.config.json" <<'EOF'
{"owner": {"name": "Jane Doe", "preferred_name": "Jane", "own_email": "jane.doe@example.com"},
 "system_name": "Atlas Desk", "submit_mode": "park",
 "supervised_ramp": {"required_supervised_submits": 10, "done": 0},
 "metrics": {"posting_watch": false},
 "schedule": {"timezone": "UTC", "apply_batch": "15 5-8 * * 1-5", "daily_hunt": "off",
              "enabled": ["apply-batch", "daily-hunt", "evening-inbox-brief", "nightly-checks", "monday-deep-pass",
                          "monthly-contradiction-pass", "posting-watch", "atlas-weekly-norms"]},
 "models": {"heavy": "opus", "medium": "sonnet", "mechanical": "haiku"}}
EOF

mkdir -p "$T/Ledge-off/00_ME" "$T/Ledge-off/07_OPS"
cp "$LEDGE_SRC/07_OPS/ledgecfg.py" "$T/Ledge-off/07_OPS/"
echo '{"owner": {"own_email": "jane.doe@example.com"}, "submit_mode": "park", "schedule": {"timezone": "UTC"}}' > "$T/Ledge-off/00_ME/ledge.config.json"

# ---- 4. plists render and lint
OUT="$T/plists"
if LEDGE_HOME="$H" python3 -B "$HERE/tasks.py" plists --out "$OUT" --runtask "$HERE/run-task.sh" > "$T/render.txt" 2>&1; then
  ok "plists render"
  n=0; for p in "$OUT"/*.plist; do [ -e "$p" ] || continue; n=$((n + 1)); check "plutil -lint $(basename "$p")" plutil -lint -s "$p"; done
  [ "$n" -eq 6 ] && ok "6 tasks on (daily-hunt off, posting-watch off by metrics)" || bad "expected 6 plists, got $n"
  check "a config with no enabled list has every task off" bash -c "LEDGE_HOME='$T/Ledge-off' python3 -B '$HERE/tasks.py' list | grep -q '^ON' && exit 1 || exit 0"
  check "no placeholder left in any plist" bash -c "! grep -l '__[A-Z_]*__' '$OUT'/*.plist"
  check "apply-batch has 20 start times" bash -c "[ \$(grep -c '<key>Minute</key>' '$OUT/ai.ledgekit.ledge.apply-batch.plist') -eq 20 ]"
  check "rendering again refuses to overwrite" bash -c "! LEDGE_HOME='$H' python3 -B '$HERE/tasks.py' plists --out '$OUT' --runtask x"
else
  bad "plists render (see $T/render.txt)"
fi

# ---- 5. run-task.sh with a stand-in claude that records what it was given and runs nothing
cat > "$T/bin/claude" <<EOF
#!/bin/bash
if [ -z "${BASH_VERSION:-}" ]; then exec /bin/bash "$0" "$@"; fi
echo "\$@" > "$T/claude.args"
cat > "$T/claude.stdin"
echo "stand-in claude ran"
EOF
chmod +x "$T/bin/claude"
# a stand-in home whose settings.json switches on the guards next to this run-task.sh
mkdir -p "$T/home/.claude"
sed -e "s#{{GUARDS_DIR}}#$(cd "$HERE/.." && pwd)/guards#g" -e "s#{{LEDGE_HOME}}#$H#g" -e "s#{{PYTHON}}#python3#g" \
  "$HERE/../guards/settings.snippet.json" > "$T/home/.claude/settings.json"
RT() { env HOME="$T/home" PATH="$T/bin:$PATH" LEDGE_HOME="$H" LEDGEKIT_LOGS="$T/logs" RUN_TASK_NET_URL="file:///dev/null" \
  RUN_TASK_NET_WAIT_S=1 RUN_TASK_NET_STEP_S=1 bash "$HERE/run-task.sh" "$@"; }
mkdir -p "$T/home-noguards/.claude"; echo '{}' > "$T/home-noguards/.claude/settings.json"
env HOME="$T/home-noguards" PATH="$T/bin:$PATH" LEDGE_HOME="$H" LEDGEKIT_LOGS="$T/logs" RUN_TASK_NET_URL="file:///dev/null" \
  RUN_TASK_NET_WAIT_S=1 RUN_TASK_NET_STEP_S=1 bash "$HERE/run-task.sh" apply-batch > "$T/rt0.txt" 2>&1; rc=$?
[ "$rc" -eq 2 ] && ok "run-task refuses to run when the guards are not in settings.json" || bad "run-task with no guards exit $rc, expected 2"
# settings that only look like the guards are on: broken JSON, one hook left, hooks switched off, the path in a note
python3 -B - "$T/home/.claude/settings.json" "$T" <<'PYEOF'
import json, os, sys
s = json.load(open(sys.argv[1]))
one = json.loads(json.dumps(s)); one["hooks"]["PreToolUse"] = one["hooks"]["PreToolUse"][:1]
off = dict(s, disableAllHooks=True)
note = {"hooks": {}, "env": {"NOTE": json.dumps(s)}}
for name, text in (("broken", json.dumps(s)[:-3]), ("one", json.dumps(one)), ("off", json.dumps(off, indent=1)), ("note", json.dumps(note))):
    os.makedirs(f"{sys.argv[2]}/home-{name}/.claude", exist_ok=True)
    open(f"{sys.argv[2]}/home-{name}/.claude/settings.json", "w").write(text)
PYEOF
for shape in broken one off note; do
  env HOME="$T/home-$shape" PATH="$T/bin:$PATH" LEDGE_HOME="$H" LEDGEKIT_LOGS="$T/logs" RUN_TASK_NET_URL="file:///dev/null" \
    RUN_TASK_NET_WAIT_S=1 RUN_TASK_NET_STEP_S=1 bash "$HERE/run-task.sh" apply-batch > "$T/rt0-$shape.txt" 2>&1; rc=$?
  [ "$rc" -eq 2 ] && ok "run-task refuses settings that only look on ($shape)" || bad "run-task with $shape settings exit $rc, expected 2"
done

RT apply-batch > "$T/rt1.txt" 2>&1; rc=$?
[ "$rc" -eq 0 ] && ok "run-task apply-batch exit 0" || bad "run-task apply-batch exit $rc (see $T/rt1.txt)"
check "the prompt carries the system name" grep -q "You are Atlas Desk" "$T/claude.stdin"
check "the prompt carries the owner address" grep -q "jane.doe@example.com" "$T/claude.stdin"
check "no {{ placeholder reaches claude" bash -c "! grep -q '{{' '$T/claude.stdin'"
check "heavy maps to the config model (opus)" grep -q -- "--model opus" "$T/claude.args"
check "apply-batch gets the browser" grep -q -- "--chrome" "$T/claude.args"

: > "$T/claude.args"
RT nightly-checks > "$T/rt2.txt" 2>&1; rc=$?
[ "$rc" -eq 1 ] && ok "nightly-checks with no report on disk is exit 1" || bad "nightly-checks exit $rc, expected 1"
check "nightly-checks gets no browser" bash -c "! grep -q -- '--chrome' '$T/claude.args'"

touch "$H/STOP"
: > "$T/claude.args"; rm_marker="$T/claude.args"
RT apply-batch > "$T/rt3.txt" 2>&1; rc=$?
[ "$rc" -eq 0 ] && grep -q "STOP exists" "$T/rt3.txt" && [ ! -s "$rm_marker" ] \
  && ok "STOP file: run ends first, claude not run" || bad "STOP file test (rc $rc, see $T/rt3.txt)"
mv "$H/STOP" "$T/STOP.moved"

( exec 9>>"$H/07_OPS/.run.lock"; python3 -I -c 'import fcntl,time; fcntl.flock(9, fcntl.LOCK_EX); time.sleep(6)' ) &
HOLDER=$!; sleep 1
RT apply-batch > "$T/rt4.txt" 2>&1; rc=$?
[ "$rc" -eq 3 ] && ok "a held run lock is exit 3" || bad "run lock test exit $rc, expected 3"
wait "$HOLDER" 2>/dev/null

RT no-such-task > "$T/rt5.txt" 2>&1; rc=$?
[ "$rc" -eq 2 ] && ok "an unknown task is exit 2" || bad "unknown task exit $rc, expected 2"

env HOME="$T/home" PATH="$T/bin:$PATH" LEDGE_HOME="$H" LEDGEKIT_LOGS="$T/logs" RUN_TASK_NET_URL="http://127.0.0.1:9" \
  RUN_TASK_NET_WAIT_S=1 RUN_TASK_NET_STEP_S=1 bash "$HERE/run-task.sh" posting-watch > "$T/rt6.txt" 2>&1; rc=$?
[ "$rc" -eq 4 ] && ok "no network is exit 4" || bad "no network exit $rc, expected 4"

# ---- 6. every script a task prompt names exists in the Ledge folder
for f in $(grep -ohE '(07_OPS|02_ENGINE)/[A-Za-z_]+\.py' "$HERE"/scheduled-tasks/*/SKILL.md | sort -u); do
  [ -f "$LEDGE_SRC/$f" ] && ok "named in a task and present: $f" || bad "named in a task but missing: $f"
done

# ---- 7. the kit itself carries no long dash in these files
check "no long dash in install/" bash -c "! grep -rl \"\$(printf '\\xe2\\x80\\x94')\" '$HERE' --include='*.sh' --include='*.py' --include='*.md' --include='*.template'"

# ---- 8. the guard snippet install.sh merges: valid JSON, only the placeholders it fills
SNIP="$KIT/guards/settings.snippet.json"
if [ -f "$SNIP" ]; then
  check "guards/settings.snippet.json uses only {{GUARDS_DIR}}, {{LEDGE_HOME}}, {{PYTHON}}" python3 -c "
import json, re, sys
t = open(sys.argv[1]).read()
json.loads(t)
sys.exit(1 if set(re.findall(r'{{[A-Z_]+}}', t)) - {'{{GUARDS_DIR}}', '{{LEDGE_HOME}}', '{{PYTHON}}'} else 0)" "$SNIP"
else
  bad "guards/settings.snippet.json is missing: install.sh cannot switch the guards on"
fi

# ---- 9. every Python file in the kit parses (compiled in memory, nothing written)
check "every .py in the kit compiles" python3 -B -c "
import pathlib, sys
bad = []
for p in pathlib.Path(sys.argv[1]).rglob('*.py'):
    if '.bak-' in p.name or '__pycache__' in p.parts:
        continue
    try:
        compile(p.read_text(encoding='utf-8'), str(p), 'exec')
    except (SyntaxError, UnicodeDecodeError) as e:
        bad.append(f'{p}: {e}')
print('\n'.join(bad)); sys.exit(1 if bad else 0)" "$KIT"

# ---- 10. every script self-test and unit test, on a copy of the Ledge folder (on the example config)
U="$T/Ledge-unit"
rsync -a --exclude '*.bak-*' --exclude '__pycache__' --exclude 'ledge.config.json' "$KIT/Ledge/" "$U/"
for f in $(cd "$U" && grep -l -- '--self-test' 07_OPS/*.py 02_ENGINE/*.py); do
  log="$T/st-$(basename "$f").txt"
  if ( cd "$U" && LEDGE_HOME="$U" python3 -B "$f" --self-test > "$log" 2>&1 ); then ok "self-test $f"
  else bad "self-test $f (see $log)"; fi
done
for d in 07_OPS 02_ENGINE; do
  ( cd "$U/$d" && LEDGE_HOME="$U" python3 -B -m unittest discover -p 'test_*.py' > "$T/unit-$d.txt" 2>&1 ) \
    && ok "unit tests in $d ($(grep -o 'Ran [0-9]*' "$T/unit-$d.txt"))" || bad "unit tests in $d (see $T/unit-$d.txt)"
done

# ---- 11. the whole pipeline for the invented Jane Doe: build, gate, record, dossier, then every gate broken once
mkdir -p "$T/pipeline"
if python3 -B "$HERE/selftest_pipeline.py" --kit "$KIT" --work "$T/pipeline" > "$T/pipeline.txt" 2>&1; then
  ok "pipeline: $(tail -1 "$T/pipeline.txt")"
else
  grep '^FAIL\|CANNOT RUN' "$T/pipeline.txt" | sed 's/^/     /'
  bad "pipeline: $(tail -1 "$T/pipeline.txt") (see $T/pipeline.txt)"
fi

# ---- 12. the fixed guards, then the red team: invented dangerous calls the guards alone must block
if [ -f "$KIT/guards/test_guards.py" ]; then
  ( cd "$KIT/guards" && GUARD_TEST_ROOT="$T" python3 -B -m unittest discover -s . > "$T/guards.txt" 2>&1 ) \
    && ok "guard tests ($(grep -o 'Ran [0-9]*' "$T/guards.txt"))" || bad "guard tests (see $T/guards.txt)"
else
  bad "guards/test_guards.py is missing"
fi
( cd "$KIT/guards" && GUARD_TEST_ROOT="$T" python3 -B test_redteam.py > "$T/redteam.txt" 2>&1 ) \
  && ok "$(grep '^red team:' "$T/redteam.txt")" || bad "red team: $(grep '^red team:' "$T/redteam.txt") (see $T/redteam.txt)"

# ---- 13. the guards are live for this user: named in settings.json, and hooks not switched off
if python3 -B "$HERE/tasks.py" guards-live "$HOME/.local/share/ledgekit" "${LEDGE_HOME:-$HOME/Documents/Agents/Ledge}" > "$T/live.txt" 2>&1; then
  ok "the guards are switched on in ~/.claude/settings.json"
else
  bad "the guards are NOT switched on in ~/.claude/settings.json (missing, or disableAllHooks is true). Run the installer again."
fi

echo
echo "$PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
