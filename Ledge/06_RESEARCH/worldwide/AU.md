# Australia (AU), ATLAS country desk

A general guide for applying to jobs in Australia, for an owner of any nationality, field or seniority.
Facts were checked on 25 Nov 2026 unless a line says otherwise. [Sn] points to section E.
Visa rules, fees and pay floors change every 1 July and sometimes in between: ATLAS re-checks section B
against the Home Affairs pages before any form answer relies on it, and at least once a month.

**Who reads this file**
- ATLAS turns section A into `02_ENGINE/country_norms/AU.json` (the machine rules `cv_gate` enforces).
- FORGE uses the checklist under A when it builds a CV or letter for an Australian posting.
- SCOUT uses section D (boards) and the KILL and FLAG phrases in section C.
- HANDS uses the FORM ANSWERS block in section C. Your own `01_PROFILE/ANSWER BANK.md` and
  `01_PROFILE/facts.json` (`work_authorisation[]`) always win over the templates here.

**What this file does not decide.** Which visa you can get depends on your own passport, age, degree and
work history. Write your own verified status, with sources, in `01_PROFILE/02-authorisation.md`. If a
move abroad touches a permit you hold somewhere else, that is your own question to check with that
country's authority or an adviser. You own it; Ledge does not rule on it.

**Known gaps (read before trusting a line)**
1. Several Home Affairs visa pages load their content only by script. Some figures (the 482 visa charge)
   come from law firm alerts, not from Home Affairs itself. They are marked "secondary".
2. The official QILT graduate outcomes report was not opened; the salary band rests on press reports of it.
3. The 2026 to 2027 Skilling Australians Fund levy table was read once; check it again before quoting it.
4. Routes to permanent residence (186, 189, 190, 858) were not researched here.

## A. CV AND APPLICATION NORMS 2026

- **Name of the document.** "Resume" is the common word; "CV" is understood.
- **Length.** University careers services say 1 to 2 pages for students and graduates, 2 at most [S12][S13].
  Experienced hires: 2 pages is normal, 3 only with long relevant history (recruiter habit, not sourced here).
- **Photo, date of birth, age, gender, marital status.** Leave them out. Macquarie University lists photo,
  date of birth, age and gender among items to leave off; ANU: "date of birth is not required on
  Australian resumes" [S12]. Background on anti-discrimination law: [S14].
- **Nationality and visa line.** Keep nationality off the resume. Employers ask about work rights on the
  form: "most Australian-based employers will ask if you have the legal right to work in Australia"
  (Victoria University) [S12]. Sydney Uni says international candidates "may benefit from indicating their
  visa status and work rights" [S12]. Ledge rule: add one line under the contact details
  (`work_authorisation[].cv_line`, for example "Work rights: full, Australian permanent resident" or
  "Visa: would need sponsorship to work in Australia") only when the form has no work-rights question.
- **Address.** City and country only. No street address.
- **Format and ATS.** One column, plain headings, PDF or DOCX as the form asks. Graduate recruiting is
  dominated by a few platforms: Prosple surveyed more than 150 graduate employers and found "just three
  platforms make up over a third of the market" (Taleo, Workday, SuccessFactors) [S15]. PageUp is common in
  universities and the public sector [S15]. Startups and tech firms mostly use Greenhouse, Ashby or Lever,
  which need no account to apply.
- **Spelling.** Australian (British) English. Write "program" or "programme" the way the posting does.
- **Grades.** Australian readers know HD/D/C/P and a GPA out of 7. Show your real grade with its scale
  ("EXAMPLE: 15.2/20, French scale" or "EXAMPLE: 3.6/4.0, US scale"), plus a class rank if you have one,
  which needs no conversion. Never convert to a 7-point GPA yourself (no official converter was found).
- **Cover letter.** Expected for most private-sector applications, one page. If a posting asks for
  "selection criteria" or "key capabilities" (mostly the public sector), each criterion needs its own short
  STAR answer.
