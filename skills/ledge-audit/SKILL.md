---
name: ledge-audit
description: Audit Ledge, the owner's job application system, for what is broken, missing and worth changing. Use monthly, when the owner asks how Ledge is doing, after a large rebuild, or before trusting a funnel number.
---

# Ledge audit

Load the `ledge` skill first. Paths are relative to LEDGE_HOME. Call the system by `system_name`
from `00_ME/ledge.config.json` in the report (empty means "Ledge").

Last audit: the newest file in `09_LEARNING/audits/`. Read it first and audit only what changed
since, never the whole tree again. No earlier audit: this is the first, audit everything once.

The audit is **read-only over Ledge**. Its only write is its own report. Fixes are a separate step
the owner authorises.

## Four readers, separate scopes, each under 800 words back

Delegate to subagents on `models.medium` from the config, all in one message. Each gets: read-only,
no email, no browser, no paid tools beyond itself, cite file:line, count from files never from
memory, no long dashes.

1. **Record**: `04_RECORD/`, `07_OPS/ledger_check.py`, `funnel.py`, `claims.jsonl`, `OPEN.md` via
   `open_items.py`, `parked.py`. Questions: does `ledger_check.py` exit 0; does the funnel
   arithmetic add up; rows older than `metrics.stale_days`; claims per day; parked items older than
   7 days; follow-ups due.
2. **Ops**: `07_OPS/` scripts and `SCHEDULED-TASKS.md`, the Ledge launchd jobs (`com.ledge.*` in
   `~/Library/LaunchAgents/`) and their logs, `00_ME/RULES.md`, the config's `schedule`. Questions:
   did every job fire on its schedule with exit 0; what each costs; regression baseline against
   measured; age of the last cold-start test; long-dash count via `no_dashes.py` report mode;
   RULES.md length against its own claim; is the `STOP` file present, and if so since when.
3. **Profile and output**: `01_PROFILE/` through the index, `01_PROFILE/facts.json` (every fact
   used on a CV has `verified: true` and a source), the `14-banned.md` grep across the tree
   excluding `_to_delete/` and any "do NOT claim" list, the `02_ENGINE/` gates (`cv_gate.py`,
   `source_check.py`, the country norms check), three recent letters read as a hiring manager
   would, and every claim marked "on file" checked against `03_SOURCES/` by file name only.
4. **Agents and research**: `08_AGENTS/*/ROLE.md` line by line against `SCHEDULED-TASKS.md` and
   RULES.md, `06_RESEARCH/` cards against the companies in the ledger, `09_LEARNING/OUTCOMES.md`,
   `10_PLAYBOOKS/` for superseded dated files, `02_ENGINE/country_norms/` for any country in the
   ledger with no norms file or a file older than a month.

## Known drift points, check first

- ROLE.md files carrying a schedule time or "nothing wakes it". Times live only in
  `07_OPS/SCHEDULED-TASKS.md` and the config's `schedule`.
- A tracker line (OPEN.md, HANDOFF.md) disagreeing with a script's current output.
- A banned-claim hit inside a "do NOT claim" list: a checker false positive, not a claim.
- A state table creeping back into the application log. The ledger is the record.
- A permit or tax rule in `01_PROFILE/` with no source document in `03_SOURCES/`. The owner owns
  the law; Ledge quotes it. Do not call it right or wrong, flag the missing source.
- `submit_mode` set to `"submit"` while `supervised_ramp.done` is below
  `required_supervised_submits`. The submit guard should be holding; check that it is.

## Output

One file, `09_LEARNING/audits/AUDIT-YYYY-MM-DD.md`, under 1,000 words: verdict in one line, what is
broken (worst first), what is missing, what to change (in order), what is waiting on the owner by
name. A confidence in brackets on every judgement. Then four questions for the owner whose answers
change what gets fixed. Nothing else in Ledge is changed by the audit itself.

