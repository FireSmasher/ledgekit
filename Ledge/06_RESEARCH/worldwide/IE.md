# IRELAND (IE). Country guide for ATLAS, FORGE, SCOUT and HANDS

General guide for an applicant of any nationality, field or seniority. It holds the public rules
only. Your own status lives in `01_PROFILE/02-authorisation.md` and `facts.json`
(`work_authorisation[]`); this file never decides it for you. The machine rules FORGE and cv_gate
apply are in `02_ENGINE/country_norms/IE.json`; where this guide and that file differ, the JSON wins
and ATLAS fixes the gap on its weekly refresh.

**Read dates.** Sources in section D were read on 25 Nov 2026 by the original ATLAS run. Permit
salary floors and fees change: ATLAS re-reads the DETE pages each January.

**Not checked (gaps, on purpose first).** irishimmigration.ie (Stamp 1G, Stamp 4, Atypical Working
Scheme, visa-required countries) returned a Cloudflare block; the Stamp 1G rule below comes from the
same site's PDF, which did download. citizensinformation.ie returned 403. No 2026 graduate salary
survey was found. The rule that EU, EEA, Swiss and UK citizens need no permit is general knowledge and
was not re-read for this guide.

---

## A. CV AND APPLICATION NORMS

| Item | Norm | Source |
|---|---|---|
| Length | "A graduate CV should be fairly short. Try to keep it to one page of A4, two as an absolute maximum." Experienced people: two pages. | S1 |
| Format | Same as the UK: "CVs in the UK follow the same format as those you send to I[rish employers]" (line cut on the page). Call it a CV, not a resume. | S1 |
| Personal details | "Keep them brief and make sure they don't take up too much space." | S1 |
| Photo, date of birth, marital status | Leave out. The gradireland CV guide lists none of them. Irish law bans hiring discrimination on nine grounds: "you feel you are discriminated against unlawfully, on any of the nine prohibited grounds, you can make a claim under these Acts. The legislation covers all aspects of work including recruitment". | S1, S2 |
| Grades | "Provide grades (or expected grades) and dates." "Give the full title of your degree". Write the real grade with its scale; never invent an Irish class (no "2:1" unless that is your real grade). | S1, standing rule 5 |
| Referees | gradireland still lists a "Referees" section. Default: leave it off to save space; add "References available on request" only if the owner wants. | S1 |
| Cover letter | "A CV cover letter should be no more than one page long, around four or five brief paragraphs. Always include the name of the person, not 'Dear Sir/Madam'." With an application form: "this is not always necessary as you will have used the form to make these points." | S3 |
| Nationality | No Irish source found on the CV; forms ask it directly. Only beside a permit fact (standing rule 3). | gap |
| ATS | Big employers often run Workday, Avature, SuccessFactors, Phenom or Yello (often need an account: PARK, never create one). Tech hubs and scale-ups mostly run Greenhouse, Ashby or Workable. | S10 |
| Graduate schemes | Big schemes open in September and October for the next autumn and many close by late October. Rolling tech new-grad roles and summer internships post later. | S4, S5 |
| Assessment | Standard steps: "aptitude and psychometric tests", "video interviews" and assessment centres. Every timed test, game test or video interview goes to the owner with its deadline, never done by the agent. | S6 |
| Salary band | No 2026 survey found. Old benchmark (2019): "A significant amount of salaries are now through the €30,000 barrier as a starting salary". Placements 2025/26 average about 27,971 EUR (search snippet, low confidence). Working band for early-career business roles about 30,000 to 40,000 EUR, LOW confidence. For non-EEA applicants the permit floors in B are the number that matters. | S7, S16 |

**FORGE checklist for IE**
- [ ] File name and heading say "CV". One A4 page early career, two at most.
- [ ] No photo, no date of birth, no age, no marital status, no signature.
- [ ] Header: name (biggest), city and country, phone, email, LinkedIn.
- [ ] One column, standard section names, PDF unless the form asks for Word.
- [ ] Education with full degree title, grade with its own scale, and dates.
- [ ] Permit line only if `work_authorisation[]` holds an Ireland entry with a `cv_line`.
- [ ] Cover letter: one page, four or five short paragraphs, to a named person where one can be found. Skip it when the form asks its own questions.
- [ ] Use the posting's exact keywords.
- [ ] If you need a permit: a full-time role clearly paid under the floor in B goes to HOLD and the owner is told.
- [ ] Language bars from `tracks[].language_bars` checked against the posting.
- [ ] No long dashes.

