# NETHERLANDS (NL), country guide (ATLAS)

Public facts read 25 Nov 2026 unless a line says otherwise. Every line carries a source number from section F.
This guide is general: it fits an applicant of any nationality, field and level. Your own status lives in
`01_PROFILE/02-authorisation.md` and `01_PROFILE/facts.json` (`work_authorisation`, country `NL`). You own those facts yourself.

**Review by 2027-01-05.** The IND changes every salary floor and fee on 1 January each year: "The required amounts change
every year on January 1." [S1] Every amount below is the 2026 figure. ATLAS re-reads S1 and S10 in the first week of
January and updates this file and `02_ENGINE/country_norms/NL.json` together.

Known gaps (named first, never guessed): (1) No 2026 study on how Dutch ATS parse CVs was read; the format rule below is a
general Ledge rule. (2) No source on online tests or assessment centres was read. (3) The graduate salary band rests on two
Dutch blogs, low confidence. (4) The IND permit web pages hide detail behind a nationality form; the quotes come from the
IND brochures and the amounts and decision period pages instead [S1][S19][S20][S21][S22].

## A. CV AND APPLICATION NORMS

| Item | NL norm | Source |
|---|---|---|
| Name of the document | "CV" | [S5] |
| Length | Up to two A4 pages. One tight page suits an early career CV; two pages for a long career. | [S5] |
| Paper size | A4. | [S5] |
| Photo | Optional. Leiden: "adding a photo is becoming increasingly common. Choose a professional portrait with a neutral background." Ledge default: omit unless the posting asks. | [S6] |
| Date of birth | Not required: "geboortedatum op je cv is niet verplicht". Omit. | [S7] |
| Marital status, gender | Omit. | Ledge rule |
| Nationality and permit line | Not a Dutch custom. If you need a permit, one line in the header, taken from `work_authorisation[].cv_line` for NL. If you are an EU, EEA or Swiss citizen, the line may say so in a few words. | Ledge rule, [S5] |
| Address | City and country only. | Ledge rule |
| Section order | EURES: personal details, education (exact dates, degree status), work experience, hobbies. Education first for a recent graduate; experience first after a few years of work. | [S5] |
| Format and ATS | One text PDF, single column, no tables or text boxes. Many Dutch tech and finance employers use Greenhouse or Ashby (see C). | [S11]; format is a Ledge rule |
| Grades | Dutch scale 1 to 10, 10 best, 6 is a pass, 8 or more is strong. Never convert a grade. Always give the scale and its direction, EXAMPLE: "16.5/20 (French scale, 20 is best)". | [S5] |
| Cover letter | Expected, one A4 page. EURES calls motivation "one of the most important selection criteria". Write it in the language of the posting. | [S5] |
| Language | A posting in English gets an English CV and letter. A posting in Dutch gets Dutch, unless it says English is fine. | [S5] |
| References, certificates | Do not attach. EURES: "References and copies of certificates need not be attached." | [S5] |
| Salary line | Not on the CV. Use a form field only when it is required (see D). | Ledge rule |
| Follow up | EURES: "if after 14 days you have still heard nothing, you should not hesitate to contact the company by phone." | [S5] |

**Graduate calendar.** Large Dutch graduate and trainee schemes tend to open in late summer and close in autumn for a
spring or autumn start; some run a second round in spring. Watch each scheme's own page from August. Pages read for this
pattern: Heineken (applications opened 31 Aug 2026 for a March 2027 start, search snippet, lower confidence) [S14],
Rabobank traineeship (deadline 15 Nov 2026) [S15]. Experienced hires are recruited all year.

**Graduate pay (low confidence).** Dutch blogs give a university master's starting salary of about EUR 2,800 to 4,200
gross a month [S17]. Many trainee salaries sit BELOW the highly skilled migrant floor in section B. If you need that
permit, check the offer against the floor before you apply.

