# 2. WORK AUTHORISATION AND AVAILABILITY

**What goes here.** For every country the owner will apply to: may they work there, on what document,
until when, with what hour limit, and do they need sponsorship. Then every date a form asks for:
earliest start, notice period, hours, end of studies, how long a stay they can commit to.

**You own this yourself.** Ledge does not give legal advice and has no immigration expert behind it.
Each row here is the owner's own checked fact, sourced from the permit itself or from the official
immigration authority of that country. Write the page address and the date you read it in the Source
column. Recheck before a permit's end date and whenever a rule changes.

**How to verify.** Status and end date come from the document in `03_SOURCES/` (passport, residence
card, permit letter). A rule about what a permit allows (hours, self employment, change of employer)
comes from the official government page, cited with its address and the date read.

## Two questions that are NOT the same

- **Right to work** asks: may you work here today? A citizen or permit holder answers yes.
- **Sponsorship** asks: will the employer have to apply for a permit for you? This can be yes even
  when right to work today is yes, for example when a contract would run past the permit's end date.
  The deciding line is usually the contract end date against the permit end date, not the country.

Keep the two answers apart on every form. Answer honestly. An honest "needs sponsorship" is not a
reason to skip a posting by itself; the track's kill rules in `00_ME/ledge.config.json` decide that.

## Per country (copy this block once per target country, most important first)

### Country: {{FILL}} (`Q-AUTH.1`)

| Field | Value | Status | Source | Id |
|---|---|---|---|---|
| Status there (citizen, permanent resident, permit holder, needs a permit) | {{FILL}} | | | `Q-AUTH.1` |
| Document | {{FILL}} | | | `Q-AUTH.2` |
| Valid until | {{FILL}} | | | `Q-AUTH.2` |
| Hour limit per week, if any (a legal ceiling, not a preference) | {{FILL}} | | | `Q-AUTH.3` |
| Needs sponsorship, now or later, and the date that decides it | {{FILL}} | | | `Q-AUTH.4` |
| The one line for a CV header, if the country wants one | {{FILL}} | | | `Q-AUTH.5` |
| The exact form answer | {{FILL}} | | | `Q-AUTH.6` |

## Availability

| Field | Value | Status | Source | Id |
|---|---|---|---|---|
| Earliest start date | {{FILL}} | | | `Q-AUTH.7` |
| Notice period | {{FILL}} | | | `Q-AUTH.8` |
| Hours per week, and which days | {{FILL}} | | | `Q-AUTH.9` |
| End of studies, if studying | {{FILL}} | | | `Q-AUTH.10` |
| Must the role count as a mandatory internship | {{FILL}} | | | `Q-AUTH.10` |
| Another job now | {{FILL}} | | | `Q-AUTH.11` |
| CV availability line, per kind of track | {{FILL}} | | | `Q-AUTH.12` |
| Shortest and longest stay, in months (part time, internship, working student) | {{FILL}} | | | `Q-AUTH.13` |

## Rules

- A date that has passed is history, not an answer. When a start date passes, update this file,
  `facts.json` `availability`, `ANSWER BANK.md` and `00_ME/FORM-FACTS.md` in one edit, and mark the old
  value SUPERSEDED in the Answer Bank log.
- If a posting's own start date is later than the earliest start, offer the posting's date. Never
  offer a date earlier than the one written here.
- Never volunteer flexibility on dates unasked.
