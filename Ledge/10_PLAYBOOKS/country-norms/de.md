# Germany (DE): CV norms

**The machine file is `02_ENGINE/country_norms/DE.json`. It wins.** This page explains it in plain
words. `cv_gate` fails a CV that breaks a rule there. Last checked 27 Nov 2026. Status: partial.
ATLAS rechecks every 7 days.

## The one thing to get right: the language decides the document

A German-language Lebenslauf and an English CV are two different documents, and the same employer
may take either.

- **English CV** (the base case): a short summary is fine, no date of birth, no signature, a photo
  only if the owner wants one.
- **German Lebenslauf** (the `de` variant): tabular, reverse chronological, a personal block with
  date and place of birth and full address, no profile section, dates as `MM/YYYY`, often place,
  date and signature at the end.

Build a German Lebenslauf only when the posting is in German, the role is worked in German, and
`facts.json` shows the owner's German is good enough for the job. A CV in German is a claim about the
owner's German. If the role needs German the owner does not have, it should be screened out, not
answered in English.

## Rules at a glance

| Field | English CV (base) | German Lebenslauf (variant) | Gate |
|---|---|---|---|
| Name | CV | Lebenslauf | file name and PDF title |
| Length | max 2 pages | max 2 pages | FAIL if over |
| Paper | A4 | A4 | FAIL on Letter |
| Photo | optional | optional | no check |
| Date of birth | omit | include | FAIL if on an English CV |
| Marital status, gender | omit | omit | FAIL if present |
| Nationality | only beside a work permit line | same | FAIL if alone |
| Address | city and country | full | FAIL on a street in the English CV |
| Summary | optional | omit | FAIL on a summary in the Lebenslauf |
| References | no named referees; attach employer reference certificates (Arbeitszeugnisse) | same | form checklist |
| Salary | never on the CV; forms often ask, give gross per year in EUR | same | FAIL on a pay figure on the CV |
| Cover letter | expected, 1 page, about 400 words, formal, with place and date | same | FAIL if over the word limit |
| Signature | none on the CV | optional on the CV, customary on the letter | |
| Grades | 1.0 to 5.0, 1.0 best, 4.0 lowest pass | same | FAIL on a converted grade with no issuer |

Public sector variant: the federal service **may not demand a photo**. Do not add one on the belief
that government employers expect it.

## What a German employer expects in the file

A German application is a set: letter, CV and certificates, often merged into one PDF with clear file
names (for example `Jane_Doe_CV.pdf`, `Jane_Doe_Anschreiben.pdf`). Keep under 2 MB unless the
posting allows more. Applicants abroad: phone number with its international code, and say you can
interview online.

## Changing

- Photos: moving away at large and international employers, still common at many traditional firms.
- Length: the federal agency's 2026 guidance for applicants from abroad says two to three pages; the
  general guidance says one to two. Ledge uses 2.
- Salary history: the EU Pay Transparency Directive (2023/970) bars asking applicants about past pay
  once a country has made it law. **Unverified for Germany.** ATLAS checks first each week.

## Contested

- Photo: the federal agency says not required but still common; the federal careers portal says a
  photo may not be demanded. Ledge: optional, left out unless the owner turns it on.
- Length: two readings (1 to 2, or 2 to 3 pages). Ledge: 2. The owner's `style.cv_pages` can be stricter.

## Unverified (no source read this round)

- The grade cut-off line (2.5 or better at some employers).
- The list of common applicant tracking systems (SAP SuccessFactors, Personio, softgarden, Workday,
  Greenhouse).
- Whether salary history questions are now banned in German law.

## Sources

| Source | Read | Backs |
|---|---|---|
| Bundesagentur fuer Arbeit, Den perfekten Lebenslauf erstellen, https://www.arbeitsagentur.de/bildung/bewerbung/lebenslauf | 27 Nov 2026 | length 1 to 2 A4 pages, tabular, date and place of birth, signature not required |
| Bundesagentur fuer Arbeit, Bewerbungsunterlagen, https://www.arbeitsagentur.de/bildung/bewerbung/bewerbungsunterlagen | 27 Nov 2026 | letter, CV, photo, certificates; photo "keine Pflicht mehr, jedoch in vielen Branchen weiterhin ueblich" |
| Bundesagentur fuer Arbeit, ZAV newsletter 06-2026, https://www.arbeitsagentur.de/vor-ort/zav/working-and-living-in-germany/newsletter-iss/06-2026/bewerbungsform | 27 Nov 2026 | no marital status or religion, photo optional, 2 to 3 pages for applicants abroad, PDF and file size checks |
| karriere.bund.de, Bewerbung in der Bundesverwaltung, https://karriere.bund.de/arbeiten-bei-uns/alles-zur-bewerbung | 27 Nov 2026 | "Ein Bewerbungsbild darf nicht verlangt werden" |
| Earlier Ledge research from German official and university careers sources | 20 Aug 2026 | no profile section in official Lebenslauf templates; language as the fault line |
