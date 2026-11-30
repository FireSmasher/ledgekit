#!/bin/bash
if [ -z "${BASH_VERSION:-}" ]; then exec /bin/bash "$0" "$@"; fi
# LedgeKit uninstaller. Run it yourself in Terminal.
#
#   bash install/uninstall.sh
#
# It stops and moves aside; it never deletes. Your Ledge folder (profile, CVs, record) is not touched.
#   1. unloads every Ledge scheduled task and moves its job file to ~/Library/LaunchAgents/ledgekit-removed-<time>/
#   2. asks, then takes the Ledge guards out of ~/.claude/settings.json (dated backup first)
#   3. asks, then moves the kit's skills out of ~/.claude/skills to ~/.claude/skills-ledgekit-removed-<time>/
#   4. moves ~/.local/share/ledgekit to ~/.local/share/ledgekit.removed-<time>
set -euo pipefail
# Refuses plain piped input. This is not a wall against an agent (a pseudo terminal gets past it);
# what stops an agent is the floor guard, which refuses this script once a Ledge config exists.
[ -t 0 ] || { echo "Run this yourself in Terminal: bash install/uninstall.sh"; exit 1; }

KIT="$(cd "$(dirname "$0")/.." && pwd)"
APP="$HOME/.local/share/ledgekit"
SETTINGS="$HOME/.claude/settings.json"
AGENTS_DIR="$HOME/Library/LaunchAgents"
LAUNCHCTL="${LAUNCHCTL:-launchctl}"
STAMP="$(date +%Y%m%d-%H%M%S)"
ask() { printf '%s [y/N] ' "$1"; local a=""; read -r a || true; case "$a" in y|Y|yes|Yes|YES) return 0 ;; esac; return 1; }

echo "1/4 scheduled tasks"
found=0
for plist in "$AGENTS_DIR"/ai.ledgekit.ledge.*.plist; do
  [ -e "$plist" ] || continue
  found=1
  label="$(basename "$plist" .plist)"
  "$LAUNCHCTL" bootout "gui/$(id -u)/$label" >/dev/null 2>&1 || true
  mkdir -p "$AGENTS_DIR/ledgekit-removed-$STAMP"
  mv "$plist" "$AGENTS_DIR/ledgekit-removed-$STAMP/"
  echo "    $label: unloaded, moved aside"
done
[ "$found" -eq 1 ] || echo "    none loaded"

echo "2/4 guards in $SETTINGS"
if [ -f "$SETTINGS" ] && grep -q "$APP/guards" "$SETTINGS"; then
  if ask "    Take the Ledge guards out of settings.json? A dated backup is made first."; then
    cp -n "$SETTINGS" "$SETTINGS.bak-ledgekit-uninstall-$STAMP"
    cmp -s "$SETTINGS" "$SETTINGS.bak-ledgekit-uninstall-$STAMP" || { echo "    backup failed, not changed"; exit 1; }
    python3 - "$SETTINGS" "$APP/guards" "$SETTINGS.bak-ledgekit-uninstall-$STAMP" <<'PYEOF'
import json, os, stat, sys
path, guards, backup = sys.argv[1:4]
path = os.path.realpath(path)   # a linked settings.json stays a link; its target is changed
s = json.load(open(path, encoding="utf-8"))
gone = 0
for event, groups in list((s.get("hooks") or {}).items()):
    keep = []
    for g in groups:
        hs = g.get("hooks") if isinstance(g, dict) and isinstance(g.get("hooks"), list) else None
        rest = [h for h in hs if not (isinstance(h, dict) and guards in str(h.get("command", "")))] if hs else hs
        gone += len(hs or []) - len(rest or [])
        if rest is None or rest:   # an owner hook in a kit group stays; only an emptied kit group goes
            keep.append(g if rest is hs else dict(g, hooks=rest))
    s["hooks"][event] = keep
tmp = path + ".tmp-ledgekit"
with open(tmp, "w", encoding="utf-8") as f:
    json.dump(s, f, indent=2)
json.load(open(tmp, encoding="utf-8"))
os.chmod(tmp, stat.S_IMODE(os.stat(path).st_mode))   # keep settings.json as private as it was
os.replace(tmp, path)
print(f"    {gone} guard entries taken out; backup {backup}")
PYEOF
  else echo "    left in place"; fi
else echo "    none found"; fi

echo "3/4 skills"
if ask "    Move the kit's skills out of ~/.claude/skills?"; then
  moved=0
  for d in "$HOME"/.claude/skills/*/; do
    [ -f "$d/.ledgekit" ] || continue    # the mark install.sh leaves in every skill it copies
    name="$(basename "$d")"
    mkdir -p "$HOME/.claude/skills-ledgekit-removed-$STAMP"
    mv "$HOME/.claude/skills/$name" "$HOME/.claude/skills-ledgekit-removed-$STAMP/"
    moved=$((moved + 1))
    echo "    $name: moved to ~/.claude/skills-ledgekit-removed-$STAMP/"
    # the owner's own skill of the same name, moved aside by an install, goes back (newest first)
    prev="$(ls -d "$HOME"/.claude/skills-ledgekit-prev-*/"$name" 2>/dev/null | sort | tail -1 || true)"
    if [ -n "$prev" ] && [ ! -e "$HOME/.claude/skills/$name" ] && [ ! -e "$prev/.ledgekit" ] && ! grep -qs "Ledge" "$prev/SKILL.md"; then
      mv "$prev" "$HOME/.claude/skills/$name"
      echo "    $name: your own skill put back from $prev"
    fi
  done
  [ "$moved" -gt 0 ] || echo "    WARNING: no skill with the LedgeKit mark (.ledgekit) was found in ~/.claude/skills. Check that folder by hand."
else echo "    left in place"; fi

echo "4/4 $APP"
# While settings.json still runs the guards from here, moving them would make every hook fail and lock Claude Code.
if [ -f "$SETTINGS" ] && grep -q "$APP/guards" "$SETTINGS"; then
  echo "    kept: settings.json still points at the guards here (say yes at step 2 to take them out first)"
elif [ -d "$APP" ]; then mv "$APP" "$APP.removed-$STAMP"; echo "    moved to $APP.removed-$STAMP"; else echo "    not there"; fi

echo
echo "Done. Nothing was deleted, and your Ledge folder is untouched."
echo "Still on this Mac: your Ledge folder (${LEDGE_HOME:-$HOME/Documents/Agents/Ledge}) with its .claude/agents subagents."
