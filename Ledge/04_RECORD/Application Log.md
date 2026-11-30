# Application Log

A journal, newest entry at the bottom. It is appended to and never rewritten.

## The rule

1. **This file holds no state.** It never says what is open, how many applications there are, or
   what the funnel is. `04_RECORD/LEDGER.tsv` is the record for submitted applications and
   `07_OPS/funnel.py` computes every number. A count written here goes stale the next day and
   then disagrees with the ledger; that is the drift this rule ends.
2. **One entry per event.** A role screened out (KILLED, with the reason), a CV built, a role
   staged, an application submitted, a reply, an interview booked, a rejection, a withdrawal.
3. **Submitted means a LEDGER row too.** The same run that writes "SUBMITTED" here appends the row
   to `LEDGER.tsv`. The nightly `07_OPS/ledger_check.py` fails when the two disagree.
4. **Append, never edit.** A wrong entry is corrected by a new entry that names the old one
   (its date and heading) and says what is false and what is true.
5. **Dates are real or UNKNOWN.** Never a guessed date.
6. **No private data about other people.** A recruiter or interviewer is named only as far as the
   application needs (for example "the hiring manager"), never their phone, home address or
   anything not about the job.

## Entry shape

```
### YYYY-MM-DD HH:MM  <COMPANY>, <ROLE>  <EVENT>
- board: <where it was found>   track: <id>   url: <the ATS apply URL>
- what happened: <one or two plain lines>
- files: <05_OUTPUT/tailored/... if any>
- next: <what happens next, or none>
```

EVENT is one of: KILLED, STAGED, BUILT, PARKED, SUBMITTED, REPLY, INTERVIEW, REJECTED, OFFER,
ACCEPTED, VOID, CORRECTION.

EXAMPLE (invented, do not copy):

```
### 2026-01-15 09:10  Example GmbH, Junior Analyst  SUBMITTED
- board: Indeed   track: A   url: https://example.com/jobs/123/apply
- what happened: tailored CV and letter, all gates passed, submitted in supervised mode.
- files: 05_OUTPUT/tailored/send_Example_GmbH/
- next: follow up after the stale_days window if there is no reply.
```

## Journal

(No entries yet. The first entry goes below this line.)
