# France (FR): CV norms

**The machine file is `02_ENGINE/country_norms/FR.json`. It wins.** This page explains it in plain
words. `cv_gate` fails a CV that breaks a rule there. Last checked 27 Nov 2026. Status: partial.
ATLAS rechecks every 7 days.

## The things to get right

1. **Language.** A French-language posting gets a French CV and letter. English only when the posting
   is in English or says English is the working language. Build in French only if `facts.json` shows
   the owner can work in French.
2. **A target job title under the name.** French CVs open with the job you want (for example
   "Chargee de projet marketing, trilingue"). The section order in the norm file puts `target_title`
   right after contact, so a CV without it fails the order check.
3. **The letter matters.** The lettre de motivation is expected, one page, formal, and must show
   knowledge of the company.

## Rules at a glance

| Field | Rule | Gate |
|---|---|---|
| Length | max 2 pages, 1 page for students and new graduates | FAIL if over |
| Paper | A4 | FAIL on Letter |
| Photo | optional, left out unless the owner turns it on | no check |
| Date of birth, marital status, gender | omit | FAIL if present |
| Nationality | only beside a work permit line | FAIL if alone |
| Address | city and country | FAIL on a street |
| Section order | contact, target title, experience, education, languages, skills, interests | FAIL if different |
| Interests | include when facts hold them | WARN if missing |
| References | omit, no referees on the CV | FAIL on named referees |
| Salary | never on the CV; forms ask for "pretentions salariales": answer gross per year (brut annuel) in EUR | FAIL on a pay figure on the CV |
| Cover letter | expected, 1 page, about 400 words, formal, with place and date | FAIL if over |
| Signature | optional on the CV, customary on the letter | |
| Grades | 0 to 20 scale | see below |

## Grades: the /20 trap

French grades run from 0 to 20 and 20 is almost never given. 10 is a pass, 12 "assez bien", 14
"bien", 16 and above "tres bien". Read as a percentage, 16/20 looks like 80% and under-sells a very
good grade. **Always print N/20 with the mention beside it when one was awarded.** Never turn it into
a percentage or a GPA. A foreign grade keeps its own scale.

## Changing

- Photos are declining under the anonymous CV debate and anti-discrimination pressure.
- Salary history: the EU Pay Transparency Directive (2023/970) bars asking about past pay once a
  country has made it law. **Unverified for France.** ATLAS checks first each week.

## Contested

- Photo: long standard and still common, but declining and a discrimination risk. Ledge: optional,
  left out by default. Leaving it out cannot hurt.
- Date of birth: EURES calls age optional; the labour code (L1221-6) says what an employer asks must
  have a direct and necessary link to the job. Ledge: omit.
- Signature: EURES shows a signature at the bottom right of the CV; most current guidance does not.
  Ledge: optional.

## Unverified (no source read this round)

- One page for students (common advice, no official source read).
- Date style on a French-language CV (`MM/YYYY` chosen).
- Place and date on the letter (common practice, no source read).
- Paper size (A4 assumed, standard in France).
- Common applicant tracking systems (Workday, SmartRecruiters, Taleo, Teamtailor, Welcome to the Jungle).

## Sources

| Source | Read | Backs |
|---|---|---|
| EURES, Living and working conditions: France, https://eures.europa.eu/living-and-working/living-and-working-conditions-europe/living-and-working-conditions-france_en | 27 Nov 2026 | max 2 pages; marital status, age and nationality optional; title section; interests; letter max 1 page; signature on CV |
| Legifrance, Code du travail, Article L1221-6, https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006900845/ | 27 Nov 2026 | information asked of a candidate must link directly to the job |
| HelloWork, CV anonyme et discriminations a l'embauche 2025, https://www.hellowork.com/fr-fr/medias/cv-anonyme-discriminations-embauche-2025.html | 17 Aug 2026 | photo declining |
| Erudera, French grading system, https://erudera.com/france/french-grading-system/ | 17 Aug 2026 | /20 scale and mentions |
| Earlier Ledge research | 17 Aug 2026 | no referees on the CV; salary as gross annual euros |
