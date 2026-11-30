# United Kingdom (GB), country guide for ATLAS, FORGE, SCOUT and HANDS

General guide for an applicant of any nationality, field and seniority. It holds no facts about the
owner. The owner's own status lives in `01_PROFILE/02-authorisation.md` and `facts.json`
(`work_authorisation[]`), and those always win over anything here. The norms file is
`02_ENGINE/country_norms/GB.json` (ISO code GB; `ledgecfg` maps UK to GB).

Sources were read on 25 Nov 2026 (Youth Mobility re-read 27 Nov 2026). Numbers in [brackets] point to
section F. **Rules, fees and salary floors change. ATLAS re-reads gov.uk before any visa line or salary
figure is used, and refreshes this file on its weekly run.**

**Gaps first (not checked, so not cleared):** the Scale-up visa page (slug not found); the start date of
the current Immigration Skills Charge (secondary sources only [S14]); no CV norm source dated 2026 (the
newest are Prospects, May and June 2025); what Government Authorised Exchange scheme operators charge
the employer.

---

## A. CV AND APPLICATION NORMS 2026

| Item | UK norm | Source |
|---|---|---|
| Name | "CV", not "resume" | [S1] |
| Length | Up to two A4 pages: "'We recommend CVs are no longer than two A4 pages,' says the careers service team at the University of Chester." One tight page is fine for a graduate. | [S2] |
| Photo | None. "Your date of birth is irrelevant and unless you're applying for an acting or modelling job you don't need to include a photograph." | [S2] |
| Date of birth, gender, marital status | Leave out (same sentence; Equality Act reasoning). | [S1][S2] |
| Work status line | Not on the CV as a rule; the form asks right to work separately. If a line helps, one short line in the header, EXAMPLE: "Visa: will need UK Skilled Worker sponsorship". Never hide it. | [S1] |
| Address | City and country only. | [S1] |
| References | Leave out. "You can say 'references available upon request' but most employers would assume this to be the case" | [S2] |
| Format and ATS | One column, standard headings, "Use a font size between 10 and 12". Mirror the job's keywords: "CVs are screened for keywords from job descriptions and are then sorted into priority shortlisting" | [S2] |
| Grades | UK readers think in First / 2:1 / 2:2 and many schemes filter at 2:1. Write the real grade with its scale (EXAMPLE: "15.8/20 (French scale)"). Never write "First-class equivalent" unless an official body (Ecctis) has issued that statement for the owner. | [S1] |
| Cover letter | Expected on direct and startup applications, one page. Big graduate schemes often swap it for form questions with word limits. | [S1] |
| ATS seen locally | Startups and scale-ups: Greenhouse, Ashby, Lever (no account). Corporates: Workday, SuccessFactors, Eightfold or Phenom, Avature, iCIMS, SmartRecruiters. | 25 Nov 2026 probes |
| Graduate calendar | Banks open early July to late August and close late October to mid November. Consulting opens August to mid September and closes late October to late November. Big 4 are rolling. After late November, what is left is rolling schemes, startups and off-cycle roles. | [S16]-[S19] |
| Assessment | Online tests, a video interview, then an assessment centre: "case studies group discussions in-tray exercises presentations psychometric tests role play social events written tests." Every timed test or video step is the owner's to do himself, with its deadline. | [S3] |
| Graduate pay | ISE 2025 median graduate starting salary £33,000 (search snippet). | [S15] |

### FORGE checklist for UK

- [ ] File name and heading say "CV". Up to 2 A4 pages; 1 page preferred for a graduate.
- [ ] No photo, date of birth, age, gender, marital status, signature or date.
- [ ] Header: name, city and country, phone, email, LinkedIn. Optional work status line from `work_authorisation[GB].cv_line`.
- [ ] One column, standard section names (Education, Experience, Skills), 10 to 12 pt, no tables or text boxes, PDF unless the form asks for Word.
- [ ] Grades exactly as in `facts.json`, with scale. No invented UK class.
- [ ] Degree in progress says "expected Mon YYYY".
- [ ] No references section.
- [ ] Cover letter: one page for direct and startup applications. On scheme forms, answer each question inside its word limit.
- [ ] Use the posting's exact keywords in the experience bullets, only where `facts.json` backs them.
- [ ] Kill-scan the posting with section C before building.

