# 5. PROFESSIONAL EXPERIENCE

**What goes here.** Every job, most recent first: employer, what it does in a few words, place, the
title exactly as on the contract or reference, kind of contract, dates, and bullets that say what the
owner did and what changed because of it. The summary for the top of a CV lives here too.

**How to verify.** Title, dates and place come from the contract, internship agreement or reference
letter in `03_SOURCES/`. Every number in a bullet needs its own proof (a reference letter, a payslip,
a report, an email). A line with no proof yet is UNVERIFIED, stays off every CV and is listed in
`13-open-items.md` until it is proven.

**Sourcing.** Each bullet names its source. Keep `facts.json` `experience[]` in step, one bullet object
per line.

## Summary

| Field | Value | Status | Source | Id |
|---|---|---|---|---|
| Summary, at most 75 words, or none | {{FILL}} | | | `Q-STYLE.5` |

## Job block (copy once per job, most recent first)

### {{FILL}} (employer), {{FILL}} (title) (`Q-EXP.1`, `Q-EXP.2`)

| Field | Value | Status | Source | Id |
|---|---|---|---|---|
| Employer | {{FILL}} | | | `Q-EXP.1` |
| What it does, in a few words | {{FILL}} | | | `Q-EXP.1` |
| City, country (as on the contract) | {{FILL}} | | | `Q-EXP.1` |
| Title, exactly as on the contract or reference | {{FILL}} | | | `Q-EXP.2` |
| Kind of contract | {{FILL}} | | | `Q-EXP.3` |
| Start month | {{FILL}} | | | `Q-EXP.4` |
| End month, or still there | {{FILL}} | | | `Q-EXP.4` |

#### Bullets

| Line (what was done, what changed, with numbers) | Status | Source (proof for each number) | Id |
|---|---|---|---|
| {{FILL}} | | | `Q-EXP.5`, `Q-EXP.6` |

## Rules

- The title on a CV is the title on the contract. Tailoring may add a plain description after it,
  never a different title.
- If LinkedIn, an old CV or a form shows a different title, date or place, the contract wins: fix the
  other place, or log it in `CONFLICTS.md` and ask the owner.
- A team result says the team size and the owner's own part. Detail on who did what goes in
  `06-project-evidence.md`.
- Never use a number that is not in a source. Never round up. Say the period a number covers.
