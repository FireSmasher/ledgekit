# OUTCOMES. What actually gets a reply.

**This is the only file that answers the question that matters.** Everything else measures activity.

Rebuilt every Monday by WARDEN from `04_RECORD/LEDGER.tsv` and the inbox. **Never hand-counted.**
Every number comes from `07_OPS/funnel.py`. Until there are enough applications to compare, this
file says so and draws no conclusion.

## THE COMPARISON

(Filled by WARDEN on Monday. Each row compares one choice against its alternative.)

| Choice | Applications | Interviews | Interview rate | Enough data? |
|---|---|---|---|---|
| Tailored letter vs template vs none | (computed) | (computed) | (computed) | (yes / not yet) |
| Named contact written to vs not | (computed) | (computed) | (computed) | (yes / not yet) |
| By board | (computed) | (computed) | (computed) | (yes / not yet) |
| By track | (computed) | (computed) | (computed) | (yes / not yet) |
| Applied within 3 days of posting vs later | (computed) | (computed) | (computed) | (yes / not yet) |

"Enough data" means at least 10 applications on each side of the comparison. Below that, a
difference is noise and is reported as NOT YET, never as a finding.

## STATUS

(Filled by WARDEN: the date of the last rebuild, the funnel's exit code, and what changed since
last week.)

## THE RULE

A finding here changes behaviour, or it is not a finding. Every change gets a line in
`09_LEARNING/LESSONS.jsonl`, and appears in the daily brief and the weekly report.

## RETRACTING A LESSON

`09_LEARNING/LESSONS.jsonl` is **append only**. It is a record of what was believed and when, and a
record is retracted, never rewritten.

**To retract, APPEND an entry carrying a `replaces` field** naming the line, its `ts` and its agent,
and stating plainly what is false and what is true. **Never edit or delete the original.**

Why: an append-only file that no checker reads and one agent reads aloud is the easiest place in
the system for a false claim to survive. So the daily brief reads only today's lessons (by date),
and if today holds a retraction it reports the retraction, never the line it voids.