- **Referees.** "Available on request" unless the form asks for names.
- **Graduate scheme calendar.** The main graduate intake starts in February or March. Government
  graduate programmes ran applications March to April 2026 for the 2027 intake, with offers Oct to Dec 2026
  (DFAT, ATO) [S9]; Finance says "recruitment for the 2028 Program will commence in March 2027" [S9].
  Large consulting firms reopen early in the year [S11]. Some employers run a mid-year or spring intake
  (one bank lists a "Spring Intake" graduate program [S16]; one Big 4 firm lists a "July Start" graduate
  role [S20]). Summer internships ("vacationer" programmes) run in the Australian summer, Nov to Feb, and
  are recruited months before. An internship outside that season usually comes from a startup or an
  off-cycle posting.
- **Experienced hires.** Hiring is rolling all year, often through agency recruiters on Seek and LinkedIn.
  Notice periods of 2 to 4 weeks are common (recruiter habit, not sourced here).
- **Tests and assessment centres.** Big graduate employers use online tests, a recorded video interview,
  then an assessment centre or interview day. The ATO's stages were application, online activities,
  interview [S9].
- **Salary band (graduates).** QILT figures as reported in the press: taught master's graduates had a
  median of A$91,300 a few months after finishing (A$116,000 after three years); bachelor's graduates
  A$69,000, rising to A$91,000 [S17]. Salaries are quoted with or without superannuation (the employer's
  pension payment); always check which.

### Ledge build rules for AU (FORGE checklist)

1. Two pages at most. One page is fine for a student or graduate.
2. No photo, date of birth, age, gender, marital status or nationality.
3. Location line: "{{CITY}}, {{COUNTRY}}". No street address.
4. One column, standard headings (Education, Experience, Projects, Skills), no tables or text boxes,
   PDF unless the form asks for DOCX.
5. Grades with their real scale. Never a made-up GPA or equivalence.
6. Australian or British spelling; match the posting's own "program" or "programme".
7. Referees: "Available on request".
8. One-page cover letter, always, unless the form has no place for one.
9. "Selection criteria" or "key capabilities" in the posting: one STAR answer per criterion.
10. Work-rights answer: from `facts.json` `work_authorisation[]` for AU, word for word. Never claim
    Australian work rights you do not hold.
11. Run the KILL and FLAG phrase check in section C before building anything.

## B. PUBLIC VISA ROUTES (any nationality)

