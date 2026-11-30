# FRANCE (FR). Country guide for ATLAS, FORGE, SCOUT and HANDS

General guide for an applicant of any nationality, field or seniority. It holds the public rules
only. Your own status lives in `01_PROFILE/02-authorisation.md` and `facts.json`
(`work_authorisation[]`); this file never decides it for you. The machine rules FORGE and cv_gate
apply are in `02_ENGINE/country_norms/FR.json`; where this guide and that file differ, the JSON wins
and ATLAS fixes the gap on its weekly refresh.

**Read dates.** Sources in section D were read on 25 Nov 2026 by the original ATLAS run. Quotes are
verbatim in French. Salary floors change every year: ATLAS re-reads them each January.

**Not checked (gaps, on purpose first).** The APEC graduate salary page sat behind a CAPTCHA. The
Business France VIE page returned 404 (the official service-public page was read instead). The 2026
internship pay rate (gratification) and the list of shortage jobs (liste des métiers en tension) were
not checked. Blue Card processing times after decree 2026-1001 were not confirmed. The wording of
CESEDA L421-4 was not read.

---

## A. CV AND APPLICATION NORMS

| Item | Norm | Source |
|---|---|---|
| Legal rules | None. "Aucun texte ne précise les conditions de rédaction et d'envoi du CV. Il n'y a donc pas de mentions légales obligatoires à rédiger sur le CV." | S3 |
| Length | One page for early career; two at most (EURES). | country norms |
| Photo | Optional by the official list: "Éventuellement une photographie d'identité." Default: omit. Blogs say finance and consulting still see photos; not official. | S3, S16 |
| Date of birth, age | "âge" is in the list of things a candidate "peut détailler", so optional. Default: omit. | S3 |
| Nationality | Not required by any text. Only beside a work permit fact (standing rule 3). | S3 |
| Address | City and country only. The official page lists "coordonnées (adresse, mail, numéro(s) de téléphone)" as optional detail. | S3 |
| Discrimination | "Il est interdit à l'employeur de demander au candidat de lui communiquer des informations à caractère discriminatoire" | S3 |
| Honesty | "La présence d'informations mensongères sur son CV peut entraîner un licenciement du salarié pour faute (simple ou grave)." Every claim must be in `facts.json`. | S3 |
| Anonymous CV | "L'entreprise n'est pas obligée d'examiner le CV sous forme anonyme." | S3 |
| Format and ATS | One column, text PDF. Scale-ups mostly run Ashby, Lever or Greenhouse; some Teamtailor, Workable, SmartRecruiters. Large groups often run Workday, iCIMS, Avature, Phenom or Radancy front ends, which often need an account (PARK, never create one). | S10, S11 |
| Title line | A short title under the name naming the target role is the French habit. | country norms |
| Language | English CV for English postings. Many French postings ask for fluent French; compare with `tracks[].language_bars`. | S10 |
| Grades | Real grade with its scale. French readers know /20 ("16/20 (French scale, 20 is the top)"). Do not add a mention (très bien) unless the transcript shows one. Never convert. | standing rule 5 |
| Cover letter | Expected: one page, formal, names the company and the team. | country norms (EURES) |
| Salary question | Gross per year in EUR (brut annuel). | country norms |

**Internships (stages).** Up to 6 months, usually named by start month (janvier, mars, juillet,
septembre). Live postings in Nov 2026 showed waves starting January, March, July and September of the
next year. A stage needs a convention de stage signed with your school.

**Strategy consulting calendar (secondary source, S8, updated 7 Nov 2026).** Firms open intern
windows several months ahead, for example "4 à 6 mois avant la date d'intégration souhaitée" or
"trois ou quatre mois d'avance". Tests are common: an online assessment, a logic test, or an online
case, often in English only.

**Graduate salary band (S9, CGE survey 11 June 2026).** "le salaire brut annuel moyen hors primes
s'établit à 39 679 €"; business school graduates ("managers") "40 825 € en moyenne". Working band:
about 38,000 to 45,000 EUR gross a year for new business graduates. Engineering, finance and AI roles
often sit above it (not sourced here). Experienced roles: use `salary.per_market[]`.

**FORGE checklist for FR**
- [ ] One page early career (two at most), one column, text PDF.
- [ ] No photo, no date of birth, no age, no marital status unless the norms file says otherwise.
- [ ] Header: name, city and country, email, phone, LinkedIn. No street address.
- [ ] Title line under the name naming the target role.
- [ ] Permit line only if `work_authorisation[]` holds a France entry with a `cv_line`.
- [ ] Every grade with its own scale. No percent or GPA conversion.
- [ ] French level written exactly as in `facts.json`; never higher.
- [ ] Cover letter always, one page, names the company and the team.
- [ ] Salary in brut annuel. If you need a talent card or Blue Card, never enter a number below its floor in B without asking the owner.
- [ ] Internship postings: name the start month the posting names.
- [ ] KILL and FLAG phrases in B checked on every posting before building.
- [ ] No long dashes.

