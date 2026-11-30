# TRACK {{TRACK_ID}} SOURCE LIST: {{TRACK_LABEL}}

<!-- Copy this file to TRACK-<id>-<short-name>.md and fill it in. TRACKS.md explains the naming.
     Everything in {{ }} comes from this track in 00_ME/ledge.config.json. Rows marked EXAMPLE are
     invented; replace them. Keep every date. -->

Built by ATLAS on {{DATE}}. Every row carries the date it was checked.

**Scope, copied from the config (the config wins if this drifts):**
kind {{KIND}}; countries {{COUNTRIES}}; cities {{CITIES or "anywhere in those countries"}};
start window {{START_WINDOW}}; role families {{ROLE_FAMILIES}}; language bars {{LANGUAGE_BARS or "none"}}.

**Status key**
- LIVE: fetched in this pass, returns relevant roles, filters behave as advertised.
- DEGRADED: reachable, but the filter lies, the feed is stale, it needs a login, or it blocks reading.
- DEAD: do not spend a run on it. Reason and date in section 4.
- UNVERIFIED: not fetched in this pass. Never assumed to work.

A robots.txt block or a bot check is recorded as a limit of the tool, not proof the site is broken.
A CAPTCHA is never solved (hard gate 1).

---

## 0. THE BINDING CONSTRAINT

The one thing that kills most of what this track harvests, measured, not guessed.

| Measured on | Harvested | Killed | Killed by this constraint | Constraint |
|---|---:|---:|---:|---|
| {{DATE}} | 0 | 0 | 0 | EXAMPLE: region-locked "remote" |

What it means for the sweep, in one or two lines:

## 1. RANKED BOARD TABLE

Ranked on postings you could open, never on postings a board claims to hold (`SOURCES.md` 2b).

| # | Board | Working sweep URL (the exact one tested) | Best for | How fresh | Usable per harvested | Status | Checked |
|---|---|---|---|---|---|---|---|
| 1 | EXAMPLE: Example Jobs | https://jobs.example.com/search?q=analyst | EXAMPLE: entry-level analytics | daily | 1 in 4 | LIVE | {{DATE}} |

## 2. EMPLOYERS TO CHECK ONE BY ONE

Picked on purpose for fit and working language. Group them by sector if the list grows. An employer
on Greenhouse, Lever or Ashby also gets a row in `ATS-SLUGS.tsv`.

| Employer | Careers page or ATS board | ATS | Why it fits | Language evidence | Checked |
|---|---|---|---|---|---|
| EXAMPLE: Example GmbH | job-boards.greenhouse.io/examplegmbh | Greenhouse | EXAMPLE: sells to 30 countries | EXAMPLE: posting in English, team page English | {{DATE}} |

## 3. DATES (only for tracks with intake windows)

Read on the employer's own site. An aggregator date is a lead, not a date.

| Employer | Programme | Opens | Closes | Source URL | Checked |
|---|---|---|---|---|---|
| EXAMPLE: Example Co | EXAMPLE: graduate scheme | 2026-09-01 | 2026-11-30 | https://example.com/careers/graduates | {{DATE}} |

Rolling, or window not yet published: list here with the date you will look again.

## 4. DEAD LIST. Do not re-test these.

| Board or employer | Why | Date |
|---|---|---|
| EXAMPLE: Example Aggregator | EXAMPLE: three of three leads already closed on the employer's board | {{DATE}} |

## 5. SWEEP ORDER

The order for this track, following `SOURCES.md` section 3: employers on purpose first, then the ATS
sweep, then boards, then `site:` searches. Write the exact URLs in the order to run them.

1.
2.
3.

## 6. DATED BOARD TESTS

The Monday deep pass appends one short section per test: date, method (for example "plain fetch,
status code and count of relevant terms"), and one line per board with what it returned.
