# HARNESS. TRACE outreach, all five layers.

This folder holds TRACE's contract, rules, checks, model evals and failure library. It lives inside
Ledge because the write boundary does. Standard library only.

**It owns no vocabulary.** `02_ENGINE/voice_check.py` owns the voice bans and the owner's factual bans
(from `01_PROFILE/facts.json`), and `02_ENGINE/source_check.py` owns the date gate when it has one;
`slop.py` imports and calls both. `rules/outreach.json` holds only what outreach prose bans and no
script enforced before. **Change the playbook and the rule in the same edit.**

## First run on a new Ledge

```
python3 07_OPS/harness/gate.py --self-test        every contract and slop rule fires for its own reason
python3 07_OPS/harness/replay.py --self-test      the replay can fail
python3 07_OPS/harness/replay.py                  replays failures/, writes replay_reports/<fingerprint>.json
```

Then open `rules/outreach.json` and make it yours: your greetings, your sign-off (the name comes from
`facts.json`), and your hooks (the one or two true things that make a stranger answer). Every edit
changes the fingerprint, so run `replay.py` again; `gate.py` refuses to judge a draft until you do.

`ledger.sqlite` does not ship. `gate.py` creates it, with its tables, on the first draft it judges.

## An outreach job, start to finish

```
H=07_OPS/harness
python3 $H/outreach_checks.py preflight
  TRACE writes the person card to 06_RESEARCH/people/<Company> - <Name>.md and the draft JSON
python3 $H/outreach_checks.py draft --draft <draft.json> --person-card "06_RESEARCH/people/<Company> - <Name>.md"
  (ban check, person card, the fact's source page fetched and the quote found on it, gate.py run itself)
  only on exit 0: create the Gmail DRAFT. An agent never sends.
python3 $H/outreach_checks.py on-record --draft <draft.json> --gmail-draft-id <id>      LinkedIn: linkedin
  after the owner sends it (or deletes it):
python3 $H/outreach_checks.py outcome --draft <draft.json> sent_as_drafted --sent-text-file <file>
python3 $H/outreach_checks.py outcome --draft <draft.json> sent_rewritten --sent-text-file <file>
python3 $H/outreach_checks.py outcome --draft <draft.json> deleted --why "<the owner's reason>"
```

Exit 0 passed, 1 a check failed (fix exactly that and run again; the third gate rejection of one
draft escalates to the owner), 2 setup fault. A draft JSON matches `schemas/outreach_draft.v1.json`;
a valid one is `examples/outreach_draft.valid.json` (invented people, EXAMPLE only).

## The five layers

| Layer | Enforced by | Proof |
|---|---|---|
| 1 Evals, deterministic | `slop.py`: voice_check, the date gate, the outreach register | `gate.py --self-test` |
| 1 Evals, model | `structure_eval.py` (one specific detail, one small ask, a real opening, an ending that does something) blocks once calibrated. `voice_eval.py` (picked as the odd one out against your own emails in `voice/samples/`) is advisory only. Both go through `judge.py`. | `structure_eval.py --status`, `voice_eval.py --status`, `voice_eval.py --self-test` |
| 2 Contract | `schemas/outreach_draft.v1.json` plus `contract.py` (greeting per channel, sign-off, length, one hook, sourced email, no placeholders, the source line on cold contact) | `gate.py --self-test` |
| 3 Tools | the Gmail guard in `guards/`: no send, reply or forward to anyone but the owner's own address | the guard's own tests |
| 4 Workflow | `outreach_checks.py`: ban check, person card, fact grounded on the fetched page, gate, approved body on record, outcome measured from what the owner sent | run it on the example |
| 5 Replay | `replay.py` (the gate against every known failure and golden example in `failures/`), escape records written when the owner rewrites or deletes a draft | `replay.py --self-test` |

## Model judges

`rules/judges.json` names the backend for each model eval: `claude:<model>` (headless `claude -p` on
your own plan), `ollama:<model>` (a local Ollama, no cost) or `mock` (tests only, never calibrate on
it). Structure blocks nothing until `structure_eval.py --calibrate` passes 90 per cent on both sides of
`calibration/structure.v1.json`. Changing a backend changes that eval's fingerprint and disarms it until
it is recalibrated. Calibration costs a few cents to a dollar on `claude:sonnet`.

## What shuts it, on purpose

- **Any change to a rule, the schema, the harness code, `voice_check.py`, `source_check.py`, the ban list
  in `facts.json` or the sign-off name:** `gate.py` and `outreach_checks.py` refuse to run until
  `python3 07_OPS/harness/replay.py` passes again.
- **Changing a judge backend** disarms that eval until it is recalibrated.

## When the owner rewrites a draft

`outcome ... sent_rewritten` compares what was sent with what the gate approved. Under 95 per cent
similar, it writes an escape record to `failures/` (status pending_fix) with the sentences cut and the
ones written instead, saves the pair to `voice/pairs/`, and appends the cut phrases to
`failures/candidates/rewrites.jsonl`. Those are the next rules to add.

## Private, never handed on

`voice/samples/`, `voice/pairs/`, `failures/candidates/`, `ledger.sqlite` and any record you add hold
your own mail and contacts. Leave them out of any copy of Ledge you give to someone else.