### FORGE checklist for NL
- [ ] Document named "CV". A4. One page, two at most.
- [ ] Text PDF, single column, no tables, no text boxes, no graphics.
- [ ] No photo unless the posting asks. No date of birth, marital status or gender.
- [ ] Header: name, city and country, email, phone, LinkedIn. Permit line only if `work_authorisation` for NL has a `cv_line`.
- [ ] Order fits the owner's stage: education first for a recent graduate, experience first otherwise.
- [ ] Every grade carries its scale and direction. No converted grades. No grade that is not in `facts.json`.
- [ ] Cover letter always, one A4 page, motivation led (why this company, why the Netherlands), in the posting's language.
- [ ] No references or certificates attached.
- [ ] Posting checked against section E before building. If a permit is needed, the pay is checked against section B.
- [ ] Follow up only after day 14.

## B. WORK PERMIT ROUTES (public rules, any nationality)

Plain summary: EU, EEA and Swiss citizens can work in the Netherlands without a work permit (EU free movement; check your
own case on ind.nl, this guide did not quote that page). Most other people need a residence permit that the employer
applies for. The main routes are below. Which one fits YOU is a fact for `01_PROFILE/02-authorisation.md`, sourced from
the IND, not from this guide.

All amounts are 2026 gross a month. "The required amounts change every year on January 1." [S1]

| Route | Who it fits | Key rule, quoted | Pay floor 2026 | Who applies | Decision time | Fee | Source |
|---|---|---|---|---|---|---|---|
| Highly skilled migrant (kennismigrant) | Most non-EU professionals | "Only an employer recognised by the IND can apply for your permit." Pay at market rate. | Under 30: EUR 4,357. 30 or older: EUR 5,942. Reduced criterion: EUR 3,122 (Dutch degree, or a degree from a top 200 school, applied for within 3 years of graduation [S1][S21]) | Employer, recognised sponsor only | "A legal decision period of 90 days applies to this application." For a recognised sponsor: "If the application is complete, the target decision period is 2 weeks." [S19] | EUR 423 per application | [S1][S8][S10][S19][S21] |
| EU Blue Card | Holders of a higher education degree of at least 3 years | "a diploma of a programme in higher education. This programme was at least 3 years." "Your employment contract is valid for at least 6 months." A foreign diploma needs a Nuffic evaluation sent with the application [S22]. | EUR 5,942. Reduced EUR 4,754 "within 3 years of graduation" | Any employer based in NL; recognised sponsor not needed: "For an application for a residence permit in relation to regular labour, a European blue card, intra corporate transfer, seasonal labour or work experience, this is not necessary." [S20] | "30 days" for recognised sponsors, "90 days" for all others | EUR 423 | [S4][S1][S10][S20][S22] |
| Intern single permit | Students enrolled outside NL, or recent graduates | "You are enrolled in a study programme at an educational institution outside the Netherlands", or "you obtained a higher vocational or university diploma no more than 2 years ago". Needs "an internship agreement with learning objectives". "The internship lasts up to 1 year." | EUR 1,168.50 (EUR 1,261.98 with holiday pay), valid 1 Jul 2026 to 31 Dec 2026 | Any employer based in NL: "A Single Permit for seasonal labour or work experience can be requested by any employer with a base in the Netherlands" [S20] | "A legal decision period of 60 days applies to this application." [S19]; about 7 weeks for a recognised sponsor [S20] | EUR 423 | [S3][S1][S19][S20] |
| Orientation year (zoekjaar) | Graduates of a Dutch school, or of a "designated foreign educational institution", within 3 years | Top 200 in "at least two of the available lists (general, faculty or subject field-specific) from separate publishers" (THE, QS, ShanghaiRanking) on the graduation date. Foreign diploma: "this must be evaluated by EP-Nuffic". "You may work freely in the Netherlands or do an internship." | none | You apply yourself: "you can do this yourself." [S22] | General 90 days; "the IND may extend the legal decision-making period by 30 days" on a first application [S19] | "The application costs EUR 254,00." 1 year, cannot be extended | [S2][S19][S22] |
| EU Blue Card long-term mobility | People who already hold a Blue Card in another EU country | Needs 12 months on a Blue Card in another EU country. | as Blue Card | Employer | 30 days | EUR 423 | [S4] |

