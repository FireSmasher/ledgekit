# Singapore (SG), country guide for ATLAS, FORGE, SCOUT and HANDS

General guide for an applicant of any nationality, field and seniority. It holds no facts about the
owner. The owner's own status lives in `01_PROFILE/02-authorisation.md` and `facts.json`
(`work_authorisation[]`), and those always win over anything here.

Sources were read on 25 Nov 2026 (EP eligibility re-read 27 Nov 2026). Numbers in [brackets] point to
section F. **Rules and pay floors change, and Singapore changes them every year. ATLAS re-reads the MOM
pages before any visa line or salary figure is used, and refreshes this file with
`02_ENGINE/country_norms/SG.json` on its weekly run.**

**Gaps first (not checked, so not cleared):** S Pass, TEP and Work Holiday processing times and fees;
ONE Pass and other top-talent passes (not read this run); the exact start date of the Workplace
Fairness Act (law firms say end of 2027 [S12, S13], no MOM date found); which large employers force an
account (inferred from the ATS vendor, not tested).

---

## A. CV AND APPLICATION NORMS 2026

- **Length:** 1 page for a fresh graduate, 2 at most for experienced hires.
- **Photo:** omit. TAFEP (the fair employment body) says a photo should be asked for only "at the point
  of job offer" [S6].
- **Date of birth, gender, race, religion, marital status, NRIC:** omit. TAFEP tells employers to
  "remove fields on age, gender, race, religion, marital status and family responsibilities, or
  disability" [S6]. Old "Personal Particulars" templates are out of date; do not follow them.
  Note: the Employment Pass floor rises with age [S1], so the employer learns the owner's age at the
  pass stage, not from the CV.
- **Work status line:** one line, because pass screening is central here. EXAMPLE: "Will need an
  Employment Pass (full time) or Training Employment Pass (internship)." Citizens and permanent
  residents write "Singapore Citizen" or "Singapore PR". Nationality only beside that line.
- **Address:** city only. Living abroad: "City, Country". No street.
- **Format and ATS:** single column, plain headings, text PDF. Workday, Phenom, Eightfold, Greenhouse,
  Ashby and Lever all parse. Some banks screen with an online "AI recruiter" assessment [S10].
