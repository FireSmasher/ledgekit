# ANSWER BANK. Every standing answer a form asks for

**The rule that keeps this file alive: when a form asks something Ledge cannot source, it asks the
owner once, writes the answer here with the date and where it came from, and never asks again.**

**How this file stays right.**

- The tables are the answers. When an answer changes, change the row IN PLACE, the same day. Never
  leave an old answer standing in a table with a newer one further down: a run that stops reading at
  the first table must still get today's answer.
- The old answer goes in ADDED SINCE at the foot, dated and marked SUPERSEDED.
- `00_ME/FORM-FACTS.md` is a flat copy of this file in form order, for speed. When a row here changes,
  change FORM-FACTS in the same edit. If the two ever disagree, this file is right and FORM-FACTS is
  the thing to fix. Facts that also live in `facts.json` change there in the same edit too.
- Each row carries the id of its onboarding question in `FIELD-IDS.md`.

**Questions that are never stored here.** "Why us", "anything else", "anything not listed above" and
cover letter fields are written fresh for each posting from `facts.json`. Logins are never stored.

**Deeper method, not standing answers:** pay is `10_PLAYBOOKS/salary.md`, writing to a person is
`10_PLAYBOOKS/outreach.md` and `10_PLAYBOOKS/human-voice.md`, interviews are
`10_PLAYBOOKS/interview-prep.md`, the screening order is `10_PLAYBOOKS/screening.md`.

---

## IDENTITY AND CONTACT

