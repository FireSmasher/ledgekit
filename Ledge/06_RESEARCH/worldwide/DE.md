# GERMANY (DE). Country guide for ATLAS, FORGE, SCOUT and HANDS

General guide for an applicant of any nationality, field or seniority. It holds the public rules
only. Your own status lives in `01_PROFILE/02-authorisation.md` and `facts.json`
(`work_authorisation[]`); this file never decides it for you. The machine rules FORGE and cv_gate
apply are in `02_ENGINE/country_norms/DE.json`; where this guide and that file differ, the JSON wins
and ATLAS fixes the gap on its weekly refresh.

**Read dates.** Sources in section D were read on 25 Nov 2026 by the original ATLAS run. Laws and
salary floors change every year: ATLAS re-reads the floors each January and marks anything older than
a year as STALE.

**Not checked (gaps, on purpose first).** make-it-in-germany.com returned a bot wall on every page.
No official end-to-end processing time was found for any permit. The 2027 Blue Card floors were not
yet published on the read date. The Chancenkarte (opportunity card, §20a AufenthG) was not read for
this guide: if it matters to you, ATLAS reads it before you rely on it.

---

## A. CV AND APPLICATION NORMS

| Item | Norm | Basis |
|---|---|---|
| Language | Follow the posting. An English posting takes an English CV. A German posting usually wants a German CV (Lebenslauf) and German at the level it names. Never claim a German level above your real one. | posting text |
| Length | Two pages is the German habit for experienced people; one page is fine and not punished for early career. The stricter of the norms file and your `style.cv_pages` wins. | country norms |
| Photo | Not required. Traditional and smaller firms on German-language postings may still expect one; international firms and English postings do not. Default: no photo on English applications. | country norms (Bundesagentur guidance, re-read by ATLAS) |
| Date of birth, marital status | Leave out. | country norms |
| Nationality | Only beside a work permit fact, never alone (standing rule 3). | COUNTRY-NORMS-SCHEMA |
| Address | City and country is enough. | country norms |
| Format and ATS | One column, text PDF, no keyword lists in PDF metadata. Startups and scale-ups mostly run Greenhouse, Ashby or Lever. Large firms often run SuccessFactors, Taleo, SmartRecruiters, Workday or Eightfold, which often need an account (an account means PARK, never create one). | public ATS APIs, S11 |
| Grades | Write the real grade and its scale ("3.7/4.0 (US scale)", "16/20 (French scale)"). In Germany 1.0 is the best grade and 4.0 the lowest pass; never convert your grade to the German scale yourself. | standing rule 5 |
| Cover letter | Send one when the form has a field for it. Many startup forms make it optional; large firms often expect one. | country norms |
| Tests | Large firms often send an online test shortly after you apply. Timed tests, game tests and video interviews go to the owner with their deadline, never done by the agent. | live postings, Nov 2026 |
| Graduate schemes | Many open in January and February for an autumn start, and some have a strict "finish your studies between X and Y" window. Read the eligibility dates before building. | live postings, Nov 2026 |
| Salary band, graduate | StepStone (page dated 7 Jan 2025): median starting salary with a degree about 45,000 EUR gross a year, 47,000 EUR in another line of the same article. Older figure, use as a rough guide only. | S10 |

**FORGE checklist for DE**
- [ ] CV language matches the posting; German level written exactly as in `facts.json`.
- [ ] Page count within the norms file and `style.cv_pages`.
- [ ] No photo unless the norms file and the posting call for it; no date of birth, no marital status, no signature.
- [ ] Location line: city and country only.
- [ ] Permit line only if `work_authorisation[]` holds a Germany entry with a `cv_line`.
- [ ] Every grade with its own scale; no conversion.
- [ ] Posting checked for the KILL and FLAG phrases in B4 before building.
- [ ] Cover letter built when the form has a field for it.
- [ ] Salary field: gross per year in EUR, from `salary.per_market[]`. If you need a Blue Card, do not enter a number below the floor in B1 without asking the owner.
- [ ] No long dashes.

---

## B. WORK AND VISA ROUTES (public rules only)

**Who needs nothing.** Citizens of the EU, EEA (Iceland, Liechtenstein, Norway) and Switzerland can
work in Germany without a permit. Everyone else needs a residence title that allows work. This
section lists the main ones so the owner can check which fits; the owner records the answer in
`02-authorisation.md` with their own document as the source.

**B1. Main routes** (quotes verbatim, German law text)