---

## B. PUBLIC VISA ROUTES (any nationality)

British and Irish citizens, and people with settled or pre-settled status, need no visa. Anyone else
holding a current permission (Graduate, dependant, Youth Mobility, HPI): check what it allows in
`02-authorisation.md`.

| Route | Who it fits | Key rule (verbatim) | Floor and cost | Source |
|---|---|---|---|---|
| **Skilled Worker** | Main route for a full-time job with a licensed sponsor; possible for some internships | "you'll be working for a UK employer that's been approved by the Home Office"; graduate-level codes only ("If your occupation code is listed as a 'higher skilled' job, you can apply"). English "to at least level B2 on the Common European Framework of Reference for Languages ( CEFR ) scale", or "a degree from an institution that was outside the UK and taught in English". Apply "up to 3 months before the day you are due to start work". | "the 'standard' salary rate of at least £41,700 per year, or the 'going rate' for your job, whichever is higher". New entrant: "You can be paid 70% of your job's standard going rate if your salary will be at least £33,400 per year and one of the following applies: you're under 26 on the date you apply" (other new-entrant conditions are listed on the page). New-entrant stays: "Your total stay in the UK cannot be more than 4 years". Fee "up to 3 years - £819 per person"; healthcare surcharge "usually £1,035 per year". Decision "usually ... within 3 weeks". | [S4] |
| Skilled Worker going rates | Look up the job's occupation code | Use Table 1 of Appendix Skilled Occupations (points options A to E) for a first-time applicant. Table 2 (options F to J) is only for someone "granted permission as a Skilled Worker under the rules in place before 4 April 2024". EXAMPLES from Table 1 (standard / 90% / 80% / 70%): 2431 Management consultants and business analysts £50,200 / 45,200 / 40,200 / 35,100; 2422 Finance and investment analysts £45,800 / 41,200 / 36,700 / 33,400; 2134 Programmers and software developers £54,700 / 49,200 / 43,700 / 38,300. A new entrant needs "£33,400 per year and 70% of the going rate", whichever is higher. | Look up your own code every time | [S5][S23] |
| Not sponsorable for new applicants | Some codes | 3544 Data analysts is sponsorable "ONLY ... if the applicant was granted permission as a Skilled Worker under the rules in place before 22 July 2025". Many "Data Analyst" postings sit under 3544. | | [S23] |
| Employer cost, Skilled Worker | | Sponsor licence "£611" small, "£1,682" medium or large; "Most applications are dealt with in less than 8 weeks." Certificate "Worker ... £525". Immigration Skills Charge: "First 12 months £480 £1,320 Each additional 6 months £240 £660" (small, medium or large). | About £1,320 a year plus £525, for a firm that already holds a licence | [S6] |
| **Temporary Work, Government Authorised Exchange (GAE)** | Internships and work experience through an approved scheme | "want to come to the UK for a short time for work experience or to do training ... through an approved government authorised exchange scheme". "a visa for a maximum of 12 months or 24 months". Schemes include "GTI intern scheme", "BUNAC - Intern UK", "AIESEC internships", "International Internship Scheme", and an Erasmus+ scheme "for Erasmus+ participants undertaking eligible traineeships". "Your employer must make sure your job pays at least the minimum wage". | Fee "£340"; surcharge £1,035 a year; £1,270 savings. Home Office certificate charge "£55"; the scheme operator's own charge not found. | [S6][S7][S8] |
| **Graduate visa** | People finishing a UK degree on a Student visa | Needs "your current visa is a Student visa". "18 months if you apply on or after 1 January 2027". | | [S11] |
| **High Potential Individual (HPI)** | Recent graduates of listed top universities | "you must have been awarded a qualification by an eligible university in the last 5 years". The list is published each year (the 2026 list covers qualifications "awarded between 1 November 2026 and 31 October 2027"); search it for the exact university name. | £880 fee | [S9][S10] |
| **Youth Mobility Scheme** | Young people from listed countries, no job offer needed | "aged 18 to 35" from "Australia, Canada, New Zealand, South Korea"; "aged 18 to 30" from "Andorra, Iceland, Japan, Monaco, San Marino, Uruguay"; ballot first for "Hong Kong, if you have an SAR passport" and "Taiwan"; also British overseas citizens, British overseas territories citizens and British nationals (overseas). Stay "up to 24 months". | "The application fee is £340." | [S12], re-read 27 Nov 2026 |
| **Global Talent** | Leaders or potential leaders in a field | "you'll need to get an endorsement first to prove that you're a leader or potential leader in your field." | | [S13] |
| Scale-up | not checked (gap) | | | gap |

