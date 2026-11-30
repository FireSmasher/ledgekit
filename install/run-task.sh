#!/bin/bash
# run-task.sh: runs one Ledge scheduled task. launchd calls it; you can too.
#
#   bash run-task.sh <task>        <task> is a folder in scheduled-tasks/ next to this script
#
# In order, and each step stops the run on its own:
#   1. the kill switch: a file named STOP in the Ledge folder ends the run before anything else (exit 0)
#   2. setup: the task's SKILL.md, the Ledge folder and ledgecfg.py must exist (exit 2, a setup fault)
#   3. the network: waits up to 30 minutes for it (exit 4, claude was not run)
#   4. the run lock: one task at a time; another run holding it is a correct skip (exit 3)
#   5. claude -p with the task's prompt, in the Ledge folder, at most 40 minutes of wall clock
#   6. verify_path: a task that names a report file and exits 0 without writing it becomes exit 1
# Logs: ~/Library/Logs/ledgekit/<task>/<time>.out.log, .err.log and .exit (the exit code).
set -euo pipefail

TASK_NAME="${1:?usage: run-task.sh <task-name> [python3 path]}"
# launchd passes the installer's python3 (the one the guards are pinned to), so no python3 on PATH is used.
PY="${2:-$(command -v python3)}"
HERE="$(cd "$(dirname "$0")" && pwd)"
LEDGE_HOME="${LEDGE_HOME:-$HOME/Documents/Agents/Ledge}"
LOG_DIR="${LEDGEKIT_LOGS:-$HOME/Library/Logs/ledgekit}/$TASK_NAME"
mkdir -p "$LOG_DIR"
STAMP="$(date +%Y-%m-%dT%H-%M-%S)"
finish() { echo "$1" > "$LOG_DIR/$STAMP.exit"; exit "$1"; }

# 1. Kill switch, first of all.
if [ -e "$LEDGE_HOME/STOP" ]; then
  echo "run-task.sh: $TASK_NAME not started: $LEDGE_HOME/STOP exists (the kill switch). Move that file away to start again." \
    | tee "$LOG_DIR/$STAMP.out.log" >&2
  finish 0
fi

# 2. Setup.
SKILL_FILE="$HERE/scheduled-tasks/$TASK_NAME/SKILL.md"
for need in "$SKILL_FILE" "$LEDGE_HOME/07_OPS/ledgecfg.py" "$HERE/tasks.py"; do
  if [ ! -f "$need" ]; then
    echo "CANNOT RUN: $need does not exist. Setup fault, not a finding." | tee "$LOG_DIR/$STAMP.out.log" >&2
    finish 2
  fi
done
# The task runs claude with no one watching, so the guards must still be switched on in settings.json.
SETTINGS_FILE="$HOME/.claude/settings.json"
# Read as JSON, not searched as text: every guard must be a PreToolUse hook and no settings file may switch hooks off.
if ! LIVE="$(LEDGE_HOME="$LEDGE_HOME" "$PY" -I -B "$HERE/tasks.py" guards-live "$(cd "$HERE/.." && pwd)" "$LEDGE_HOME" 2>&1)"; then
  echo "CANNOT RUN: the guards are not live in $SETTINGS_FILE ($LIVE). Run the installer again." | tee "$LOG_DIR/$STAMP.out.log" >&2
  finish 2
fi
# No owner config means onboarding is not finished, so no task may run.
if [ ! -f "$LEDGE_HOME/00_ME/ledge.config.json" ]; then
  echo "CANNOT RUN: $LEDGE_HOME/00_ME/ledge.config.json does not exist. Finish onboarding first." | tee "$LOG_DIR/$STAMP.out.log" >&2
  finish 2
fi
command -v claude >/dev/null 2>&1 || { echo "CANNOT RUN: the claude command is not on PATH." | tee "$LOG_DIR/$STAMP.out.log" >&2; finish 2; }
set +e
PROMPT_ALL="$(LEDGE_HOME="$LEDGE_HOME" "$PY" -I -B "$HERE/tasks.py" prompt "$TASK_NAME" 2>> "$LOG_DIR/$STAMP.err.log")"
RC=$?
set -e
if [ "$RC" -ne 0 ]; then
  echo "CANNOT RUN: tasks.py prompt $TASK_NAME exit $RC (see $LOG_DIR/$STAMP.err.log)." | tee "$LOG_DIR/$STAMP.out.log" >&2
  finish 2