| Route | Who it fits | What the law says | Salary floor | Who acts | Source |
|---|---|---|---|---|---|
| §16b student permit | Students enrolled in Germany | "insgesamt bis zu 140 Arbeitstage im Jahr"; "Studentische Nebentätigkeiten werden nicht angerechnet." | none | none | S1 |
| Mandatory internship during studies | Students whose course requires it | "Keiner Zustimmung bedarf ... ein Praktikum ... während eines Aufenthaltes zum Zweck ... des Studiums, das vorgeschriebener Bestandteil der Ausbildung ist oder zur Erreichung des Ausbildungszieles nachweislich erforderlich ist". This only removes the Federal Employment Agency (Bundesagentur) approval step. | none | none | S2 |
| §20 job search after study | Graduates of a German university who studied on §16b | "wird einem Ausländer nach erfolgreichem Abschluss eines Studiums im Bundesgebiet im Rahmen eines Aufenthalts nach § 16b ... eine Aufenthaltserlaubnis erteilt"; "für einen Zeitraum von bis zu 18 Monaten"; "setzt die Lebensunterhaltssicherung voraus." | none | the graduate applies | S3 |
| §18b skilled worker, academic | Anyone with a recognised degree and a qualified job offer | "Einer Fachkraft mit akademischer Ausbildung wird eine Aufenthaltserlaubnis zur Ausübung jeder qualifizierten Beschäftigung erteilt." Needs "ein konkretes Arbeitsplatzangebot" and Bundesagentur approval under §39, which checks the job is not on worse terms than for local staff ("nicht zu ungünstigeren Arbeitsbedingungen"), "ohne Vorrangprüfung". | no fixed figure under age 45; a floor applies only "nach Vollendung des 45. Lebensjahres" | employer gives the offer | S5, S6, S25 |
| §18g EU Blue Card, standard | Degree holders with an offer of at least six months | "mindestens 50 Prozent der jährlichen Beitragsbemessungsgrenze"; "eine Beschäftigungsdauer von mindestens sechs Monaten". No Bundesagentur approval. | 50,700 EUR (2026) | employer gives the offer | S7, S4 |
| §18g Blue Card, lower floor | Shortage jobs (listed groups in §18g(1)) or a degree no more than three years old | degree "nicht mehr als drei Jahre vor der Beantragung"; "mit Zustimmung der Bundesagentur für Arbeit" | 45,934.20 EUR (2026) | employer offer plus Bundesagentur approval | S7, S4 |
| §81a fast track | People entering from abroad on §18b or §18g | "Arbeitgeber können bei der zuständigen Ausländerbehörde in Vollmacht des Ausländers ... ein beschleunigtes Fachkräfteverfahren beantragen." Fee: "411 Euro". | n/a | employer, optional | S8, S9 |
| §16e EU study internship | Students or recent graduates (last two years) doing an internship linked to their studies | degree "in den letzten zwei Jahren vor der Antragstellung" or "ein Studium ..., das zu einem Hochschulabschluss führt", plus Bundesagentur approval or an exemption | n/a | n/a | S19 |

- **Floors change every year.** They are set by an Interior Ministry notice "jeweils bis zum 31.
  Dezember des Vorjahres im Bundesanzeiger" (S6). The 2026 notice is dated 2 Dec 2025 (S4). A job
  starting in a later year uses that year's figure.
- **Processing time.** No official end-to-end figure found. For the Bundesagentur step only, approval
  "gilt als erteilt" if the agency does not reply within two weeks; one week under §81a (§36 Abs. 2
  BeschV, S26).
- **Cost to employer.** No statutory employer fee in §18b or §18g as read; §81a costs 411 EUR if the
  employer chooses it (S9).
- **A permit can end early.** "Ist eine für die Erteilung ... wesentliche Voraussetzung entfallen, so
  kann die Frist auch nachträglich verkürzt werden" (§7 Abs. 2, S27). A student permit after
  graduation is an example: check your own case before you promise a date.

**B2. Which route, in plain words**
- EU, EEA or Swiss citizen: no permit. Answer "Yes" to the right-to-work question.
- Already holding a German permit that allows the job: check its end date and any hour cap against
  the contract dates; write the result in `02-authorisation.md`.
- Degree holder with an offer: Blue Card if the pay clears the floor, else §18b.
- Student in Germany: internships and student jobs inside the 140 day rule; a mandatory internship
  skips the Bundesagentur step.
- Not sure: you own this yourself. Ask the immigration office (Ausländerbehörde) or a lawyer, and
  save the answer as a source in `03_SOURCES/`.

**B3. Phrases seen in live postings (read Nov 2026, employers not named)**