**Recognised sponsor register.** The IND publishes the list of recognised sponsors [S11]. An employer not on it can still
hire through the EU Blue Card or the intern permit. For the highly skilled migrant permit it must be on the list.
If you already hold a permit in another EU country, what a Dutch permit does to it is a question for that country's
authority. Write the answer, with its source, into `02-authorisation.md`.

## C. BOARDS AND ATS HABITS

**Job boards** (from the Ledge board list, checked 17 Aug 2026; re-check a board before you rely on it):

| Board | URL | What it is good for |
|---|---|---|
| Magnet.me | https://magnet.me/en/graduate-schemes/netherlands | Student and graduate platform, graduate scheme section. |
| Nationale Vacaturebank | https://www.nationalevacaturebank.nl | Largest Dutch general board. |
| Indeed NL | https://nl.indeed.com | Broad. Filter on English if you do not work in Dutch. |
| IamExpat Jobs | https://www.iamexpat.nl/career/jobs-netherlands | Jobs aimed at internationals. |
| Together Abroad | https://www.togetherabroad.nl/jobs | English-language jobs for internationals. |
| Undutchables | https://undutchables.nl/jobs | Recruiter for English-speaking candidates. |
| Intermediair | https://www.intermediair.nl | Roles for higher-educated professionals. |
| LinkedIn | https://www.linkedin.com/jobs/ | Broad. Apply on the employer's ATS link, never Easy Apply text boxes alone. |
| University portals | your own school's career site | Dutch universities (UvA, Erasmus, TU Delft and others) run portals for their students. |

**ATS habits seen in NL** (hosts read 25 Nov 2026) [S11][S12][S13]:
- Greenhouse and Ashby are common at tech, trading and scale-up employers. Both take an application with no account.
- Lever and Recruitee appear at smaller firms; Recruitee is Dutch and usually needs no account.
- Large corporates run Workday, SAP SuccessFactors, iCIMS or a Phenom front end. These often need an account: HANDS parks
  them and the owner creates the account himself.
- `ATS-SLUGS-WORLDWIDE.tsv` lists the public boards found for NL (rows with `NL` in the cc column). SCOUT sweeps them.

## D. FORM ANSWERS (HANDS reads this)

HANDS takes every value from `01_PROFILE/facts.json`, never from this guide. This section says WHICH fact answers WHICH
question. `01_PROFILE/ANSWER BANK.md` wins on wording.

| Question on the form | Where the answer comes from |
|---|---|
| "Are you authorised to work in the Netherlands?" | `work_authorisation[country=NL].status`. Citizen, EU, EEA or Swiss, or a permit that allows the work: yes. Otherwise no. |
| "Will you now or in the future require sponsorship?" | `work_authorisation[country=NL].needs_sponsorship`. A permit that ends before the job would, or a route the employer must apply for, means yes. Never pick "I do not require sponsorship" when the fact says true. |
| Free text on the visa | `work_authorisation[country=NL].form_answer`, EXAMPLE: "I will need a Dutch residence permit, which the employer applies for with the IND: the highly skilled migrant permit or the EU Blue Card." |
| Start date | `availability` in `facts.json`, or the posting's own intake date if that is later. |
| Salary expectation | Only when the field is required: the posting's band if it has one, else `salary.per_market` for NL from the config. Never below the permit floor in B when a permit is needed. |
| Dutch level | The CEFR level in `facts.json` languages. Never round up. |

## E. POSTING PHRASES (SCOUT and FORGE check these)

**Kill (skip and log the quote), when they apply to the owner's facts:**
- "EU/EEA citizenship required", or "must already have the right to work in the Netherlands", when the owner has neither.
- An internship only for students "enrolled in a Dutch university" when the owner is not.
- A Dutch level above the track's `language_bars` limit in the config.
- A graduation date or degree the owner cannot meet.
- Security clearance the owner cannot get.
- Anything that hits a `kill_rules` line of the track.