---

## B. WORK AND VISA ROUTES (public rules only)

**Who needs nothing.** EU, EEA and Swiss citizens can work in Ireland without a permit; so can UK
citizens under the Common Travel Area (general knowledge, not re-read). Everyone else needs an
employment permit or an immigration stamp that allows work. Permits are issued by the Department of
Enterprise (DETE). No quota or lottery is mentioned on the DETE pages read (S8, S9).

| Route | Who it fits | Key rule, verbatim | Salary floor | Cost | Source |
|---|---|---|---|---|---|
| Internship Employment Permit | Students enrolled at a university outside Ireland | "full-time students, including post-graduate students, enrolled in a third-level institution outside the State, Are pursuing a Degree course or higher, and Have an offer of an internship with an employer in the State." Max "12 months and are non-renewable". The role must be on the Critical Skills Occupations List and "The course of study must be wholly or substantially concerned with the skills shortage". Also: "It must be a requirement for the completion of that course of study, to obtain experience in the practice of those skills or qualifications, in an employment that requires the practice of those skills or qualifications." and "At the end of the internship the employee must leave the State and it is expected that they will return to the third level institution to complete the course of study." | "Remuneration must be National Minimum Wage or higher." | "€500 for an Employment Permit of 6 months or less duration or €1,000 for an Employment Permit from 6 months up to 12 months duration." Apply early: "must be received at least 12 weeks before the proposed employment start date." | S11, S12 |
| Critical Skills Employment Permit (CSEP) | Full time, roles on the Critical Skills Occupations List, or any eligible role at a high salary | "Occupations with a minimum annual remuneration of €40,904 for a restricted number of strategically important occupations contained in the Critical Skills Occupations List a relevant degree qualification or higher is required. Where the applicant has received their qualification within the 12 month period prior to the date of application for the employment permit, the minimum annual remuneration will be €36,848." Offer of "a minimum of 2 years' duration". "a Labour Market Needs Test is not required." Also "the foreign national is expected to stay with the initial employer for a minimum period of 9 months." | 36,848 EUR (degree in the last 12 months), 40,904 EUR, or "over €68,911" for all occupations not on the Ineligible List | "The processing fee for a Critical Skills Employment Permit is €1,000." | S8 |
| General Employment Permit (GEP) | Full time, roles not on the critical list | Minimum generally 36,605 EUR; the lower 34,009 EUR needs a relevant Irish degree from the last 12 months. Labour Market Needs Test "required in most cases". | 36,605 EUR | "€500 for an employment permit of 6 months or less duration or €1,000 for an employment permit from 6 months up to 24 months duration." | S9 |
| 50:50 rule (all three permits) | The employer | "An employment permit will not be granted to companies unless 50% or more of the employees in the firm are EEA nationals at the time of application." | | | S8, S9, S11 |
| Stamp 1G (Third Level Graduate Programme) | Graduates of an Irish university | "open to any non-EEA national graduate who has completed their studies in Ireland and has been awarded a qualification at Level 8 or above on the National Framework of Qualifications by a recognised Irish awarding body" | | | S13 |
| After a CSEP | Long term | "Permit holders may apply to the Irish Naturalisation and Immigration Service for permission to reside and work without the requirement for an employment permit upon completion of the Critical Skills Employment Permit's duration." Spouse: "eligible to seek any employment". | | | S8 |

**Critical Skills Occupations List.** Read the official list (S12) for your field before you aim at a
CSEP or an internship permit. It covers many IT, engineering, data, finance analytics and health
roles; general strategy or sales roles fit only where a line names them.

**Processing time (S15).** "As of 25 November 2026, we are processing applications received on the
following dates ... Critical Skills Employment Permit Applications 23 October 2026 New General
Employment Permit Applications 25 October 2026". About 5 weeks behind on that date; ATLAS re-reads it
before any start date promise.

**Entry visa (S9).** "Following a successful application for an employment permit, and if visa
required, an applicant should apply to his/her local Irish Embassy/Consulate for an entry visa."
Whether your passport needs an entry visa: check the official visa-required list yourself (it was
blocked on the read date).

**Which route, in plain words**
- EU, EEA, Swiss or UK citizen: no permit.
- Irish graduate: Stamp 1G.
- Student abroad, internship in a critical-list field that your course requires: Internship Employment Permit, filed 12 weeks before the start.
- Full time on the critical list: CSEP (2 year offer, floor above). Otherwise GEP (labour market test, harder for employers).
- Not sure: you own this yourself. Ask DETE or a lawyer and save the answer in `03_SOURCES/`.