**Internships:** most UK internships are not sponsored. An intern who needs a visa has two doors:
Skilled Worker (graduate-level code, pay at least the new-entrant floor for that code, pro rata) or a
GAE certificate through an approved scheme. Ask the employer which one they use.

**Your own country's rules:** time abroad can affect a permit, enrolment, tax or social insurance at
home. That is the owner's to check with the home authority; note it in `02-authorisation.md`. The UK
rejoins Erasmus+ in 2027 [S22]: a student at a school in an Erasmus+ country can ask the school whether
a UK placement can run as an Erasmus+ traineeship.

---

## C. KILL VERSUS FLAG PHRASES

Ledge rule: work status is stated honestly, never hidden, and "no sponsorship" alone is a FLAG, not a
kill. A KILL is a phrase the owner cannot meet today.

**KILL (quote it, unless the owner meets it):** "must have the right to work in the UK" as an existing
status, "British citizen only", "must hold SC / DV clearance", "UK resident for the last 5 years",
"must hold a Graduate visa", a graduation date or start date the owner cannot meet, a language required
above the owner's level.

**FLAG (build, note the risk):** "we do not / are unable to offer visa sponsorship", "may need to be
eligible for UK Security Clearance (SC)", "UK Government" team titles, "eligible to work in the UK" with
no further detail, "sponsorship considered case by case", "[language] Speaker" roles, Data Analyst
titles (code 3544, see section B), any internship for an owner who needs a visa (ask whether they
sponsor interns or use a GAE scheme), posted pay below the owner's Skilled Worker floor.

---

## D. FORM ANSWERS (HANDS reads this)

`01_PROFILE/ANSWER BANK.md` and `work_authorisation[GB]` in `facts.json` win on any wording. Use the row
that matches the owner. Never select an option that says "I do not require sponsorship" unless that is
true for this country.

| Owner's status in the UK | "Are you legally authorised to work in the UK?" | "Will you now or in the future require sponsorship?" | Free-text sentence (EXAMPLE, edit to fit) |
|---|---|---|---|
| British or Irish citizen, settled or pre-settled status | Yes | No | "I am a British citizen." / "I have settled status." |
| Holds a permission that allows this job (Graduate, Youth Mobility, HPI, dependant) | Yes | Yes if it ends before or during the job, else No | "I hold a [visa] valid until [date], which allows me to work for any employer. I would need Skilled Worker sponsorship after that date." |
| Needs a visa, full time | No. Status dropdown: "I do not currently have the right to work in the UK" | Yes | "Yes. I will need Skilled Worker visa sponsorship to work in the UK. I can start on [date]." |
| Needs a visa, internship | No | Yes | "Yes. I will need a UK visa for this internship, either Skilled Worker sponsorship or a Government Authorised Exchange certificate through an approved intern scheme." |

Start date: owner's earliest start from `facts.json`, or the posting's own intake if later. Notice
period: from `facts.json`.

---

## E. WHERE TO LOOK (boards and ATS)

| Board | URL | Notes |
|---|---|---|
| Register of Licensed Sponsors | gov.uk, search "register of licensed sponsors workers" | The official CSV of every licensed sponsor. Check an employer is on it before counting on sponsorship |
| Hunt UK Visa Sponsors | huntukvisasponsors.com/jobs | Jobs at licensed sponsors, free |
| GradSponsor | gradsponsor.co.uk | Graduate roles at sponsors; part paywall |
| UKVisaJobs | ukvisajobs.com | Sponsor-only listings |
| Reed | reed.co.uk | Has a visa sponsorship URL filter (`?visaSponsorship=True`); results are thin |
| Bright Network | brightnetwork.co.uk | Graduate jobs and a scheme deadlines table |
| Prospects | prospects.ac.uk/graduate-jobs | Graduate schemes; search needs JavaScript |
| TARGETjobs, Milkround, Higherin, Gradcracker | targetjobs.co.uk, milkround.com, higherin.com, gradcracker.com | Graduate boards; Gradcracker is STEM-first |
| eFinancialCareers UK | efinancialcareers.co.uk | Finance |
| Consultancy.uk | consultancy.uk/jobs | Consulting, with graduate filters |
| CV-Library, Indeed UK, LinkedIn | cv-library.co.uk, uk.indeed.com, linkedin.com/jobs | Broad |
| Public ATS boards | see below | Account-free apply for many startups and scale-ups |

