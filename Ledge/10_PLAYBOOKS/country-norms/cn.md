# China, mainland (CN): resume norms

**The machine file is `02_ENGINE/country_norms/CN.json`. It wins.** This page explains it in plain
words. `cv_gate` fails a resume that breaks a rule there. Written 27 Nov 2026 (new country, not in the
earlier Ledge research). Status: partial. ATLAS rechecks every 7 days.

## The one thing to get right: Chinese or English decides the document

- **Domestic and state-owned employers** expect a **Chinese resume** (the `zh` variant): a formal
  ID-style photo and date of birth in the personal block, education first, dates as `YYYY.MM`.
- **Foreign firms** and firms whose working language is English take an **English or bilingual
  resume**. A photo and date of birth are optional there.
- Keep both ready. Build a Chinese resume only if `facts.json` shows the owner can work in Chinese.
- Check the official English or Chinese name of every school before printing it.

## Rules at a glance

| Field | English resume (base) | Chinese resume (variant) | Gate |
|---|---|---|---|
| Length | 1 page early career, max 2 | same | FAIL if over |
| Paper | A4 | A4 | FAIL on Letter |
| Photo | optional | include (formal ID photo) | WARN if facts hold a photo and it is missing |
| Date of birth | optional | include | WARN if missing |
| Gender | omit | optional | FAIL on an English resume |
| Marital status | never | never | FAIL if present |
| Nationality | only beside a work permit line | same | FAIL if alone |
| Address | city and country | same | FAIL on a street |
| Section order | contact, education, experience, leadership, skills, languages, interests | same | FAIL if different (experienced: experience first) |
| References | omit | omit | FAIL on named referees |
| Salary | never on the resume; forms ask; gross per month before tax in CNY, say how many monthly payments a year (unverified) | same | FAIL on a pay figure on the resume |
| Cover letter | optional | only if asked | |
| Grades | GPA as on the transcript, with its scale; class ranking common | same | never converted |

Since a 2019 notice from the labour ministry and eight other departments, employers may not set
gender conditions or ask women about marriage and childbearing. That is why marital status is "never"
everywhere and gender stays out of the English resume.

## Screening calendar

Campus recruitment (xiaozhao) runs on a calendar: autumn applications usually close between October
and December. Online application forms and written tests come before interviews. State-owned
employers often ask for political status on the form; Ledge never prints it unless the owner adds it
to `facts.json`.

## Contested

- Photo: standard on a Chinese resume, optional for foreign firms. The split is by language.
- Gender: printed on many Chinese templates, but gender conditions in hiring are barred. Ledge:
  omit on English, owner's choice on Chinese.

## Unverified (no source read this round)

- How pay is quoted on forms (monthly gross and number of payments a year).
- Referees, cover letter habit, address detail, work permit line, summary.
- Common applicant tracking systems (Beisen, Moka, Workday at foreign firms).

## Sources

| Source | Read | Backs |
|---|---|---|
| Johns Hopkins Carey Business School, Resume Guide for China, https://carey.jhu.edu/sites/default/files/2019-09/Resume%20template%20for%20China.pdf | 27 Nov 2026 (guide dated Sep 2019) | A4; 1 page most common; section order; date of birth; headshot; political status for state-owned firms; GPA as on transcript |
| Rutgers Business School, Career resources for positions in China, https://myrbs.business.rutgers.edu/sites/default/files/uploads/mfina-students/career-resources-china.pdf | 27 Nov 2026 | 1 page, at most 2; both language versions; formal photo optional by company; campus deadlines October to December |
| Notice on further regulating recruitment to promote women's employment, 18 Feb 2019 (labour ministry and eight departments), text at https://www.chinalawtranslate.com/notice-on-further-regulating-recruitment-to-promote-equal-employment-of-women/ | 27 Nov 2026 | no gender conditions, no questions about marriage and childbearing |