fi
HEAD_LINE="$(printf '%s\n' "$PROMPT_ALL" | head -n 1)"
PROMPT="$(printf '%s\n' "$PROMPT_ALL" | tail -n +2)"
MODEL="$(printf '%s' "$HEAD_LINE" | sed -n 's/.*model=\([^ ]*\).*/\1/p')"
CHROME="$(printf '%s' "$HEAD_LINE" | sed -n 's/.*chrome=\([^ ]*\).*/\1/p')"
VERIFY_TEMPLATE="$(printf '%s' "$HEAD_LINE" | sed -n 's/.*verify_path=\(.*\)$/\1/p')"
cd "$LEDGE_HOME"

# 3. Network.
NET_URL="${RUN_TASK_NET_URL:-https://api.anthropic.com}"
NET_WAIT_S="${RUN_TASK_NET_WAIT_S:-1800}"
NET_STEP_S="${RUN_TASK_NET_STEP_S:-10}"
NET_T0=$SECONDS
until /usr/bin/curl -sS -m 5 -o /dev/null "$NET_URL" 2>/dev/null; do
  if [ $((SECONDS - NET_T0)) -ge "$NET_WAIT_S" ]; then
    echo "run-task.sh: $TASK_NAME not started, no network: $NET_URL unreachable for $((SECONDS - NET_T0)) s. claude was not run." \
      | tee "$LOG_DIR/$STAMP.out.log" >&2
    finish 4
  fi
  sleep "$NET_STEP_S"
done

# 4. Run lock. flock on a file this shell keeps open: the lock ends when the run ends, even after a
#    crash, so there is never a stale lock to clean up.
LOCK_FILE="$LEDGE_HOME/07_OPS/.run.lock"
exec 9>>"$LOCK_FILE"
if ! "$PY" -I -c 'import fcntl; fcntl.flock(9, fcntl.LOCK_EX | fcntl.LOCK_NB)' 2>/dev/null; then
  echo "run-task.sh: $TASK_NAME skipped: another Ledge task holds the run lock. A correct skip." | tee "$LOG_DIR/$STAMP.out.log" >&2
  finish 3
fi

# 5. Claude. launchd's soft open-file limit (256) is too low for claude.
ulimit -n 65536 2>/dev/null || ulimit -n 10240 2>/dev/null || true
ARGS=(-p --permission-mode auto --model "${MODEL:-sonnet}")
[ "$CHROME" = "true" ] && ARGS+=(--chrome)
RUN_MAX_S="${RUN_TASK_MAX_S:-2400}"
set +e
printf '%s\n' "$PROMPT" | claude "${ARGS[@]}" > "$LOG_DIR/$STAMP.out.log" 2>> "$LOG_DIR/$STAMP.err.log" &
CLAUDE_PID=$!
( T0=$(date +%s)
  while kill -0 "$CLAUDE_PID" 2>/dev/null; do
    if [ $(( $(date +%s) - T0 )) -ge "$RUN_MAX_S" ]; then
      echo "run-task.sh: $TASK_NAME passed ${RUN_MAX_S}s, stopping claude (pid $CLAUDE_PID)." >> "$LOG_DIR/$STAMP.err.log"
      kill -TERM "$CLAUDE_PID" 2>/dev/null; sleep 10; kill -KILL "$CLAUDE_PID" 2>/dev/null
      break
    fi
    sleep 15
  done ) 9>&- &
WATCH_PID=$!
wait "$CLAUDE_PID"
RC=$?
kill "$WATCH_PID" 2>/dev/null || true
set -e

# 6. A named report that did not land is not a success. {DATE} is today as DDMON, e.g. 09SEP.
if [ -n "$VERIFY_TEMPLATE" ] && [ "$RC" -eq 0 ]; then
  VERIFY_PATH="${VERIFY_TEMPLATE//\{DATE\}/$(date +%d%b | tr '[:lower:]' '[:upper:]')}"
  if [ ! -s "$LEDGE_HOME/$VERIFY_PATH" ]; then
    echo "run-task.sh: exit was 0 but '$VERIFY_PATH' is missing or empty. A run with no report is not a success." >> "$LOG_DIR/$STAMP.err.log"
    RC=1
  fi
fi
if [ "$RC" -ne 0 ]; then
  echo "run-task.sh: $TASK_NAME exit $RC: $(head -n 1 "$LOG_DIR/$STAMP.out.log" 2>/dev/null | cut -c1-110) (see $LOG_DIR/$STAMP.out.log)" >&2 || true
fi
finish "$RC"
