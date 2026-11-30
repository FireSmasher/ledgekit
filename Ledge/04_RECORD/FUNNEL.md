# FUNNEL

**Placeholder. Nothing here yet.** This file is written by `07_OPS/funnel.py` from
`04_RECORD/LEDGER.tsv`. Never type a number into it by hand: a hand count is how a total goes
wrong without anyone noticing.

When the first application is in the ledger, run:

```
python3 07_OPS/funnel.py
```

It writes the table below and exits 2 (CANNOT RUN) if it cannot read the ledger. Exit 2 is a
setup fault, not a result: fix the setup, never report the old numbers as current.

| Measure | Value |
|---|---|
| Applications submitted | (computed) |
| Open, no reply yet | (computed) |
| Interviewed (YES) | (computed) |
| Interview rate | (computed, against metrics.target_interview_rate in the config) |
| Rejected | (computed) |
| Offers accepted | (computed) |
| Stale (no event for metrics.stale_days) | (computed) |
| By track, by board, by letter type | (computed) |