**Phrases seen in live postings (Nov 2026)**

KILL when your facts do not meet them (quote the phrase in the log): "Irish or EU/EEA citizens only";
"must hold Stamp 4" or "Stamp 4 required"; "must hold Stamp 1G"; "must already have the right to work
in Ireland" together with "no sponsorship"; any security clearance demand you cannot meet.

FLAG (visa is stated, never a filter): "we do not sponsor employment permits"; "Stamp 1G holders
welcome" (ask about permits if you hold no 1G); "eligible to work in Ireland" with no sponsorship
line; a full-time role clearly paid under the permit floor you need; 6 or 11 month fixed-term
contracts (CSEP needs 2 years; GEP may still work); roles needing another language (check the level).

---

## C. FORM ANSWERS (HANDS reads this)

HANDS takes every answer from `facts.json` (`work_authorisation[]` for Ireland, `availability`) and
`01_PROFILE/ANSWER BANK.md`. This file only gives the shape. If the Ireland entry is missing, PARK
the application and ask the owner; never guess a status.

- "Are you legally authorised to work in Ireland?": `work_authorisation[IE].form_answer`.
- "Will you now or in the future require sponsorship?": `needs_sponsorship`. Never tick an option
  containing "I do not require sponsorship" when the facts say you need one.
- Start date and notice period: `availability`, or the posting's own intake if that is later. If a
  permit is needed, leave room for the processing time above.

EXAMPLE answers (invented person, Jane Doe; replace with your own facts):
- EU citizen: "Yes. I am an EU citizen and can work in Ireland without a permit."
- Non-EEA, full time: "Not yet. I will need an Irish employment permit, a Critical Skills Employment Permit or a General Employment Permit, which can be applied for with the offer."
- Non-EEA student abroad, internship: "Yes. I will need an Internship Employment Permit for this internship."

---

## D. SOURCES (read 25 Nov 2026)

1. gradireland, Graduate's guide to CVs: https://gradireland.com/careers-advice/cvs-applications-and-tests/graduates-guide-cvs-what-your-cv-should-include
2. Workplace Relations Commission, Equal status and employment equality: https://www.workplacerelations.ie/en/what_you_should_know/equal-status-and-employment-equality/
3. gradireland, How to write a cover letter: https://gradireland.com/careers-advice/cvs-applications-and-tests/how-write-cover-letter-graduate-job
4. gradireland graduate job listings (scheme start dates): https://gradireland.com/jobs
5. Employer graduate pages (scheme windows; not listed in the kit).
6. gradireland, Interviews and assessment centres: https://gradireland.com/careers-advice/interviews-and-assessment-centres
7. gradireland, Salaries and benefits for new graduates (2019 data): https://gradireland.com/careers-advice/job-offers-and-working-life/salaries-and-benefits-new-graduates
8. DETE, Critical Skills Employment Permit: https://enterprise.gov.ie/en/what-we-do/workplace-and-skills/employment-permits/permit-types/critical-skills-employment-permit/
9. DETE, General Employment Permit: https://enterprise.gov.ie/en/what-we-do/workplace-and-skills/employment-permits/permit-types/general-employment-permit/
10. Public ATS APIs: https://boards-api.greenhouse.io/v1/boards/<slug>/jobs, https://api.ashbyhq.com/posting-api/job-board/<slug>, https://apply.workable.com/api/v1/widget/accounts/<slug> (slugs in `ATS-SLUGS-WORLDWIDE.tsv`)
11. DETE, Internship Employment Permit: https://enterprise.gov.ie/en/what-we-do/workplace-and-skills/employment-permits/permit-types/internship-employment-permit/
12. DETE, Critical Skills Occupations List (docx): https://enterprise.gov.ie/en/publications/publication-files/critical-skills-occupations-list.docx
13. Irish Immigration Service, Third Level Graduate Programme PDF: https://www.irishimmigration.ie/wp-content/uploads/2024/03/third-level-graduate-programme.pdf
15. DETE, Current application processing dates: https://enterprise.gov.ie/en/what-we-do/workplace-and-skills/employment-permits/current-application-processing-dates/
16. Search snippet only, low confidence: University of Limerick Early Careers Employer Survey 2026: https://www.ul.ie/media/54457/download?inline
