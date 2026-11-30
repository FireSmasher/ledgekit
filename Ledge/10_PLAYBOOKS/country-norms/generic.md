# Generic fallback: any country with no norms file yet

Machine file: `02_ENGINE/country_norms/GENERIC.json` (code `ZZ`, wins if this page disagrees).
Last reviewed 27 Nov 2026.

**When it is used.** Only when a posting's country has no `<CC>.json` in `02_ENGINE/country_norms/`.
Every build that uses it is flagged **"norms unknown, ATLAS to research"** in the build log, the daily brief
and the application row. ATLAS writes the real file for that country before the next weekly refresh.

**How it was chosen.** On every rule where countries disagree, the fallback takes the version that cannot
hurt.

| Rule | Fallback |
|---|---|
| Document name | CV |
| Language | The posting's language. If it is not English, stop and ask the owner. |
| Length | 1 page early in a career, at most 2. |
| Paper | A4 |
| Photo, date of birth, marital status, gender | Leave out. |
| Nationality | Only next to a work permit fact. |
| Work permit | One plain line in the header when facts hold a true line for that country. |
| Address | City and country. |
| Dates | MMM YYYY. |
| Section order | Contact, summary (optional), education, experience, skills, languages, interests. |
| References | On request. Never name people unasked. |
| Salary | Not on the CV. On the form: a researched gross range with period and currency named. |
| Cover letter | Send one. One page, about 350 words. |
| Signature | None. |
| Grades | The real grade, its scale and which end is best. |
| File | PDF, one column, no tables or text boxes, under 2 MB. |

## Traps the fallback cannot see (check before building)

- **Letter paper.** The US, Canada, Mexico, the Philippines and some others use Letter, not A4.
- **A photo is expected** in some markets (for example parts of the Gulf). Leaving it out there is a mistake,
  but a smaller one than adding a photo where it is unwelcome.
- **A signed, dated CV or attached certificates** are the habit in parts of Europe.
- **Selection criteria.** Some public sector and Australian postings need a separate answer to each listed
  criterion. If a posting lists criteria, the build stops and asks.
- **Local language.** Many countries expect the local language even for strong English speakers.

If any of these may apply, the build stops for the owner instead of sending on the fallback.

## Sources

The fallback is not a country's research. It rests on the Ledge standing rules
(`install/COUNTRY-NORMS-SCHEMA.md`) and on two official sources that show the worldwide move away from
personal data on CVs:

| Source | Read | Backs |
|---|---|---|
| [TAFEP, preparing fair job application forms](https://www.tal.sg/tafep/employment-practices/recruitment/preparing-job-application-forms) | 27 Nov 2026 | leave out age, gender, marital status, photo |
| [US EEOC, prohibited employment policies and practices](https://www.eeoc.gov/prohibited-employment-policiespractices) | 27 Nov 2026 | photo only after an offer |
