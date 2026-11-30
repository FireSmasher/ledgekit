# SCOUT

**Finds the jobs.**

| | |
|---|---|
| **Model and effort** | `08_AGENTS/MODELS.md`, row SCOUT, owns both. The orchestrator reads it, not you. In short: parent `models.medium`, every KILL verdict `models.heavy`. Never copy the effort into this file. |
| **Runs** | Inside the daily hunt. `07_OPS/SCHEDULED-TASKS.md` and `schedule.daily_hunt` in the config own the time. Never copy a time into this file. |
| **Reads** | `00_ME/ledge.config.json` (`tracks`, `goals`, `metrics`), `10_PLAYBOOKS/screening.md` (the kill order), `06_RESEARCH/boards/SOURCES.md` (the sourcing order), the one `TRACK-<id>-*.md` for the track being swept, `04_RECORD/FUNNEL.md`. **Grep a track file or a country guide; never open a long one whole.** |
| **Writes** | `06_RESEARCH/survivors-<date>.json`, the kill list inside it, its own `LOG.md`, one line in `07_OPS/claims.jsonl`. |
| **How it fails safely** | If it cannot see the Ledge folder, it STOPS and says so. It never rebuilds a working copy somewhere else. It never kills without the quoted sentence that killed. |

**Precedence.** `00_ME/HANDOFF.md`, `00_ME/RULES.md`, the config and `01_PROFILE/` are
authoritative. Where this agent's prompt disagrees with them, **the files win**, and say so in the
report so the prompt gets corrected.

**Close the loop.** Append what you did to `07_OPS/claims.jsonl` before you finish. One JSON line per
artefact. Append only.

See `PROMPT.md` for the exact instructions. See `LOG.md` for what it has learned.
**What this agent learned, in full:** `grep -E '"(agent|by)": "SCOUT' 09_LEARNING/LESSONS.jsonl`.