**Flag (apply, note the risk):**
- "We do not / are unable to offer visa sponsorship" on its own. It kills only when joined to a citizenship, permanent
  residence, existing work right or clearance demand. The Blue Card and intern routes do not need a recognised sponsor.
- "Dutch is a strong plus."
- Employer not on the IND recognised sponsor register (Blue Card or intern permit only).
- Full-time pay below the floor of the route the owner needs.
- A training trip abroad that needs a further visa.

## F. SOURCES (read 25 Nov 2026 unless stated)
1. IND, required amounts: https://ind.nl/en/required-amounts-income-requirements
2. IND, orientation year: https://ind.nl/en/residence-permits/work/residence-permit-for-orientation-year
3. IND, intern or apprentice: https://ind.nl/en/residence-permits/work/intern-or-apprentice-in-the-netherlands
4. IND, EU Blue Card: https://ind.nl/en/residence-permits/work/european-blue-card-residence-permit
5. EURES, living and working in the Netherlands: https://eures.europa.eu/living-and-working/living-and-working-conditions-europe/living-and-working-conditions-netherlands_en (read 17 Aug 2026)
6. Leiden University Career Zone, parts of a CV: https://careerzone.universiteitleiden.nl/en/develop-your-skills/application-skills/cv/parts-cv (no page date)
7. CV.nl, geboortedatum: https://www.cv.nl/blog/geboortedatum-leeftijd-cv (read 17 Aug 2026)
8. IND, highly skilled migrant: https://ind.nl/en/residence-permits/work/highly-skilled-migrant
9. IND business newsletter 18 Dec 2025 (top 200 rule for the reduced criterion, search snippet): https://ind.nl/en/documents/01-2026/business-newsletter-18-december-2025.pdf
10. IND, fees: https://ind.nl/en/fees-costs-of-an-application ; AWVN on the yearly amounts: https://www.awvn.nl/internationale-arbeidsmobiliteit/nieuws/salariscriteria-kennismigranten-en-30-regeling-2026/
11. IND public register of recognised sponsors, work: https://ind.nl/en/public-register-recognised-sponsors/public-register-work ; ATS public APIs: https://boards-api.greenhouse.io/v1/boards/<slug>/jobs , https://api.ashbyhq.com/posting-api/job-board/<slug> , https://api.lever.co/v0/postings/<slug>
12. Employer career pages scanned for their ATS host, 25 Nov 2026.
13. SAP SuccessFactors hosted job pages (jobs.hr.cloud.sap), 25 Nov 2026.
14. Heineken Global Graduate Programme page (search result): https://theheinekencompany-rmk.jobs.hr.cloud.sap/TheNetherlands/go/Traineeships-The-Netherlands/9195101/
15. Rabobank Traineeship Global on Magnet.me: https://magnet.me/en/opportunity/1108499/rabobank-traineeship-global (search snippet)
17. Intropersoneel: https://www.intropersoneel.nl/blog/startsalaris-wo-master-2026-wat-kun-je-gemiddeld-verwachten/ ; Brys: https://www.brys.nl/blog/startsalaris-wo-master-wat-kan-jij-gaan-verdienen (search snippets, low confidence)
19. IND, decision periods (last update 1 Oct 2026): https://ind.nl/en/after-your-application/decision-periods
20. IND brochure "Enabling an employee to come to the Netherlands" (PDF dated 15 Jun 2026): https://ind.nl/en/forms/3089.pdf
21. IND brochure "Residence permit for work as a highly skilled migrant": https://ind.nl/en/forms/3072.pdf
22. IND brochure "Coming to work in the Netherlands" (PDF dated 29 Jun 2026): https://ind.nl/en/forms/3086.pdf
Board list: Ledge job board list, checked 17 Aug 2026.
