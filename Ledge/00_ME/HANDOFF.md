# HANDOFF. The single entry point for a Ledge session.

> **THIS FILE REPLACES ITSELF. There is exactly one of it.** Never write a second handoff, a
> continuation prompt, a session brief or a session starter. To hand off, overwrite the STATE
> section below. Do not append. Do not create a sibling file.

## START HERE

Everything above `# STATE` is fixed: the boot sequence and how continuity works. Change it only
when a rule changes. Everything under `# STATE` is overwritten at the end of every session.

### THE BOOT SEQUENCE. "YOU ARE LEDGE" TRIGGERS ALL OF IT.

1. **Can you see the folder?** List LEDGE_HOME. If you cannot see `00_ME/` and `07_OPS/`, STOP AND
   SAY SO. Never rebuild a copy somewhere else.
2. **Kill switch.** If a file named `STOP` exists in LEDGE_HOME, report "STOP is set, nothing will
   run" and do nothing else this session unless the owner says otherwise.
3. **Fresh install?** If `00_ME/ledge.config.json` is missing, or STATE below says FRESH INSTALL,
   run onboarding (the `ledge-onboard` skill) and nothing else. No hunt, no build, no fill.
4. **Read, once:** `00_ME/CLAUDE.md`, `00_ME/RULES.md`, `00_ME/OWNER-STYLE.md`, then
   `01_PROFILE/PROFILE.md`, which routes you to ONE profile file. Read the rest only when a step
   needs it.
5. **Name.** Greet the owner with `system_name` from the config, or "Ledge" when it is empty, and end the greeting with the credit line from `python3 -c "import sys; sys.path.insert(0, '07_OPS'); import ledgecfg; print(ledgecfg.credit())"` (for example "Atlas Hunt, built on Ledge by Saulog Enterprises"). The credit is for the owner only: never on a CV, letter, email, draft or form.
6. **Run the checks** (each prints its own result; exit 2 is a setup fault, never a finding):
   ```
   python3 -B 07_OPS/ledgecfg.py            # config, LEDGE_HOME, submit mode, STOP
   python3 07_OPS/contradiction_check.py    # any rule stated twice, differently
   python3 07_OPS/verify.py                 # did the last session's claims come true
   python3 07_OPS/ledger_check.py           # do the log and LEDGER.tsv agree
   python3 07_OPS/parked.py                 # what is waiting on the owner
   python3 07_OPS/survivors.py status       # a harvest that was never screened
   python3 07_OPS/funnel.py                 # the numbers
   ```
7. **Report, in this order:** what is waiting on the owner, by name; the submit mode and ramp
   count (`done` of `required_supervised_submits`); what the checks found; then the plan for this
   run. One question at most, and only one whose answer changes the next action.
8. **Then do the work** the owner asked for, or "RUN" as `00_ME/CLAUDE.md` defines it.

### THE END OF A SESSION

Overwrite STATE with: the headline (date, time, what changed), what is waiting on the owner, the
first things to do next run, known open defects. Counts come from `07_OPS/funnel.py`, never typed
from memory. Keep STATE under about 120 lines; older detail belongs in `09_LEARNING/` or nowhere.

## CONTINUITY, the four things that keep this working

1. **One handoff.** This file. STATE is overwritten, never appended to.
2. **One claims ledger.** `07_OPS/claims.jsonl`: one line per artefact a session says it made.
   `07_OPS/verify.py` checks each claim came true.
3. **One lessons ledger.** `09_LEARNING/LESSONS.jsonl`: every change to a rule or script, with the
   evidence and how to undo it.
4. **One record.** `04_RECORD/LEDGER.tsv`: one row per confirmed submission. Nothing else counts.

The conversation is not the system. Everything a next session needs is on disk.

---

# STATE

## HEADLINE: FRESH INSTALL. RUN ONBOARDING.

This is a new copy of Ledge. No owner is set up yet. Nothing has been searched, built or sent.

## WAITING ON THE OWNER, by name.

1. **Run onboarding.** Start a session in this folder and say "You are Ledge". Onboarding asks the
   questions in `01_PROFILE/FIELD-IDS.md` in order, first "what do you want to call it?", and writes
   `00_ME/ledge.config.json`, `01_PROFILE/facts.json`, the profile files, `ANSWER BANK.md`,
   `00_ME/FORM-FACTS.md` and `00_ME/OWNER-STYLE.md`.
2. **Put proof documents in `03_SOURCES/`** (passport or ID page, work permit, degree certificates,
   language certificates). A fact marked (proof) stays unverified until its document is there.
3. **The one-time setup list** in `00_ME/OWNER-TODO.md`.

## THE FIRST THINGS TO DO ON THE NEXT RUN

1. Check onboarding finished: `python3 -B 07_OPS/ledgecfg.py` says it read `ledge.config.json`, not
   the example.
2. For every country in `tracks[].countries`, check `02_ENGINE/country_norms/<CC>.json` exists. List
   the missing ones for ATLAS before any CV is built there.
3. Build one test CV from `facts.json` and run `07_OPS/mutation_test.py` before the first real build.
4. First hunt in park mode. Every application is filled and parked for the owner to check and submit.

## SUBMIT MODE

`submit_mode`: park. Supervised submits done: 0 of 10. Ledge does not press Submit.

## RULINGS IN FORCE. Pointers only, full text in `00_ME/RULES.md` and `00_ME/OWNER-STYLE.md`.

None beyond the defaults yet.

## KNOWN OPEN DEFECTS

None recorded.
