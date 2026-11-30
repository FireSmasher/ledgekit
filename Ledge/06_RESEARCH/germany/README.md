# Germany market map

Public information about employers and job boards in Germany, collected and checked on 29 Nov 2026.

| File | What it holds |
|---|---|
| `GERMANY-COMPANIES.tsv` | 1,039 employers: startups, scale-ups, Mittelstand, corporates and public bodies, with city, sector, stage, careers page, job system (ATS), slug, whether postings are in English, the source and a check result |
| `../worldwide/ATS-SLUGS-GERMANY.tsv` | 266 of those employers whose public job feed answered. `ats_sweep.py` sweeps them every run when one of your tracks has country DE |
| `GERMANY-BOARDS.tsv` | 35 German job boards, with whether they have an English filter, a feed, job alert emails, and whether automated reading is allowed |

## What the check column means

- **feed_ok**: the company's public job feed answered on the check day. It is swept automatically. A feed can answer with zero open jobs.
- **url_ok**: the careers page answered, but there is no public feed. The daily hunt can visit it (see below).
- **url_dead**: the careers page did not answer a plain request. This is often a bot wall (403) or a timeout, not a dead page. Open it yourself before you drop it.
- **feed_dead**: the feed did not answer for that slug. The slug may have changed.
- **not_checked**: the site rate-limited the check, so nothing is known.

## Visiting careers pages from this list

Turn it on in `00_ME/ledge.config.json`: `"sweep": {"germany_careers": true}`. Optional: `"germany_sectors": ["fintech", "mobility"]` to keep only matching sectors. The daily hunt then visits up to 15 careers pages a run (your own `boards/CAREERS-PAGES.tsv` first), only `url_ok` companies in the cities of your DE tracks, oldest checked first. `python3 07_OPS/ats_sweep.py careers-due` shows what is next.

## Add your own

`python3 07_OPS/ats_sweep.py add <careers-page-url>` adds any company: to the feed list when it has a public feed, otherwise to `boards/CAREERS-PAGES.tsv`.

Cities use one English spelling each (Munich, Cologne, Nuremberg, Hanover). A company in several cities is listed under the first, with the others in the note.

About 330 rows were added in a second pass on 29 Nov 2026 (VC portfolios, smaller cities, public sector). Many of their careers links were guessed, so trust the `verified` column: only `url_ok` pages are visited and only `feed_ok` rows have a feed. `url_dead` and `not_checked` rows are kept for reference and skipped.
