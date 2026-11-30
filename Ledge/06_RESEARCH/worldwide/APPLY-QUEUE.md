# APPLY QUEUE, abroad (template, empty on a fresh install)

This file lists postings abroad that passed the screen and wait for FORGE (documents) and HANDS (the form).
It starts empty. SCOUT fills it after a sweep of the countries in your tracks (see `README.md` in this folder).
It is a queue, not a record: the record of what was sent is `04_RECORD/`.

**Where rows come from.** Postings SCOUT screened as survivors for a country in one of your tracks. A screen verdict is a
lead, not a verdict: SCOUT re-opens each posting on the day FORGE builds, and drops it if it is gone or changed.

**Order inside each group.** A dated deadline first, then account-free, then fit. Fit is a title test against your own
config: high = the title matches a `target_roles` title or a `role_families` entry of the track; low = a title you listed
as a reach or that sits outside your role families; mid = the rest. A row with a hard flag (the posting says no
sponsorship and you need it, a job id already in the record, a company you banned) sits last in its group.

**For each row.** CV rules = the FORGE checklist in section A of that country's guide, plus
`02_ENGINE/country_norms/<CC>.json` (cv_gate fails a CV that breaks them). Sponsorship answer = section D of the guide,
filled from `01_PROFILE/facts.json`. `01_PROFILE/ANSWER BANK.md` owns the final wording.

**Submit mode.** While `submit_mode` is `park`, HANDS fills the form and stops before Submit. Rows stay here until you
send them yourself or the supervised ramp is done.

**Counts:** 0 rows. (SCOUT writes the count line on each refill: rows per country, how many merged, how many killed.)

## DEADLINE (a dated close within 14 days)

| # | Company | Role | City | CC | URL | ATS | Account | Deadline | Fit | Track | Flags |
|---|---|---|---|---|---|---|---|---|---|---|---|

## APPLY (account-free)

| # | Company | Role | City | CC | URL | ATS | Account | Deadline | Fit | Track | Flags |
|---|---|---|---|---|---|---|---|---|---|---|---|

## PARK (account needed: HANDS does not create accounts)

The owner creates the account himself or herself, then moves the row up to APPLY.

| # | Company | Role | City | CC | URL | ATS | Why parked | Track |
|---|---|---|---|---|---|---|---|---|

## KILLED by SCOUT

One line each: row number, company, role, the exact posting quote that killed it, date.

## Not in this queue

- Unverified leads: SCOUT screens them first.
- Employers with no fitting posting today: they stay on the sweep through `ATS-SLUGS-WORLDWIDE.tsv`.

EXAMPLE row (invented, delete when the first real row lands):
| 1 | Example GmbH | Junior Data Analyst | Amsterdam | NL | https://boards.greenhouse.io/example/jobs/0000000 | greenhouse | no | none | high | A | - |
