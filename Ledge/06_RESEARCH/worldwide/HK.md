# Hong Kong (HK), country guide for ATLAS, FORGE, SCOUT and HANDS

General guide for an applicant of any nationality, field and seniority. It holds no facts about the
owner. The owner's own status lives in `01_PROFILE/02-authorisation.md` and `facts.json`
(`work_authorisation[]`), and those always win over anything here.

Sources were read on 25 Nov 2026 (TTPS page re-read 27 Nov 2026). Numbers in [brackets] point to
section F. **Rules and fees change. ATLAS re-reads the official pages before any visa line is used in a
form, and refreshes this file with `02_ENGINE/country_norms/HK.json` on its weekly run.**

**Gaps first (not checked, so not cleared):** no official Hong Kong source on CV photo or grade format
(the CV rows rest on one recruiter guide [10] and the privacy code [9]); QMAS passing mark and yearly
quota; which ATS each large employer uses changes often, so read the apply page each time.

---

## A. CV AND APPLICATION NORMS 2026

| Item | Norm | Source |
|---|---|---|
| Length | Two pages for experienced hires: "Two pages. Not one (insufficient context), not three (too long for the time recruiters actually spend reviewing)." For a graduate scheme, one tight page to two. | [10], 26 May 2026 |
| Photo | Expected at many local firms: "Hong Kong remains one of the markets where a professional photo is expected on a CV." Strongest in finance, legal, hospitality, sales and local companies. Multinationals with online forms do not ask for one. | [10] |
| Date of birth, marital status, HKID | Leave out. The guide says HKID, date of birth and marital status do not belong on a 2026 Hong Kong CV. The privacy regulator says an employer "should not collect a copy of the identity card of a job applicant during the recruitment process unless and until the individual has accepted an offer". | [10], [9] |
| Work status line | State it if you are not a permanent resident. The guide: the CV "Declares right-to-work status upfront, especially for non-permanent residents." | [10] |
| Address | City only. "Location: Hong Kong, or the district if relevant to the role." Living abroad: "City, Country. Open to relocate to Hong Kong." | [10] |
| Format and ATS | "In 2026, your Hong Kong CV is read by a machine before a human." Single column, text PDF, standard headings. | [10] |
| Languages | "Language proficiency is one of the most-screened sections on a Hong Kong CV." List every language with a level. Cantonese and Mandarin are often the real screen: never claim a level you cannot prove in an interview. | [10] |
| Salary | Handled in the form or at offer stage, not on the CV. | [10] |
| Grades | No official source. Hong Kong readers know GPA out of 4.3 and UK-style honours classes. Write the real grade with its scale (EXAMPLE: "15.8/20 (French scale)" or "1.7 (German scale, 1.0 is best)") and a rank if you have one. Never convert. | gap |
| Cover letter | Silent in the guide. Big online forms rarely ask; startups on Lever, Greenhouse and Ashby often have an optional field. Write one when there is a field. | gap |
| ATS seen locally | Large banks and insurers: SAP SuccessFactors, Workday, Oracle HCM, Eightfold, Oleeo (tal.net), own sites. Startups and trading firms: Greenhouse, Lever, Ashby (public boards, usually no account). | 25 Nov 2026 probes |
| Graduate calendar | Bank and corporate graduate schemes open August to September and close around late October for the next year's intake. Startups and trading firms post later and roll. Off-cycle roles appear all year. | 2026 cycle |
| Assessment | Typical chain: online form, online test, video or first interview, assessment centre, final round. Some technical schemes add a short coding test. Every timed test or video step is the owner's to do himself. | 2026 cycle |
| Graduate pay (local) | "the median monthly salary for graduate roles has nudged up by over 2 percent to HK$20,000, with the average salary sitting slightly higher at HK$21,000" (Q1 2026, published 7 May 2026). Local bachelor graduates; banks, trading firms and multinationals pay well above. | [15] |

### FORGE checklist for HK

1. Two pages at most; one page is fine for a graduate scheme.
2. Photo only for local firms that take a CV by email or their own form, and only if the owner has a
   professional one; never on Greenhouse, Lever, Ashby or multinational ATS uploads.