- **Grades:** Singapore readers know honours classes (First, Second Upper) and GPA on 4.0 or 5.0. They do
  not reliably read other scales, so add the rank or class average if you have one (EXAMPLE: "15.8/20,
  ranked 3rd of 40"). Never invent a GPA conversion.
- **Cover letter:** optional; more common at banks, government and traditional firms. Ledge rule: build
  one only where the form has a field.
- **Salary field:** often mandatory, in SGD per month. For anyone who needs an Employment Pass, a figure
  below the EP floor for their age and sector [S1] makes the pass impossible. The owner sets the number
  (`config.salary`); never type one below the floor.
- **ATS seen locally:** Workday (local banks, consumer goods), Phenom and Eightfold (consulting, consumer
  goods), Feishu (some tech groups), own sites (large tech, regional platforms, Big 4). Startups and
  trading firms: Greenhouse, Lever, Ashby.
- **Graduate calendar:** bank management associate schemes open September to October for the next year,
  with tests in October, case days and panels by December, offers by January [S10]. Tech, AI and trading
  firms post summer interns and new-grad roles in autumn and roll. Watch fixed start dates: some schemes
  start in early July.
- **Assessment:** online test, then a case challenge with group exercises, then a panel [S10].
  Consulting uses case interviews. Every timed test is the owner's to do himself.
- **Local graduate pay:** 2025 Graduate Employment Survey, Business cluster median gross monthly $4,400
  (2024 $4,350, 2023 $4,000); all universities median $4,500 [S9, S9b]. Note this is below the EP floor:
  a normal local graduate salary does not get an Employment Pass.

### FORGE checklist for SG

- [ ] 1 page (2 at most for experienced hires). No photo, date of birth, gender, NRIC, race, religion or marital status.
- [ ] Contact line: name, email, phone, LinkedIn, city and country.
- [ ] Work status line from `work_authorisation[SG].cv_line`.
- [ ] Grades exactly as in `facts.json`, with scale and rank. No made-up GPA.
- [ ] Degree in progress ends "(expected Mon YYYY)"; check the posting's start date is after it.
- [ ] Cover letter only if the form has a field.
- [ ] Salary field from `config.salary`; never below the EP floor for the owner's age and sector if an EP is needed [S1].
- [ ] Leave optional diversity, race, religion and disability questions blank.
- [ ] Do not apply through MyCareersFuture if the owner needs a pass: it is the local advertising channel (section E). Read it for the market, apply on the employer's own site.
- [ ] Kill-scan the posting with section C before building.

---

## B. PUBLIC VISA ROUTES (any nationality)

Citizens and permanent residents need no pass. Holders of a dependant or other pass: check whether it
allows work (Letter of Consent) in `02-authorisation.md`. EP, S Pass and TEP are applied for by the
employer [S3, S4].

| Route | Who it fits | Pay floor | Quota or levy | Who applies | Time | Cost | Source |
|---|---|---|---|---|---|---|---|
| **Employment Pass (EP)** | Professionals, managers, executives | New applications from 1 Jan 2027: "$6,000 (increases progressively with age from age 23, up to $11,500 at age 45 and above)"; financial services "$6,600 ... up to $12,700 at age 45 and above". Plus 40 COMPASS points. | "No foreign worker levy or quota required" | Employer | Online "within 10 business days"; overseas firm "within 6 weeks for most cases" | $105 application, $225 per pass | S1 (updated 3 Nov 2026, re-read 27 Nov 2026), S2, S3 |
| **S Pass** | Mid-skilled staff, pay under the EP floor | From 1 Jan 2027: $3,600 (non-finance) or $4,000 (finance) at 23 or below, rising with age | Services firms: capped at "10% of the company's total workforce"; levy "$650 across all sectors and levy tiers" a month | "An employer or appointed employment agent must apply on behalf of the applicant." | not fetched | not fetched | S7, S17, S18 |
| **Training Employment Pass (TEP)** | Internship or practical training | The attachment "must be part of their course of study", AND the school is on MOM's acceptable list OR fixed pay is $3,000+ a month | "No foreign worker levy or quota required"; firms with many TEPs "may be rejected" | "An employer needs to apply for the pass." | not fetched | not fetched | S4, S19 |
| **Work Holiday Pass (WHP)** | Students and recent graduates aged 18 to 25 from ten named countries | none stated | "capacity of 2,000 pass holders at any one time"; levy "No." | "Candidate can apply for the pass." | not fetched | not fetched | S5, S20 |

Key verbatim lines:
- EP: "Candidates who do not meet stage 1 will not be eligible for an EP, regardless of the points they would have scored under COMPASS." [S1]
- EP: "Employers must continue to meet the Fair Consideration Framework (FCF) job advertising requirement before submitting new EP applications." [S1]
- COMPASS C2 (qualifications): 20 points for "Top 100 universities based on QS World University Rankings, and other highly-reputed universities in Asia"; 10 points for "Foreign qualifications that are assessed to be comparable to a bachelor's degree in the UK system." [S1] MOM publishes the 20-point list as a PDF each November for the next year [S21]: search it for the exact university name.
- COMPASS C3 (firm diversity): firms with "Fewer than 25 PMETs" score 10 points by default; larger firms score by the share of the candidate's nationality among their staff. [S1]
- FCF: employers "must first advertise on MyCareersFuture" and "should not make a job offer to a candidate during the mandatory FCF job advertising duration of at least 14 consecutive days." Exemptions include "Your company has fewer than 10 employees." and "The fixed monthly salary for the vacancy is $22,500 and above." [S8, S22] This is why a Singapore process can go quiet for weeks without being a rejection.
- TEP: "The Training Employment Pass is valid for up to 3 months and is not renewable." [S4]
- WHP: "You are aged 18 to 25 at the time of application." "You are an undergraduate or graduate of a university in Australia, France, Germany, Hong Kong, Japan, Netherlands, New Zealand, Switzerland, United Kingdom or United States." "Your university is recognised by the government of the respective ten countries or regions." Up to 6 months; "Is it renewable: No." [S5, S20]

**Your own country's rules:** time abroad can affect a permit, enrolment, tax or social insurance at
home. That is the owner's to check with the home authority; note it in `02-authorisation.md`.

---

## C. KILL VERSUS FLAG PHRASES

Ledge rule: work status is stated honestly, never hidden, and "no sponsorship" alone is a FLAG, not a
kill. A KILL is a phrase the owner cannot meet today.

**KILL (quote it, unless the owner meets it):** "Singapore Citizens only", "Singaporeans only",
"Singapore Citizens and PRs only", "must be a Singapore Citizen or Permanent Resident", "must have the
right to work in Singapore without sponsorship", "security clearance", a graduation date or fixed start
date the owner cannot meet, a language required above the owner's level.

**FLAG (build, note the risk):** "no work pass sponsorship", "Singaporeans and PRs preferred", "SC/PR
preferred", "local candidates preferred", "Mandarin-speaking" or "Bahasa-speaking", "12 months contract"
(a pass is still needed), "Work Holiday Pass holders welcome", "current students only" for internships,
any posted pay below the EP floor for an owner who needs an EP.

---

## D. FORM ANSWERS (HANDS reads this)

`01_PROFILE/ANSWER BANK.md` and `work_authorisation[SG]` in `facts.json` win on any wording. Use the row
that matches the owner. Never select an option that says "I do not require sponsorship" unless that is
true for this country.

| Owner's status in Singapore | "Are you legally authorised to work in Singapore?" | "Will you now or in the future require sponsorship?" | Free-text sentence (EXAMPLE, edit to fit) |
|---|---|---|---|
| Citizen or PR | Yes | No | "I am a Singapore Citizen." / "I am a Singapore Permanent Resident." |
| Holds a pass that allows this job | Yes | Only if it ends before or during the job | "I hold a [pass] valid until [date]." |
| Needs a pass, full time | No | Yes | "Yes. For a full-time role my employer would need to apply for an Employment Pass for me." |
| Needs a pass, internship | No | Yes | "Yes. For this internship my employer would need to apply for a Training Employment Pass for me." |
| Eligible for and holding a WHP | Yes, for up to 6 months | No for the WHP period | "I hold a Work Holiday Pass valid until [date]." |

Start date: owner's earliest start from `facts.json`, or the posting's own intake if later. Notice
period: from `facts.json`. Expected salary: from `config.salary`, in SGD per month.

---

## E. WHERE TO LOOK (boards and ATS)

| Board | URL | Notes |
|---|---|---|
| Company careers pages | each firm's site | The main route here, for banks, platforms and large corporates |
| LinkedIn | linkedin.com/jobs | Filter Location = Singapore |
| Indeed SG | sg.indeed.com | Broad, includes graduate programmes |
| gradsingapore / Prosple SG | gradsingapore.com | Graduate schemes; many state citizen or PR preference |
| Glints, NodeFlair | glints.com, nodeflair.com | Startups; NodeFlair is tech |
| eFinancialCareers SG | efinancialcareers.sg | Finance |
| MyCareersFuture | mycareersfuture.gov.sg | The FCF local advertising channel. Read it for the market. If the owner needs a pass, apply on the employer's own site instead |
| Public ATS boards | see below | Account-free apply for many startups, AI and trading firms |

Public ATS APIs (no account): `https://boards-api.greenhouse.io/v1/boards/{slug}/jobs`,
`https://api.lever.co/v0/postings/{slug}?mode=json`,
`https://api.ashbyhq.com/posting-api/job-board/{slug}`. Some firms use the EU Greenhouse host. Filter
on location "Singapore". Slugs go in `06_RESEARCH/worldwide/ATS-SLUGS-WORLDWIDE.tsv`.

---

## F. SOURCES (read 25 Nov 2026 unless noted)

- S1. MOM, Eligibility for Employment Pass (last updated 3 Nov 2026, re-read 27 Nov 2026): https://www.mom.gov.sg/passes-and-permits/employment-pass/eligibility
- S2. MOM, Key facts on Employment Pass: https://www.mom.gov.sg/passes-and-permits/employment-pass/key-facts
- S3. MOM, Apply for an Employment Pass: https://www.mom.gov.sg/passes-and-permits/employment-pass/apply-for-a-pass
- S4. MOM, Training Employment Pass eligibility (30 Mar 2026): https://www.mom.gov.sg/passes-and-permits/training-employment-pass/eligibility ; acceptable institutions (8 May 2025): https://www.mom.gov.sg/passes-and-permits/training-employment-pass/list-of-acceptable-institutions
- S5. MOM, Eligibility for Work Holiday Programme (5 Aug 2024): https://www.mom.gov.sg/passes-and-permits/work-holiday-programme/eligibility
- S6. TAFEP, preparing job application forms (read 17 Aug 2026): https://www.tal.sg/tafep/employment-practices/recruitment/preparing-job-application-forms
- S7. MOM, S Pass eligibility (1 Sep 2026): https://www.mom.gov.sg/passes-and-permits/s-pass/eligibility
- S8. MOM, Fair Consideration Framework (8 Aug 2025): https://www.mom.gov.sg/employment-practices/fair-consideration-framework
- S9. MOE, Joint GES 2025 publication: https://www.moe.gov.sg/api/media/b26f8eed-8a89-47e3-b82f-c2c239786342/Joint-Web-Publication-GES-2025.pdf
- S9b. NTU news, 5 Mar 2026 (search snippet): https://www.ntu.edu.sg/news/detail/steady-employment-outcomes-for-ntu-class-of-2025
- S10. DBS, Management Associate Programme Singapore (example of a bank scheme calendar): https://www.dbs.com/careers/management-associate-programme/singapore
- S12. Singapore Law Watch (search snippet): https://www.singaporelawwatch.sg/Headlines/parliament-passes-second-workplace-fairness-bill-paving-way-for-roll-out-in-end-2027
- S13. Herbert Smith Freehills Kramer note (search snippet): https://www.hsfkramer.com/fr/notes/employment/2025-posts/singapore-workplace-fairness-act-to-take-effect-end-of-2027
- S17. MOM, S Pass key facts (4 Mar 2026): https://www.mom.gov.sg/passes-and-permits/s-pass/key-facts
- S18. MOM, S Pass levy and quota (19 Feb 2026): https://www.mom.gov.sg/passes-and-permits/s-pass/quota-and-levy/levy-and-quota-requirements
- S19. MOM, TEP key facts (14 Mar 2024): https://www.mom.gov.sg/passes-and-permits/training-employment-pass/key-facts
- S20. MOM, Work Holiday Programme key facts (14 Mar 2024): https://www.mom.gov.sg/passes-and-permits/work-holiday-programme/key-facts
- S21. MOM, COMPASS C2 top-tier institutions lists: https://www.mom.gov.sg/-/media/mom/documents/work-passes-and-permits/compass/compass-c2-list-of-top-tier-institutions-upcoming.pdf and https://www.mom.gov.sg/-/media/mom/documents/work-passes-and-permits/compass/compass-c2-list-of-top-tier-institutions.pdf
- S22. MOM, Consider all candidates fairly (5 Jan 2026): https://www.mom.gov.sg/passes-and-permits/employment-pass/consider-all-candidates-fairly