Public ATS APIs (no account): `https://boards-api.greenhouse.io/v1/boards/{slug}/jobs`,
`https://api.lever.co/v0/postings/{slug}?mode=json`,
`https://api.ashbyhq.com/posting-api/job-board/{slug}`. Some firms use the EU Greenhouse host. Filter on
location "London" or "United Kingdom". Slugs go in `06_RESEARCH/worldwide/ATS-SLUGS-WORLDWIDE.tsv`.

---

## F. SOURCES (read 25 Nov 2026 unless noted)

1. University of Kent, Writing a CV (read 17 Aug 2026): https://student.kent.ac.uk/careers/making-applications/cv
2. Prospects, How to write a CV (May 2025): https://www.prospects.ac.uk/careers-advice/cvs-and-cover-letters/how-to-write-a-cv
3. Prospects, Assessment centres (June 2025): https://www.prospects.ac.uk/careers-advice/interview-tips/assessment-centres
4. GOV.UK, Skilled Worker visa (all parts): https://www.gov.uk/skilled-worker-visa
5. GOV.UK, Immigration Rules Appendix Skilled Occupations (updated 11 Nov 2025): https://www.gov.uk/guidance/immigration-rules/immigration-rules-appendix-skilled-occupations
6. GOV.UK, UK visa sponsorship for employers: https://www.gov.uk/uk-visa-sponsorship-employers
7. GOV.UK, Temporary Work, Government Authorised Exchange visa: https://www.gov.uk/government-authorised-exchange
8. GOV.UK, Appendix Government Authorised Exchange schemes (updated 8 Oct 2026): https://www.gov.uk/guidance/immigration-rules/immigration-rules-appendix-government-authorised-exchange-schemes
9. GOV.UK, High Potential Individual visa: https://www.gov.uk/high-potential-individual-visa
10. GOV.UK, HPI global universities list 2026 (updated 4 Nov 2026): https://www.gov.uk/government/publications/high-potential-individual-visa-global-universities-list/high-potential-individual-visa-global-universities-list-2026
11. GOV.UK, Graduate visa: https://www.gov.uk/graduate-visa
12. GOV.UK, Youth Mobility Scheme visa (page updated 26 Nov 2026, re-read 27 Nov 2026): https://www.gov.uk/youth-mobility and https://www.gov.uk/youth-mobility/eligibility
13. GOV.UK, Global Talent visa: https://www.gov.uk/global-talent
14. Immigration Skills Charge start date (secondary, search snippets): https://www.nhsemployers.org/news/immigration-skills-charge-increase and https://www.morganlewis.com/pubs/2025/10/uk-announces-significant-increase-to-immigration-skills-charge-and-reforms-to-work-routes
15. ISE Student Recruitment Survey 2025 (search snippet): https://ise.org.uk/knowledge/insights/498/5_trends_you_need_to_know_from_ises_recruitment_survey_2025/
16. EY UK graduates (example of a rolling scheme): https://www.ey.com/en_uk/careers/students/graduates
17. KPMG UK careers (example of a rolling scheme): https://www.kpmgcareers.co.uk/
18. Bright Network deadlines (search snippet): https://www.brightnetwork.co.uk/graduate-career-advice/choosing-a-career/application-deadlines-graduate-schemes/
19. Sector windows (search snippets): https://www.careertestprep.com/knowledge/graduate-scheme-deadlines and https://www.intervyo.co.uk/tracker
22. GOV.UK news, UK and EU agreement on Erasmus+ in 2027 (search snippet): https://www.gov.uk/government/news/uk-and-eu-finalise-agreement-to-bring-uk-into-erasmus-in-2027
23. GOV.UK, Immigration Rules Appendix Skilled Worker (updated 8 Oct 2026): https://www.gov.uk/guidance/immigration-rules/immigration-rules-appendix-skilled-worker