| Field | Answer | Source | Id |
|---|---|---|---|
| First name | {{FILL}} | | `Q-ID.2` |
| Last name | {{FILL}} | | `Q-ID.2` |
| Full legal name | {{FILL}} | | `Q-ID.1` |
| Preferred name | {{FILL}} | | `Q-ID.4` |
| Email | {{FILL}} | | `Q-ID.6` |
| Secondary email | {{FILL}} | | `Q-ID.7` |
| Phone | {{FILL}} | | `Q-ID.8` |
| Address | {{FILL}} | | `Q-ID.11` |
| City | {{FILL}} | | `Q-ID.11` |
| Country | {{FILL}} | | `Q-ID.11` |
| LinkedIn | {{FILL}} | | `Q-ID.9` |
| GitHub, portfolio or website | {{FILL}} | | `Q-ID.10` |
| Date of birth (only where the posting's country norms expect it; many countries do not allow the question) | {{FILL}} | | `Q-ID.12` |
| Nationality | {{FILL}} | | `Q-ID.14` |
| Profile photo (follow `02_ENGINE/country_norms/<CC>.json`; where the norms say none, send none) | {{FILL}} | | `Q-ID.15` |

## PERSONAL AND IDENTITY QUESTIONS

Never printed on a CV. "Prefer not to say" is always a valid answer.

| Question | Answer | Source | Id |
|---|---|---|---|
| Gender | {{FILL}} | | `Q-ID.18` |
| Gender identity | {{FILL}} | | `Q-ID.18` |
| Sexual orientation | {{FILL}} | | `Q-ID.18` |
| Ethnicity or race | {{FILL}} | | `Q-ID.18` |
| Religion or belief | {{FILL}} | | `Q-ID.18` |
| Disability status | {{FILL}} | | `Q-ID.18` |
| Veteran or military status | {{FILL}} | | `Q-ID.18` |
| Preferred pronouns | {{FILL}} | | `Q-ID.5` |
| Reasonable adjustment at interview | {{FILL}} | | `Q-ID.19` |

## AVAILABILITY AND DATES

| Question | Answer | Source | Id |
|---|---|---|---|
| Earliest start date | {{FILL}} | | `Q-AUTH.7` |
| Notice period | {{FILL}} | | `Q-AUTH.8` |
| Hours per week | {{FILL}} | | `Q-AUTH.9` |
| Which days | {{FILL}} | | `Q-AUTH.9` |
| When do studies finish | {{FILL}} | | `Q-AUTH.10` |
| Is this a mandatory internship | {{FILL}} | | `Q-AUTH.10` |
| Currently enrolled | {{FILL}} | | `Q-AUTH.10` |
| Do you have another job | {{FILL}} | | `Q-AUTH.11` |
| Working student or internship duration | {{FILL}} | | `Q-AUTH.13` |
| CV availability line, per kind of track | {{FILL}} | | `Q-AUTH.12` |

A date in this table that has passed is history, not an answer: update it the day it passes.

## WORK AUTHORISATION

Right to work and sponsorship are two different questions. Keep them apart (see `02-authorisation.md`).
One row per target country.

| Question | Country | Answer | Source | Id |
|---|---|---|---|---|
| Do you have the right to work here | {{FILL}} | {{FILL}} | | `Q-AUTH.1` |
| Do you need sponsorship | {{FILL}} | {{FILL}} | | `Q-AUTH.4` |
| Visa sponsorship | {{FILL}} | {{FILL}} | | `Q-AUTH.4` |
| Work hour cap | {{FILL}} | {{FILL}} | | `Q-AUTH.3` |
| The exact form answer | {{FILL}} | {{FILL}} | | `Q-AUTH.6` |

Answer honestly, every time. An honest answer is not a reason to skip a posting; the track's kill
rules decide that.

## PAY

| Situation | Answer | Source | Id |
|---|---|---|---|
| Main currency | {{FILL}} | | `Q-SAL.1` |
| Floor and target, main market, gross per year | {{FILL}} | | `Q-SAL.2` |
| Published band | {{FILL}} (start value: ask near the top of the band) | | `Q-SAL.5` |
| No band | {{FILL}} | | `Q-SAL.4` |
| Compensation (current pay, only where it is legal to ask) | {{FILL}} | | `Q-SAL.6` |

### The number to say, per market. SOURCED, NOT COMPUTED.

Every figure names where it came from (a published band, a salary survey, an official statistic, a
recruiter) and the date read. A figure with no source is not used. Method: `10_PLAYBOOKS/salary.md`.

| Market (country and kind of role) | Currency | Per year or per month | Floor | Say this | Source and date | Id |
|---|---|---|---|---|---|---|
| {{FILL}} | {{FILL}} | {{FILL}} | {{FILL}} | {{FILL}} | {{FILL}} | `Q-SAL.3` |
| Anything else | | | | Use the main market rule, or park and ask the owner. | | `Q-SAL.4` |

## MISCELLANEOUS

| Question | Answer | Source | Id |
|---|---|---|---|
| How did you hear about us | {{FILL}} (use the real source of the posting when it is known) | | `Q-GATE.5` |
| Willing to relocate | {{FILL}} | | `Q-ID.17` |
| Driving licence | {{FILL}} | | `Q-ID.16` |
| References | {{FILL}} | | `Q-EXP.7` |
| Degree classification (and any official conversion) | {{FILL}} | | `Q-EDU.5` |
| AI tool use | {{FILL}} | | `Q-SKILL.3` |
| Consent, data processing, privacy policy, terms | {{FILL}} | | `Q-GATE.4` |
| Marketing and talent-pool opt-ins | {{FILL}} | | `Q-GATE.4` |
| Cover letter | Fixed rule: read the form first. A cover letter field, even an optional one, means build one. No field means do not. | | none |

Attestation questions (criminal record, background checks) are not answered from this file. Ledge
fills only mechanical fields on an attestation form; the owner answers the rest (`Q-GATE.6`).

## LOGINS

Fixed rules, not answers. They cannot be turned off.

- **Creating an account, setting or typing a password, solving a CAPTCHA: never.** The form is parked
  (`07_OPS/parked.py`) with the direct link and the exact button the owner must press.
- **A form behind a login is parked** for the owner. The easiest way through: the owner signs in to the
  job board before a run starts and leaves that browser session open.
- **No password, login or account detail is ever written into any Ledge file.**
- **Payment or bank details: never**, on any form.
- **CAPTCHA is a hard stop.** Park it, tell the owner, leave the tab open, move on.

How file uploads, custom radio buttons and other awkward form parts behave is in
`10_PLAYBOOKS/ats-mechanics.md`.

---

## ADDED SINCE

Every new answer the owner gives goes here, dated, with the question that prompted it. When it changes
a row above, the row is changed in place and the old value is written here marked SUPERSEDED.

- {{LOG}} (date). {{LOG}} (question and answer). `{{LOG}}` marks a slot an agent writes; no onboarding question fills it.