Which row fits you depends on your passport, age and work history. Citizens of Australia and New Zealand,
and Australian permanent residents, need none of this. New Zealand citizens can normally live and work in
Australia on arrival (Special Category visa, subclass 444; not re-checked in this file's sources).

| Route | Who it is for | Key rule (quote) | Pay floor | Cap or lottery | Who applies | Source |
|---|---|---|---|---|---|---|
| Working Holiday (subclass 417) and Work and Holiday (subclass 462) | Young people holding a passport on the program list. Each country has its own terms; some 462 countries need a government letter or an education and English test | First 462 page: "You must be 18 to 30 years old (inclusive) when you apply" and "apply from outside Australia" (a few passports have a higher age cap; check your country's row). Condition 8547 "limits you to a maximum period of 6 months' work with any one employer." | none | 462 places are capped per country each year; some countries go through a ballot | you, no employer needed | [S1][S3] |
| Training visa (subclass 407) | Internships and structured workplace training | The sponsor needs "an approved Training visa nomination for you, unless your sponsor is a Commonwealth agency". From 12 Nov 2026: "Applicants must be outside Australia when they apply for a Training visa and when we grant it." | none found | none found | employer (approved sponsor) | [S5][S8] |
| Skills in Demand (subclass 482), Core Skills stream | Skilled full-time roles | The occupation must be on the Core Skills Occupation List (it includes, for example, Management Consultant 224713, Data Analyst, Data Scientist, Marketing Specialist, ICT Business Analyst, Management Accountant, plus many trades, health and engineering roles) [S4]. "have at least 1 year relevant work experience in your nominated occupation or a related field"; the visa lets you "work in Australia for up to 4 years". Some occupations carry caveats (Management Consultant: not in a business under A$1m turnover or under 5 staff) [S4] | "AUD79,423 for Nomination applications lodged on and between 1 July 2026 and 30 June 2027." [S6] | none | employer (approved sponsor) | [S4][S6][S18] |
| 482 Specialist Skills stream | High earners in most occupations | income floor only | "AUD146,576 for Nomination applications lodged on and between 1 July 2026 and 30 June 2027." [S6] | none | employer | [S6] |
| Temporary Graduate (subclass 485) | Graduates of Australian study only | "have held a Student visa in the last 6 months" and "have a recent qualification in a CRICOS-registered course" | none | none | you | [S19] |

**482 costs (employer side).** Nomination "AUD330"; sponsor approval "AUD420"; Skilling Australians Fund
levy, for example "a business with an annual turnover of more than AUD10 million per year that wishes to
nominate a SID worker for a period of 4 years would be liable to pay a levy of AUD7,200" [S7]. Visa charge
about A$4,015 (law firms, secondary; Home Affairs loads the price by script) [S18].

**The weak points.** A new graduate with no full-time work often fails the 482 one-year experience rule;
whether past roles count is for the employer's migration agent to decide. A 462 or 417 caps you at 6 months
per employer, so it cannot cover a whole first year at one firm.

## C. POSTING PHRASES AND FORM ANSWERS

**Ledge default.** The visa need is stated, never used as a filter. A posting is KILLed only when it states a
hard legal bar you do not meet. You can add stricter rules in `ledge.config.json` `tracks[].kill_rules`.

**KILL phrases if you lack that status (quote the phrase in the log):**
- "Australian or New Zealand citizen or permanent resident" (common in Big 4 graduate programs and all
  Australian government graduate programmes) [S9][S20]
- "full working rights in Australia or New Zealand"
- "long-term (3+ years) working rights" or "(4+ years) working rights" (some consulting graduate roles) [S11]
- "You must currently reside lawfully in Australia" [S21]
- Any security clearance (Baseline, NV1, NV2), or "Australian citizen" on its own.
- A student visa with full working rights after graduation named as the only non-citizen route.

**FLAG phrases (keep the posting, add a note):**
- "unable to sponsor visas" or "will not sponsor" with no rights line: state your need, apply anyway.
- "valid working rights" with no length or type named.
- "Working Holiday visa holders welcome" (fits only if you hold a 417 or 462).
- "sponsorship may be considered", or no visa line at all.
- Open to "visa holders" but "does not sponsor students or graduates for residency purposes" [S20].

### FORM ANSWERS (HANDS reads this)
Your `01_PROFILE/ANSWER BANK.md` wins on any wording it already has. The values come from your own
`facts.json` `work_authorisation[]` row for AU. Never pick an option that claims a right you do not hold.

- "Are you legally authorised to work in Australia?": "Yes" only if your AU row says citizen, permanent
  resident or a valid visa with work rights. Otherwise "No." Free text: "No, not yet. I will need a work visa
  for this role."
- "Will you now or in the future require sponsorship?": "Yes" whenever `needs_sponsorship` is true. Never
  select an option containing "I do not require sponsorship" in that case.
- Internship sponsorship sentence (template): "Yes. For this internship I would need an employer-sponsored
  Training visa (subclass 407)." [S5]
- Full-time sponsorship sentence (template): "Yes. I would need an employer-sponsored Skills in Demand visa
  (subclass 482)." [S6]
- Working holiday holder (template): "I hold a {{417 or 462}} visa valid until {{DATE}}. It allows up to 6
  months with one employer."
- Start date and notice period: from `ANSWER BANK.md`. If the posting's own intake is later than your
  date, give the posting's date.

EXAMPLE (invented): Jane Doe, a graduate with no Australian status, applies to an Example Pty Ltd analyst
role. Form: authorised "No"; sponsorship "Yes"; free text "Yes. I would need an employer-sponsored Skills in
Demand visa (subclass 482)." The resume shows no visa line, because the form asked.

## D. WHERE TO FIND JOBS

- **Public company boards.** `06_RESEARCH/worldwide/ATS-SLUGS-WORLDWIDE.tsv` lists public Greenhouse,
  Lever and Ashby boards with Australian roles (rows with AU in `cc`). SCOUT reads them through the public
  APIs (no account, no login) [S22]. Add your own rows.
- **General boards (account usually needed, read only):** Seek (the largest local board), LinkedIn,
  Indeed Australia, Jora.
- **Graduate and student boards:** GradConnection and Prosple list graduate programs, internships and
  their open and close dates [S15][S16].
- **Public sector:** APSJobs and state government job sites. Most roles need Australian citizenship.
- **Own-site employers** (banks, Big 4, consulting, big tech): most use Workday, Taleo, SuccessFactors,
  iCIMS or PageUp and need an account. Ledge never creates accounts: such a posting is parked for you.

## E. SOURCES (read 25 Nov 2026 unless stated)

1. https://immi.homeaffairs.gov.au/what-we-do/whm-program/latest-news (Working Holiday Maker news page, last updated 17/11/2026), and https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/work-holiday-462/first-work-holiday-462 (last updated 5/11/2026): age, apply from outside Australia, condition 8547.
3. https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/work-holiday-417 (program list by passport; open it for your own country's terms).
4. https://www.legislation.gov.au/F2024L01620 (LIN 24/089, Core Skills Occupation List, compilation 7 Nov 2025): "Management Consultant 224713 11, 13"; caveat 11 "annual turnover of less than AUD1,000,000"; caveat 13 "fewer than 5 employees".
5. https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/changes-to-training-visa-407-application-rules (last updated 30/10/2026): "From 12 November 2026, new rules change where you can apply for and be granted a Training visa (subclass 407)."
6. https://immi.homeaffairs.gov.au/visas/employing-and-sponsoring-someone/sponsoring-workers/nominating-a-position/salary-requirements (last updated 21/09/2026).
7. https://immi.homeaffairs.gov.au/visas/employing-and-sponsoring-someone/sponsoring-workers/learn-about-sponsoring/cost-of-sponsoring (last updated 18/11/2026).
8. https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/training-407/occupational-training-types (search snippet: "enhance skills" nomination type).
9. https://www.finance.gov.au/about-us/careers/graduate-and-early-career-pathways/graduate-program ; https://www.dfat.gov.au/careers/dfat-aps-careers/graduate-program ; https://ato.gov.au/about-ato/careers/entry-level-programs/the-ato-graduate-program/apply-for-the-graduate-program (search snippets).
11. https://www.bain.com/careers/recruiting/australia-graduate-recruitment/ ; https://www.mckinsey.com/au/careers/business-analyst-recruitment (search snippets).
12. https://students.mq.edu.au/careers/applying/resumes-cvs ; https://study.anu.edu.au/stories/resume-tips-university-students-6-things-actually-work ; https://sydney.edu.au/careers/students/careers-support-for-international-students/finding-work.html ; https://www.vu.edu.au/node/10892711 (search snippets).
13. https://ielts.com.au/australia/about/news-and-articles/article-how-to-write-a-resume-in-english-that-gets-you-interviews (snippet).
14. https://www.humanrights.gov.au/our-work/employers/quick-guide-australian-discrimination-laws (read 17 Aug 2026).
15. https://recruiters.prosple.com/resources-all/post/what-tech-should-you-use-to-manage-your-graduate-recruitment (snippet); https://www.adelaide.edu.au/hr/systems/recruitment (snippet).
16. https://au.gradconnection.com/ (graduate program listings with intake names and dates).
17. https://www.timeshighereducation.com/node/743010 (reports the QILT Graduate Outcomes Survey, longitudinal).
18. https://hallandwilcox.com.au/news/higher-migration-salary-thresholds-and-visa-fees-from-1-july-2026-what-employers-need-to-know/ ; https://www.roammigrationlaw.com/news/whats-changing-from-1-july-2026-higher-salary-thresholds-visa-charges-and-government-fees/ (secondary: visa charge A$3,210 to A$4,015).
19. https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/temporary-graduate-485 (last updated 5/11/2026).
20. https://www.ey.com/en_au/careers/2027-graduate-program-student-opportunities ; https://www.grantthornton.com.au/careers/student-opportunities/faqs/ (snippets).
21. https://www.deloitte.com/au/en/careers/students/international-students.html: "You must currently reside lawfully in Australia"; "Those positions that accept international students will explicitly state so in the job description."
22. Public ATS APIs: boards-api.greenhouse.io/v1/boards/<slug>/jobs, api.lever.co/v0/postings/<slug>, api.ashbyhq.com/posting-api/job-board/<slug>.
