# SCHEDULED TASKS

Ledge runs on its own, on your Mac, at the times you set. **The times live in one place: the
`schedule` block of `00_ME/ledge.config.json`.** This file explains the mechanism and never copies a
time, because a time written in two places drifts.

To see what is set right now:

```bash
python3 install/tasks.py list
```

(run from the kit folder; it prints every task, its cron line from your config, and whether it is on).

## The tasks

| Task (folder in `install/scheduled-tasks/`) | Config key in `schedule` | What it does | Start value |
|---|---|---|---|
| `apply-batch` | `apply_batch` | Fills applications from the queue. Parks at Submit while `submit_mode` is `park` | `15 5-8 * * 1-5` |
| `daily-hunt` | `daily_hunt` | Searches the boards, screens postings, writes `06_RESEARCH/survivors-<date>.json` | `0 9 * * 1-5` |
| `evening-inbox-brief` | `evening_inbox` | Reads replies, matches each to its ledger row, drafts answers, writes the brief | `0 21 * * *` |
| `nightly-checks` | `nightly_checks` | Tier 2: `checks.py`, `verify.py`, `ledger_check.py`, `open_items.py` | `0 23 * * *` |
| `monday-deep-pass` | `monday_deep` | Tier 4: every self-test, `funnel.py`, the weekly report | `0 8 * * 1` |
| `monthly-contradiction-pass` | `monthly_contradiction` | Tier 5: rules that contradict each other | `0 8 1 * *` |
| `posting-watch` | `posting_watch` | Checks the postings you applied to are still online (only when `metrics.posting_watch` is true) | `30 7 * * *` |
| `atlas-weekly-norms` | `atlas_weekly_norms` | Refreshes the country CV norms files | `0 7 * * 0` |

A cron line is five fields: minute, hour, day of month, month, day of week (0 or 7 is Sunday).
`15 5-8 * * 1-5` means quarter past 5, 6, 7 and 8, Monday to Friday. Times are read in
`schedule.timezone` (for example `Europe/London`, `America/Chicago`, `Asia/Tokyo`). An empty line,
or `off`, turns a task off.

## How they fire

1. **launchd** (built into macOS) fires each task. `install/install.sh` writes one plist per task
   that is on into `~/Library/LaunchAgents/`, from your `schedule`. It never writes over a plist
   that is already there.
2. Each plist calls `install/run-task.sh <task>`. It stops at once if the `STOP` file exists, checks
   the setup, waits for the network, takes the run lock (one task at a time), then runs
   `claude -p` with the task's prompt from `install/scheduled-tasks/<task>/SKILL.md`, inside the
   Ledge folder.
3. Logs land in `~/Library/Logs/ledgekit/<task>/`: `<time>.out.log`, `<time>.err.log` and
   `<time>.exit` (the exit code).

**The prompts live in those SKILL.md files and nowhere else.** A prompt copied here would drift
from the one that runs.

## After you change a time

Edit `schedule` in your config, then run `install/install.sh` again so the plists follow. Do the
same after a clock change (summer time), because launchd runs on the Mac's own clock.

## The rules that keep this working

1. **Everything runs on your Mac.** A cloud scheduler runs somewhere that cannot see your Ledge
   folder at all. A task there fails every time, quietly. Keep these local.
2. **Every task prompt opens by checking the Ledge folder is there and stopping loudly if it is
   not.** That is what makes a broken setup visible. A task that finds nothing and says nothing
   reads exactly like a quiet day.
3. **The Mac must be awake.** A missed time catches up once when the Mac wakes; missed times are
   not queued. If it sleeps through, that run is skipped. Keep it plugged in and set it not to sleep
   at the times you chose, or pick times when it is on.
4. **The kill switch.** An empty file named `STOP` in the Ledge folder stops every task and the
   submit guard (`touch STOP`). Move it away to start again. Nothing else needs changing.
5. **To check what is scheduled, ask launchd**, not memory:
   `launchctl list | grep ledgekit` shows what is loaded; the log folder shows what ran.
6. **A run with no report is not a success.** `run-task.sh` turns exit 0 into exit 1 when a task
   that names a report file did not write it.
