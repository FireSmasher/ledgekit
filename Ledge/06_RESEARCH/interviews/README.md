# 06_RESEARCH/interviews/

**What happened in each interview, written down the same day.** The prep pack COACH builds before an
interview lives in `05_OUTPUT/dossiers/<slug>/` (`dossier.html` and `dossier.pdf`, see
`install/DOSSIER-SCHEMA.md`). This folder is the other half: the debrief after it.

## File names

`<Company> - <role> - debrief <YYYY-MM-DD>.md`, for example
`Example GmbH - Product Analyst - debrief 2026-01-20.md`.

## What a debrief holds

```
DEBRIEF
Company / role:   EXAMPLE: Example GmbH, Product Analyst
Round:            EXAMPLE: 2 of 3, hiring manager, 45 minutes, video
Interviewer(s):   names as in 06_RESEARCH/people/
Questions asked:  as close to word for word as the owner remembers
What landed:      answers that got a follow-up or a positive reaction
What did not:     answers that stalled, and what a better one would use (fact ids from facts.json)
Their signals:    next steps, timeline, pay range if mentioned
Owner's view:     does the owner still want it, and why
Next step:        date and action, for example a thank-you draft or the next round
```

## Rules

- Written from what the owner tells COACH. The agent never invents a question or an answer.
- An answer outline uses only facts in `01_PROFILE/facts.json` with `verified: true`. A new claim the
  owner made in the interview goes to the owner to verify before it is used anywhere else.
- Lessons that hold beyond one company go to `09_LEARNING/` as a candidate rule, never only here.
- Do not edit a debrief later to match a new belief. Add a dated note under it.