---

## B. WORK AND VISA ROUTES (public rules only)

**Who needs nothing.** Citizens of the EU, EEA and Switzerland can work in France without a permit.
Everyone else needs a card or authorisation that allows work. No quota or lottery is named on any
official page read for these routes.

| Route | Who it fits | Salary floor | Who applies | Employer cost | Source |
|---|---|---|---|---|---|
| **Salarié (standard work authorisation)** | Any job, any degree | "La rémunération ne peut pas être inférieure au Smic" (or the collective agreement) | Employer, online: "la demande d'autorisation de travail se fait uniquement sur internet" | Tax for 12 months or longer: "Inférieur à 4 667,54 € 55 % du salaire mensuel brut", capped at "2 567,15 €". Job ad test: "l'offre d'emploi doit avoir été publiée pendant un délai de 3 semaines consécutives" unless the job is on the shortage list or another exemption applies. | S2 |
| **Talent, salarié d'une entreprise innovante** | Jobs at a "jeune entreprise innovante ou une entreprise reconnue innovante par le ministère de l'économie", "fonctions en lien direct avec le projet de recherche et de développement". No French degree asked. | "rémunération brute annuelle supérieure ou égale à 39 582 €" | The worker, with the employer's contract and attestation | "Votre employeur n'a pas à demander d'autorisation de travail et est exonéré du paiement de la taxe". Card fee to the holder: "350 € (droit de timbre de 50 € + taxe de 300 € )" | S1 |
| **Talent, carte bleue européenne (EU Blue Card)** | "diplôme sanctionnant au moins 3 années d'études supérieures"; "contrat de travail de 6 mois minimum" | "1,5 fois le salaire brut moyen annuel de référence, soit 59 373,00 € brut annuel" | The worker | None: "exonéré du paiement de la taxe". Delays changed by decree n°2026-1001 from 30 Oct 2026 (not confirmed). | S1 |
| **Talent, salarié qualifié** | Needs "un diplôme au moins équivalent au master" obtained "en France" | 39,582 EUR | The worker | none | S1 |
| **Talent, salarié en mission** | Already employed by a group abroad, "ancienneté d'au moins 3 mois dans le groupe" | 39,582 EUR | The group | none | S1 |
| **RECE / APS job-search permit** | Graduates of a French degree | n/a | The graduate | n/a | S1, S5 (not re-read in full) |
| **VIE (international volunteer)** | "Être français ou ressortissant d'un pays de l'Espace économique européen (EEE)" | n/a | n/a | n/a | S15 |
| **Stagiaire (intern, long stay visa VLS-TS)** | Stage over 3 months: "Cette convention est conclue entre vous , l' établissement de formation à l'étranger et votre entreprise d'accueil en France." "La durée du stage ne peut pas excéder 6 mois." Under 3 months: "vous devez demander un visa de court séjour". | Resources: "Vous devez avoir au minimum 615 € par mois de ressources pour vivre en France durant votre séjour." | Host firm has the convention validated: "L'entreprise qui vous accueille en France doit, 2 mois au moins avant le début du stage (ou 1 mois si votre stage relève d'un programme de coopération européen ou intergouvernemental), faire valider la convention de stage par l'administration." | Renewal: "vous devez régler 150 € par timbres fiscaux" | S4 |

**Which route, in plain words**
- EU, EEA or Swiss citizen: no permit.
- French degree holder: salarié qualifié talent card, or the job-search permit after graduation.
- Tech or R&D job at an innovative firm: talent entreprise innovante (39,582 EUR floor, no employer tax).
- High salary (59,373 EUR or more) and a 3 year degree: Blue Card.
- Anything else: the standard salarié authorisation (employer pays the tax and runs the 3 week ad).
- Internship from a school abroad: convention de stage plus the intern visa, validated 2 months ahead.
- A job-ad exemption exists for some French graduates. Code du travail R5221-21 3° exempts "L'étudiant
  visé au second alinéa de l' article L. 421-4 du code de l'entrée et du séjour des étrangers et du
  droit d'asile qui, titulaire d'un diplôme obtenu dans l'année, justifie d'un contrat de travail en
  relation avec sa formation" (S17). L421-4 was not read: do not rely on it without checking.
- Not sure: you own this yourself. Ask the préfecture or a lawyer and save the answer in `03_SOURCES/`.

**Phrases seen in live postings (read Nov 2026, employers not named)**

KILL when your facts do not meet them (quote the phrase in the log):
- "You must be legally eligible to work from France"
- "Must have work authorization for France"
- "Please apply only if you have the required work authorization to complete the internship in the relevant country for its full duration"
- "You are authorized to work in France (EU Nationality or in possession of valid student visa/work permit)"
- VIE in the title, unless you are an EEA national.
- "habilitation" or "security clearance" (defence and aerospace).
- French above your bar: "French : Fluent (C2 level required)", "français courant indispensable", "French native", "Fluent French (required)", "fluent in both French and English", "Fluency in English and French required".

