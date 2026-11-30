# VERIFY

**Placeholder. Nothing checked yet.** This file is written by `07_OPS/verify.py` every time it runs.
Never edit it by hand: the next run writes over it.

It answers one question: did the last run's claims come true? Every agent run ends by appending
one line per artefact to `07_OPS/claims.jsonl` (`07_OPS/close_loop.py` does that). `verify.py`
checks each line against the real files and the record, then writes the report here.

```
python3 07_OPS/verify.py            # the last 24 hours
python3 07_OPS/verify.py --since 7  # the last week
python3 07_OPS/verify.py --all      # everything
```

How to read the report:

| Verdict | Means |
|---|---|
| PASS | the file, ledger row or log entry is there |
| **FAIL** | the run said it did something and the proof is missing. **The only accusation.** Fix the artefact, never the claim |
| UNKNOWN | cannot be proved or disproved from this computer. Treat as unverified, never as passed |
| MALFORMED | the claim was written in a shape the checker cannot read. Not a failure of the work |
| SUPERSEDED | a later `void` claim retired it |
| NOTE | an activity record, not a claim |

**NOTHING WAS CHECKED is not a clean result.** It means no run closed its loop in the window. On a
fresh install that is expected until the first run; after that it is a finding.

Exit codes: 0 all evaluated claims passed; 1 a FAIL, or nothing evaluated; 2 the checker could not
run (a setup fault, never a finding).
