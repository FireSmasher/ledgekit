# Ireland (IE): CV norms

**The machine file is `02_ENGINE/country_norms/IE.json`. It wins.** This page explains it in plain
words. `cv_gate` fails a CV that breaks a rule there. Written 27 Nov 2026 (new country, not in the
earlier Ledge research). Status: partial. ATLAS rechecks every 7 days.

## The things to get right

1. **No photo, no date of birth, no gender, no marital status.** Irish equality law protects nine
   grounds (among them age, gender, civil status and family status). A photo is supplied only when the
   form asks for one.
2. **One or two full pages.** Half a second page reads as unfinished.
3. **Forms and closing dates.** Application forms are common, and a form that arrives after the
   closing date may not be considered.

## Rules at a glance

| Field | Rule | Gate |
|---|---|---|
| Length | 1 or 2 full pages | FAIL if over 2 |
| Paper | A4 | FAIL on Letter |
| Photo | omit (only if the form asks) | FAIL if present |
| Date of birth, marital status, gender | never | FAIL if present |
| Nationality | only beside a work permit line | FAIL if alone |
| Address | full address allowed | |
| Section order | contact, summary, experience, education, skills, interests, references | FAIL if different; education may go first early in a career |
| Interests | include when facts hold them | WARN if missing |
| References | "References available on request" | FAIL on named referees |
| Salary | never on the CV; gross per year in EUR | FAIL on a pay figure on the CV |
| Cover letter | expected, 1 page, about 400 words | FAIL if over |
| Signature | none | |
| Grades | degree classes 1.1, 2.1, 2.2, 3rd, Pass; Leaving Certificate H1 to H8 | |

Graduates: gradireland suggests listing Leaving Certificate subjects and grades (not the Junior
Certificate), plus the degree grade or predicted grade.

## Changing

- Salary history: the EU Pay Transparency Directive (2023/970) bars asking about past pay once a
  country has made it law. **Unverified for Ireland.** ATLAS checks first each week.

## Contested

- References: Irish CV guides citing the state job service say "available on request" is fine; some
  guides have graduates list two referees. Ledge: on request. Names go on the form, with consent.
- Address: gradireland lists the address as a must; many employers accept city and county. Ledge
  prints what `facts.json` holds.

## Unverified (no source read this round)

- The 2.1 cut-off at graduate programmes.
- Paper size (A4 assumed, standard in Ireland), date style, spelling, signature.
- Work permit line on the CV.
- Common applicant tracking systems (Workday, SAP SuccessFactors, Greenhouse, Taleo).
- The state job service page itself (jobsireland.ie tips page returned "not found" on 27 Nov 2026;
  the references rule rests on guides that cite it).

## Sources

| Source | Read | Backs |
|---|---|---|
| EURES, Living and working conditions: Ireland, https://eures.europa.eu/living-and-working/living-and-working-conditions-europe/living-and-working-conditions-ireland_en | 27 Nov 2026 | one to two pages; photo only if requested; interests; forms and closing dates |
| gradireland, How to write a graduate technical CV, https://gradireland.com/careers-advice/how-write-graduate-technical-cv | 27 Nov 2026 (page dated 24 Nov 2023) | one or two full pages; address a must; no photo, date of birth, gender or ethnicity; personal statement often not needed; Leaving Certificate grades |
| gradireland, Creating a CV and cover letter for graduate HR jobs, https://gradireland.com/careers-advice/cvs-applications-and-tests/creating-cv-and-cover-letter-graduate-hr-jobs | 27 Nov 2026 (search excerpt) | no date of birth, gender, ethnicity or marital status; two pages |
| Citizens Information, Equality in the workplace, https://www.citizensinformation.ie/en/employment/equality-in-work/equality-in-the-workplace/ | 27 Nov 2026 (search excerpt) | nine protected grounds |
| cvtemplate.ie, CV references example (Ireland), https://cvtemplate.ie/references-on-a-cv/ | 27 Nov 2026 (search excerpt) | "References available on request" |