KILL when your facts do not meet them (quote the phrase in the log):
- "Are a U.S. citizen and able to obtain and maintain a Secret security clearance."
- "able and willing to obtain a German government security clearance ( SÜ2 )"
- "Right to work in the region and fluent German will be required." (kills on German level when yours is lower)
- "Verhandlungssicher in Wort und Schrift auf Deutsch und Englisch" / "Verhandlungssichere Deutschkenntnisse" (business-fluent German, compare with `tracks[].language_bars`)
- "Complete your studies between 1st January 2026 and 31st July 2027." (graduation window; kill if your date falls outside)

FLAG (read the posting, never kill on the phrase alone; visa is stated, never a filter):
- "Visa sponsorship is not offered for this role."
- "Willingness and eligibility to undergo a security clearance (Sicherheitsüberprüfung) if required by our customers."
- "affiliations with countries listed under § 13 para. 1 no. 17 SÜG may affect the application". The law holds no list itself; it names states "in denen nach Feststellung des Bundesministeriums des Innern besondere Sicherheitsrisiken ... zu besorgen sind" (S28). The list was not found.
- "subject to local working legislation and visa requirements" (neutral).

---

## C. FORM ANSWERS (HANDS reads this)

HANDS takes every answer from `facts.json` (`work_authorisation[]` for Germany, `availability`) and
`01_PROFILE/ANSWER BANK.md`. This file only gives the shape. If the Germany entry is missing, PARK
the application and ask the owner; never guess a status.

- "Are you legally authorised to work in Germany?": `work_authorisation[DE].form_answer`.
- "Will you now or in the future require sponsorship?": `needs_sponsorship`. If a permit ends before
  the contract would, the answer is "Yes". Never tick an option containing "I do not require
  sponsorship" when the facts say you need one.
- Start date and notice period: `availability`, or the posting's own intake if that is later.

EXAMPLE answers (invented person, Jane Doe; replace with your own facts):
- EU citizen: "Yes. I am an EU citizen and can work in Germany without a permit."
- Non-EU, holding a German permit that covers the role: "Yes. I hold a German residence permit that allows this work, valid to 31.12.2028."
- Non-EU, needs a permit: "Not yet. I would need an EU Blue Card or a skilled worker permit, which I can apply for with your offer."

---

## D. SOURCES (read 25 Nov 2026)

1. §16b AufenthG: https://www.gesetze-im-internet.de/aufenthg_2004/__16b.html
2. §15 BeschV: https://www.gesetze-im-internet.de/beschv_2013/__15.html
3. §20 AufenthG: https://www.gesetze-im-internet.de/aufenthg_2004/__20.html
4. Bundesanzeiger, Interior Ministry notice on §18g minimum salaries 2026, dated 2 Dec 2025, published 18 Dec 2025: https://www.bundesanzeiger.de/pub/publication/REViP4bN6jVdpGxPaiQ/content/REViP4bN6jVdpGxPaiQ/BAnz%20AT%2018.12.2025%20B3.pdf
5. §18b AufenthG: https://www.gesetze-im-internet.de/aufenthg_2004/__18b.html
6. §18 AufenthG: https://www.gesetze-im-internet.de/aufenthg_2004/__18.html
7. §18g AufenthG: https://www.gesetze-im-internet.de/aufenthg_2004/__18g.html
8. §81a AufenthG: https://www.gesetze-im-internet.de/aufenthg_2004/__81a.html
9. §47 AufenthV (fee): https://www.gesetze-im-internet.de/aufenthv/__47.html
10. StepStone, Einstiegsgehalt nach Studium ("Aktualisiert: 07.01.2025"): https://www.stepstone.de/magazin/artikel/einstiegsgehalt-nach-studium
11. Public ATS APIs: https://boards-api.greenhouse.io/v1/boards/<slug>/jobs, https://api.ashbyhq.com/posting-api/job-board/<slug>, https://api.lever.co/v0/postings/<slug>, https://api.smartrecruiters.com/v1/companies/<id>/postings (slugs in `ATS-SLUGS-WORLDWIDE.tsv`)
19. §16e AufenthG: https://www.gesetze-im-internet.de/aufenthg_2004/__16e.html
24. Unreached: https://www.make-it-in-germany.com/en/visa-residence/types/eu-blue-card (bot wall)
25. §39 AufenthG: https://www.gesetze-im-internet.de/aufenthg_2004/__39.html
26. BeschV in full (§36): https://www.gesetze-im-internet.de/beschv_2013/BJNR149910013.html
27. §7 AufenthG: https://www.gesetze-im-internet.de/aufenthg_2004/__7.html
28. §13 SÜG: https://www.gesetze-im-internet.de/s_g/__13.html

Numbers skip where the original run used a source about one named employer; those are left out of the kit.