3. No date of birth, no marital status, no HKID, ID or passport number.
4. Work status line from `work_authorisation[HK].cv_line` (EXAMPLE: "Will need a Hong Kong employment
   visa (General Employment Policy), applied for by the employer."). Nationality only beside that line.
5. Location: owner's city and country, plus "Open to relocate to Hong Kong" if living abroad.
6. Grades exactly as in `facts.json`, with their scale. Never converted.
7. Languages with levels; no Cantonese or Mandarin unless it is in `facts.json` with a level.
8. Text PDF, single column, standard headings, no tables or text boxes.
9. No salary on the CV.
10. Cover letter only where a field exists.
11. Kill-scan the posting with section C before building.

---

## B. PUBLIC VISA ROUTES (any nationality)

Pick the row that matches the owner's facts. If the owner is a Hong Kong permanent resident or already
holds a permission to work here, no route is needed: answer from `02-authorisation.md`.

| Route | Who it fits | Key rule (verbatim where quoted) | Pay floor | Quota | Who applies | Time | Source |
|---|---|---|---|---|---|---|---|
| **General Employment Policy (GEP)** | Most professionals with a job offer | "the applicant has a good education background, normally a first degree in the relevant field"; "there is a genuine job vacancy; the applicant has a confirmed offer of employment and is employed in a job relevant to his academic qualifications or work experience that cannot be readily taken up by the local work force; and the remuneration package ... is broadly commensurate with the prevailing market level for professionals in the HKSAR." Excluded: "Chinese residents of the Mainland ... and nationals of Afghanistan, Cuba and Korea (Democratic People's Republic of)." | None in figures; "prevailing market level" | "The GEP is quota-free and non-sector specific." | Employer and applicant together, online | "it normally takes four weeks upon receipt of all the required documents and the relevant application fee." | [1], page dated 16-04-2026 |
| **Training visa** | Short training or internship with a well-established firm | "a limited period (not more than 12 months) of training to acquire special skills and knowledge not available in the applicant's country/territory of domicile"; "the sponsoring company is a well-established company"; it "guarantees in writing the maintenance and repatriation of the applicant". The applicant "will return to his/her place of residence" at the end, and "there is a contract signed between the sponsoring company and the applicant". | None stated | None stated | Employer | "It will take four weeks" | [3], 27-11-2025 |
| **Top Talent Pass Scheme (TTPS)** | No job offer needed. A: high earners. B: degree from a listed university plus 3+ years' work. C: recent graduate of a listed university | Category A: annual income "reaching HK$2.5 million or above, or its equivalent in foreign currency, in the year immediately preceding the date of application". Category B: graduates of the eligible universities "with at least three years of work experience over the past five years". Category C: graduates of the eligible universities "in the past five years ... with less than three years of work experience, subject to an annual quota which is to be allotted on a first-come, first-served basis". Stay: "36 months (Category A) / 24 months (Categories B and C)". | Category A income line only | C has an annual quota | Applicant | four weeks | [2], 10-07-2026, re-read 27 Nov 2026; list [4] |
| **IANG** | Graduates of a full-time locally accredited Hong Kong programme | For non-local students who "have obtained an undergraduate or higher qualification in a full-time and locally-accredited programme in the HKSAR" (or listed Greater Bay Area campuses). | n/a | n/a | Applicant | not checked | [5], 29-04-2026 |
| **QMAS** | Highly skilled or talented people, points test | "A passing threshold is set"; "Applicants are not required to have secured an offer of local employment". | n/a | Selection exercises | Applicant | not checked | [6], 16-04-2026 |
| ASMTP | Mainland Chinese residents (they are excluded from GEP and use this) | | | | | | [1] |

**Check for TTPS B and C:** the degree must be from a university on the aggregate list [4], and for C the
degree must already be awarded. Search the PDF for the exact university name; never assume a school is
on it.

**Fees (HK$, per applicant), GEP and other specified schemes:** "Application fee 600", visa issuance
fee "1,300" for a stay of more than 180 days or "600" for not more than 180 days
(https://www.immd.gov.hk/eng/specifiedschemes.html, page dated 20-10-2025). Training visa: the general
fee table (https://www.immd.gov.hk/eng/services/fee-tables/index.html, 08-04-2026) lists "others
$ 330"; that Training falls under "others" is a reading, not stated on the Training page.

**Employer cost:** no levy on the GEP page. No separate labour market test procedure, but the employer
must be able to show the job "cannot be readily taken up by the local work force" [1].

**Students enrolled outside Hong Kong:** the student internship permission covers "non-local students
(excluding exchange students) of full-time locally-accredited local programmes at undergraduate level or
above", and "The internships must be study/curriculum-related and be arranged or endorsed by the
institutions they are studying in" [7]. A student at a school abroad needs the employer to file GEP or
the Training visa instead.

**Your own country's rules:** a stay abroad can affect a permit, enrolment, tax or social insurance at
home. That is the owner's to check with the home authority; note it in `02-authorisation.md`.

---

## C. KILL VERSUS FLAG PHRASES

Ledge rule: work status is stated honestly, never hidden, and "no sponsorship" alone is a FLAG, not a
kill. A KILL is a phrase the owner cannot meet today.

| KILL (quote it in the record) | FLAG (apply, note the risk) |
|---|---|
| "Hong Kong permanent resident" / "HKPR only" (unless the owner is one) | "no visa sponsorship" |
| "must have the right to work in Hong Kong" as an existing status (unless the owner has it) | "IANG holders welcome" (others may still apply) |
| A language "required" at a level the owner does not have (for example Cantonese or Mandarin) | "Cantonese preferred" / "Mandarin a plus" |
| A graduation date or degree type the owner does not meet (EXAMPLE: "currently pursuing a bachelor's degree" for a master's student) | "local candidates preferred" |
| A fixed start date the owner cannot make | "fresh graduates from anywhere" (a green flag) |

---

## D. FORM ANSWERS (HANDS reads this)

`01_PROFILE/ANSWER BANK.md` and `work_authorisation[HK]` in `facts.json` win on any wording. Use the row
that matches the owner. Never select an option that says "I do not require sponsorship" unless that is
true for this country.

| Owner's status in Hong Kong | "Are you legally authorised to work in Hong Kong?" | "Will you now or in the future require sponsorship?" | Free-text sentence (EXAMPLE, edit to fit) |
|---|---|---|---|
| Permanent resident | Yes | No | "I am a Hong Kong permanent resident." |
| Holds a current permission (IANG, TTPS, dependant visa) | Yes, if the permission allows this job | No, unless the permission ends before or during the job | "I hold a [permission] valid until [date], which allows me to work for any employer." |
| Needs a visa, full time | No | Yes | "Yes. I would need a Hong Kong employment visa under the General Employment Policy, which the employer files with me online; it has no quota and Immigration says it normally takes four weeks." |
| Needs a visa, internship, studying abroad | No | Yes | "Yes. I study outside Hong Kong, so the student internship rules do not cover me. The employer would need to sponsor a Training visa or an employment visa under the General Employment Policy." |

Start date: give the owner's earliest start from `facts.json`, or the posting's own intake if later.
Notice period: from `facts.json`.

---

## E. WHERE TO LOOK (boards and ATS)

| Board | URL | Notes |
|---|---|---|
| Hong Kong Talent Engage | hkengage.gov.hk | Official talent portal with a live jobs search, built around TTPS |
| CTgoodjobs | ctgoodjobs.hk | Large local board with a graduate channel |
| Jobsdb HK | hk.jobsdb.com | Largest local board; judge by search, not the front page |
| Indeed HK | hk.indeed.com | Broad, includes graduate programmes |
| eFinancialCareers HK | efinancialcareers.hk | Finance; use the .hk domain, .com serves other markets |
| cpjobs | cpjobs.com | Many recruiter posts |
| LinkedIn | linkedin.com/jobs | Filter Location = Hong Kong SAR |
| Company careers pages | each firm's site | Required for most banks and large corporates |
| Public ATS boards | see below | Account-free apply for many startups and trading firms |

Public ATS APIs (no account): `https://boards-api.greenhouse.io/v1/boards/{slug}/jobs`,
`https://api.lever.co/v0/postings/{slug}?mode=json`,
`https://api.ashbyhq.com/posting-api/job-board/{slug}`. Some firms use the EU Greenhouse host
(`job-boards.eu.greenhouse.io/{slug}`). Filter the results on location "Hong Kong". Slugs go in
`06_RESEARCH/worldwide/ATS-SLUGS-WORLDWIDE.tsv`.

---

## F. SOURCES (read 25 Nov 2026 unless noted)

1. ImmD, General Employment Policy: https://www.immd.gov.hk/eng/services/visas/GEP.html (page dated 16-04-2026)
2. ImmD, Top Talent Pass Scheme: https://www.immd.gov.hk/eng/services/visas/TTPS.html (page dated 10-07-2026, re-read 27 Nov 2026)
3. ImmD, Training: https://www.immd.gov.hk/eng/services/visas/training.html (page dated 27-11-2025)
4. ImmD and Labour and Welfare Bureau, Aggregate List of Eligible Universities: https://www.immd.gov.hk/pdf/aggregate_list.pdf
5. ImmD, IANG: https://www.immd.gov.hk/eng/services/visas/IANG.html (page dated 29-04-2026)
6. ImmD, Quality Migrant Admission Scheme: https://www.immd.gov.hk/eng/services/visas/quality_migrant_admission_scheme.html (16-04-2026)
7. ImmD, FAQ on study policy: https://www.immd.gov.hk/eng/faq/imm-policy-study.html (page dated 30-05-2025)
8. ImmD, specified schemes fees: https://www.immd.gov.hk/eng/specifiedschemes.html (20-10-2025); fee tables: https://www.immd.gov.hk/eng/services/fee-tables/index.html (08-04-2026)
9. PCPD, Code of Practice on Human Resource Management (search snippet only): https://www.pcpd.org.hk/english/data_privacy_law/code_of_practices/code_hrm_1.html
10. Morgan Philips HK, How to write a CV for Hong Kong in 2026 (26 May 2026, recruiter, not official): https://hk.morganphilips.com/insights-hk/how-to-write-a-cv-for-hong-kong-in-2026
15. The Standard, graduate vacancies Q1 2026 (7 May 2026): https://www.thestandard.com.hk/news/article/331421/