FLAG (keep, mark for check; visa is stated, never a filter):
- "Visa sponsorship is not available for this position" and "Please note we are unable to provide relocation or visa sponsorship for this position".
- "Work authorization for the country in which you are hired" with no sponsorship line.
- "convention de stage obligatoire", "stage de fin d'études" (needs a school agreement).
- "alternance", "apprentissage", "apprentice" (needs a French training contract, and a work authorisation for non-EU nationals, S2).
- "Anglais professionnel, niveau B2" alone is fine.

---

## C. FORM ANSWERS (HANDS reads this)

HANDS takes every answer from `facts.json` (`work_authorisation[]` for France, `availability`) and
`01_PROFILE/ANSWER BANK.md`. This file only gives the shape. If the France entry is missing, PARK the
application and ask the owner; never guess a status.

- "Are you legally authorised to work in France?": `work_authorisation[FR].form_answer`.
- "Will you now or in the future require sponsorship?": `needs_sponsorship`. Never tick an option
  containing "I do not require sponsorship" when the facts say you need one.
- Start date and notice period: `availability`, or the posting's own intake if that is later.

EXAMPLE answers (invented person, Jane Doe; replace with your own facts):
- EU citizen: "Yes. I am an EU citizen and can work in France without a permit."
- Non-EU, full time: "Yes. I would need a French work permit for this role (carte talent, EU Blue Card or a standard work authorisation)." French form: "Oui. J'aurai besoin d'une autorisation de travail en France pour ce poste (carte talent, carte bleue européenne ou autorisation de travail salarié)."
- Non-EU, internship from a school abroad: "Yes. An internship in France needs a convention de stage signed by my school, the host company and me, validated by the authorities, and then a long stay intern visa." French form: "Oui. J'aurai besoin d'une convention de stage validée par l'administration et d'un visa long séjour stagiaire."

---

## D. SOURCES (read 25 Nov 2026)

1. Service Public, "Carte talent : carte de séjour pluriannuelle d'un étranger en France", vérifié le 01 juin 2026: https://www.service-public.gouv.fr/particuliers/vosdroits/F16922
2. Service Public, "Autorisation de travail d'un salarié étranger en France", vérifié le 18 juin 2026: https://www.service-public.gouv.fr/particuliers/vosdroits/F2728
3. Service Public, "Curriculum vitae (CV) - Candidature à une offre d'emploi", vérifié le 20 février 2026: https://www.service-public.gouv.fr/particuliers/vosdroits/F33336
4. Service Public, "Stagiaire étranger en France : visa de long séjour ou carte de séjour", vérifié le 01 juin 2026: https://www.service-public.gouv.fr/particuliers/vosdroits/F17312
5. Service Public, "Travail d'un étranger en France : carte de séjour - salarié/travailleur temporaire", vérifié le 01 mai 2026 (title only checked): https://www.service-public.gouv.fr/particuliers/vosdroits/F15898
8. Road to Offer, "Calendrier recrutement conseil en stratégie : stage 2026/27", "Mis à jour le 7 nov. 2026" (secondary source): https://www.roadtooffer.com/fr/blog/recrutement-conseil-strategie-calendrier
9. Diplomeo, "Enquête Insertion CGE 2026", "Publié le 15 juin 2026" (reports the CGE survey of 11 June 2026): https://diplomeo.com/actualite-cge_resultats_enquete_insertion_2026
10. Public ATS APIs: https://api.ashbyhq.com/posting-api/job-board/<slug>, https://api.lever.co/v0/postings/<slug>?mode=json, https://boards-api.greenhouse.io/v1/boards/<slug>/jobs?content=true (slugs in `ATS-SLUGS-WORLDWIDE.tsv`)
11. Employer careers pages scanned for ATS vendor names, 25 Nov 2026 (not listed in the kit).
14. APEC, jeunes diplômés Bac+5 (Nov 2025), CAPTCHA wall, not read: https://www.apec.fr/tendances-emploi-cadre/recrutement-et-pratiques-rh/une-insertion-professionnelle-plus-difficile-pour-les-jeunes-diplomes-au-prix-de-concessions-importantes-.html
15. Service Public, "Volontariat international en entreprise (VIE)", vérifié le 05 juin 2026: https://www.service-public.gouv.fr/particuliers/vosdroits/F10040
16. Blog on photo practice (not official, not followed): https://www.resumemate.io/blog/france-cv-format-photo-personal-details-and-rules/
17. Code du travail R5221-21 ("Mis à jour le : 01/05/2021"): https://code.travail.gouv.fr/code-du-travail/r5221-21

Numbers skip where the original run used a source about one named employer; those are left out of the kit.
