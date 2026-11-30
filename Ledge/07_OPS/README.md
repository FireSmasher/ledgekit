# 07_OPS, the loop that checks the system

Ledge can build a CV, fill a form and write a log entry. On its own it cannot tell you whether any
of that was true, how well the search is going, or whether the system has drifted. This folder is
that layer. It reads, proves and reports. **It never applies, sends, submits or decides.** If a check
wants something done, it says so and stops.

Every script here finds Ledge the same way, through `ledgecfg.py`: the `LEDGE_HOME` environment
variable, else `ledge_home` in `00_ME/ledge.config.json`, else the folder above this one. Standard
library Python 3 only, so `python3` on a Mac runs all of them with nothing to install.

---

## The five tiers

Each tier checks the one below it. Only the weekly and monthly reports are written for you to read;
the rest are read by the agents and fail loudly when something is wrong.

| Tier | When | What it checks | How |
|---|---|---|---|
| **1. Artifact** | every CV and letter, before it can be used | the document gates: verified facts only, no invented claim, no banned phrase, no dash, the posting country's CV norms (photo, date of birth, length, paper size, language, date format) | `cv_gate.py`, `country_norms_check.py`, `no_dashes.py` |
| **2. Run** | the end of every run, and the nightly checks | **did the run's claims come true**, do the records agree, is anything overdue | `close_loop.py`, `verify.py`, `ledger_check.py`, `open_items.py`, `checks.py` |
| **3. Day** | the evening inbox task | every reply matched to its ledger row: confirmations, rejections, invitations | the POST agent, then `tracker.py --update` |
| **4. Week** | the Monday deep pass | **funnel, velocity, stale rows, interview rate against your target**, drift | `funnel.py`, every `--self-test` |
| **5. Month** | the 1st of the month | **rules that contradict each other** across the instruction files | `contradiction_check.py` and the monthly pass |

When each tier runs is set by `schedule` in your config. See `SCHEDULED-TASKS.md`.

---

## Exit codes, the same in every script

| Code | Means |
|---:|---|
| 0 | ran, nothing wrong |
| 1 | ran and **found something**. That is the finding |
| 2 | **COULD NOT RUN.** A setup fault (a missing file, a broken config). Never a finding about any work, and no number it printed is real |

A checker that fails safely must also fail loudly. Silence gets read as health.

---

## The scripts in this part

| Script | What it does |
|---|---|
| `close_loop.py` | Closes a run in one call: dash gate, profile gate, appends the claims, writes the ledger rows (through `tracker.py`), appends the journal entry, replaces the HANDOFF STATE in place, then runs `funnel.py` and `verify.py`. A failed gate writes nothing. |
| `verify.py` | Proves each claim in `claims.jsonl` against the real files and records. Writes `VERIFY.md`. |
| `tracker.py` | The only way to write `04_RECORD/LEDGER.tsv`. Refuses a row with no real date, an unknown outcome, a track not in your config, a banned company or a dash. Skips a company and role already there. |
| `ledger_check.py` | One record, still one: no state table back in the Application Log, every ledger row has a journal entry, no duplicate rows, every track exists. |
| `funnel.py` | Every count and rate, from the ledger. Writes `04_RECORD/FUNNEL.md` and `FUNNEL.json`. Never hand-count. |
| `open_items.py` | Reads `OPEN.md` and fails when an item is overdue. A finding is fixed, ruled on or killed; "recorded" is not a state. |
| `tidy.py` | Finds backups, junk, notes and duplicates and moves them to `_to_delete/` with a manifest. Never deletes, never touches the record or your settings. |
| `rotate.py` | Moves old lines of a big append-only log (`claims.jsonl`, the Application Log) into `_archive/`, keeps the recent tail live. Loses nothing. |
| `install_agents.py` | Copies the delegate definitions from `08_AGENTS/_subagents/` to `.claude/agents/`, where Claude Code reads them. `--check` fails on drift (the nightly checks run it). `install/install.sh` runs it once. |

Every one of them takes `--self-test`, which feeds it input built to break it. **Run the self-test
before you trust a green result.** A check that has never failed has not earned trust.

---

## Claims, the heart of tier 2

The rule *a file you did not save did not happen* is easy to write and nobody enforces it by reading.
So every run ends by declaring what it made, one JSON line per artefact, through `close_loop.py`:

```json
{"ts":"2027-01-16T09:12:00","run":"forge","type":"cv_built","company":"Example GmbH","path":"05_OUTPUT/tailored/Jane Doe CV - Example GmbH.pdf"}
{"ts":"2027-01-16T09:40:00","run":"hands","type":"applied","company":"Example GmbH","role":"Junior Analyst"}
```

(EXAMPLE, invented.) The full list of claim types and what each is proved against is at the top of
`verify.py`. Anything the checker cannot prove is **UNKNOWN**, never PASS: an absence of evidence is
not evidence.

```bash
python3 07_OPS/verify.py            # the last 24 hours
python3 07_OPS/verify.py --since 7  # the last week
```

**Fix the artefact, never the claim.** A FAIL resolved by deleting the claim line is the one way to
make this layer worthless.

## The funnel

A number typed by hand goes stale the day after. Once, a hand-kept sheet said 41 applications when
the real number was 70, and every decision taken from it was made on wrong data. So nothing here is
typed: `funnel.py` counts submitted, open, rejected, interviewing and accepted; the interview rate
across everything sent and across everything answered; velocity per day; days left to your
`goals.timeline.offer_by` date; every open row with no event for `metrics.stale_days`; and splits by
track, board and letter type. Below it, the intake: what the hunts harvested and why each killed
posting died, so the biggest fact about your search (for example, that most postings die on one
language requirement) is a number, not a feeling.

```bash
python3 07_OPS/funnel.py
```

An empty ledger on a fresh install is a real result: zero applications, exit 0.

---

## What this layer deliberately does not do

It does not apply, send, submit or decide. It does not delete: moves go to `_to_delete/` with a
manifest and you empty that folder. It does not write outside the Ledge folder. And it never
computes a headline number twice: `funnel.py` is the only place a count comes from.
