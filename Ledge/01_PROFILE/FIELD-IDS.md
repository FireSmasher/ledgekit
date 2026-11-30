# FIELD IDS. Every onboarding question, and exactly where its answer goes

Onboarding asks these questions in this order. Each answer is written to the file and field named here,
and nowhere else. Any agent that needs a fact reads it from that place; if the place is empty, the agent
asks the owner using the same id, so a question is never asked twice in different words.

Where an answer goes:

- `config:` = `00_ME/ledge.config.json` (explained in `00_ME/CONFIG.md`)
- `facts:` = `01_PROFILE/facts.json` (explained in `install/FACTS-SCHEMA.md`)
- `profile:` = the human-readable profile file in `01_PROFILE/` (the story, with sources)
- `answers:` = `01_PROFILE/ANSWER BANK.md`, the standing answer to a form question, under the heading named
- `form:` = `00_ME/FORM-FACTS.md`, the paste-ready form block, under the section named

A fact goes in `facts` and its `profile` file together: `facts` is what machines read, `profile` is where
the owner keeps the proof and the context. Answers marked **(proof)** need a document in `03_SOURCES/`
before `verified` may be `true`.

---

## Q-ID. Identity and contact

| Id | Question | Goes to |
|---|---|---|
| Q-ID.0 | What do you want to call your system? (asked first; empty means "Ledge") | config: `system_name`. Shown in reports, briefs, the greeting and README; never on a CV, letter, email or form. |
| Q-ID.1 | Full legal name, as on your passport | facts: `identity.full_legal_name`; profile: `01-identity.md` Full legal name; form: 1 Identity and contact **(proof)** |
| Q-ID.2 | First name, last name | facts: `identity.first_name`, `identity.last_name`; form: 1 |
| Q-ID.3 | Name as it should appear on a CV | facts: `identity.cv_name`; config: `owner.name` |
| Q-ID.4 | What people call you | facts: `identity.preferred_name`; config: `owner.preferred_name`; answers: Identity and contact, Preferred name |
| Q-ID.5 | Pronouns (optional, leave empty to skip) | facts: `identity.pronouns`; answers: Personal and identity questions, Preferred pronouns |
| Q-ID.6 | Your own email (the only address Ledge may send to) | config: `owner.own_email`; facts: `identity.contact.email`; form: 1 |
| Q-ID.7 | A second email, if forms should use another | answers: Identity and contact, Secondary email |
| Q-ID.8 | Phone with country code | facts: `identity.contact.phone`; form: 1 |
| Q-ID.9 | LinkedIn URL | config: `owner.linkedin`; facts: `identity.contact.linkedin`, `links[]` |
| Q-ID.10 | GitHub, portfolio or website | facts: `identity.contact.github`, `identity.contact.website`, `links[]` |
| Q-ID.11 | Full address (street, postcode, city, region, country) | facts: `identity.address.*`; form: 1 Address line 1, Address line 2, City, District, Country |
| Q-ID.12 | Date of birth (only printed where a country expects it) | facts: `identity.date_of_birth`; form: 1 **(proof)** |
| Q-ID.13 | Place of birth (some admin forms ask) | facts: `identity.place_of_birth` |
| Q-ID.14 | Nationality or nationalities | facts: `identity.nationalities`; profile: `01-identity.md` Nationality **(proof)** |
| Q-ID.15 | A recent headshot, or none | facts: `identity.photo.path` (file in `01_PROFILE/photo/`) |
| Q-ID.16 | Driving licence and class | facts: `identity.driving_licence`; answers: Miscellaneous, Driving licence |
| Q-ID.17 | Willing to relocate, and where | facts: `identity.relocation`; answers: Miscellaneous, Willing to relocate |
| Q-ID.18 | Diversity questions: gender, gender identity, sexual orientation, ethnicity, religion, disability, veteran status. For each: your answer, or "prefer not to say" | answers: Personal and identity questions (one row each); form: 2 Diversity. Never printed on a CV. |
| Q-ID.19 | Reasonable adjustments you want at interview, if any | answers: Personal and identity questions, Reasonable adjustment at interview |
| Q-ID.20 | Signature image and the town you date documents in (only for countries that expect a signed CV) | facts: `signature.image_path`, `signature.place_for_dating` |

## Q-COUNTRY. Where you are, and where you will apply

| Id | Question | Goes to |
|---|---|---|
| Q-COUNTRY.1 | Country you live in now | facts: `identity.address.country_code` |
| Q-COUNTRY.2 | Every country you will apply to | config: `tracks[].countries`. Each code needs `02_ENGINE/country_norms/<CC>.json`; onboarding lists the missing ones for ATLAS. |
| Q-COUNTRY.3 | For each of those, which language would you write the CV in | used to pick the right `variants` entry in that country's norms file; config: `tracks[].language_bars` for languages you will not work in |
| Q-COUNTRY.4 | Paper size you are used to (A4 or US Letter) | none: paper always follows the posting's country norms. Asked only to warn you when it changes. |

## Q-GOAL. What you want, and how you will know it worked

| Id | Question | Goes to |
|---|---|---|
| Q-GOAL.1 | In one sentence: the job you want, where, and by when | config: `goals.headline` |
| Q-GOAL.2 | Target job titles, and for each one why you fit or want it | config: `goals.target_roles[]` (`title`, `why`, `track`) |
| Q-GOAL.3 | Countries and cities, in order of preference | config: `tracks[].countries`, `tracks[].cities` |
| Q-GOAL.4 | Timeline: when the search starts, when you want an offer, the latest start date | config: `goals.timeline.search_start`, `offer_by`, `start_by` |
| Q-GOAL.5 | Fewest and most applications a day you can stand behind | config: `metrics.daily_floor`, `metrics.daily_ceiling`, `tracks[].daily_floor`, `tracks[].daily_ceiling` |
| Q-GOAL.6 | Applications a week you aim for | config: `metrics.weekly_target` |
| Q-GOAL.7 | Interview rate you aim for (interviews per 100 applications) | config: `metrics.target_interview_rate` (stored as a share: 8 per 100 is `0.08`) |
| Q-GOAL.8 | Lowest pay you accept, and what you will ask for, per market | config: `salary.floor`, `salary.target`, `salary.per_market[]` (see Q-SAL) |
| Q-GOAL.9 | Deal breakers: anything that ends an application at once | config: `goals.deal_breakers`, and copied as a rule into `tracks[].kill_rules` where it is about postings |
| Q-GOAL.10 | Reach roles: how often to try one step above your level, and which titles | config: `goals.reach_roles.share_of_applications`, `examples`, `why` |
| Q-GOAL.11 | What does success after 90 days look like, in numbers | config: `goals.success_90_days` (`applications`, `interviews`, `final_rounds`, `offers`, `note`) |

## Q-TRACK. Kinds of search

One block of questions per track. Most owners have one or two.

| Id | Question | Goes to |
|---|---|---|
| Q-TRACK.1 | Name this search in a sentence | config: `tracks[].label`; `tracks[].id` is set to A, B, C in order |
| Q-TRACK.2 | Full-time, internship, working student, part-time, remote or freelance | config: `tracks[].kind` |
| Q-TRACK.3 | Start window for this track | config: `tracks[].start_window` |
| Q-TRACK.4 | The kinds of work in this track | config: `tracks[].role_families` |
| Q-TRACK.5 | For each language you do not work in: the highest level a posting may demand | config: `tracks[].language_bars` |
| Q-TRACK.6 | Postings to skip on sight (seniority, contract type, sector, travel) | config: `tracks[].kill_rules` |

## Q-METRIC. How the weekly review judges progress

| Id | Question | Goes to |
|---|---|---|
| Q-METRIC.1 | Days of silence before an application counts as stale | config: `metrics.stale_days` |
| Q-METRIC.2 | Check every morning whether applied postings are still online? | config: `metrics.posting_watch` |
| Q-METRIC.3 | Daily floor, ceiling, weekly target, interview-rate target | same fields as Q-GOAL.5 to Q-GOAL.7; asked again only if left empty |

## Q-SAL. Pay

| Id | Question | Goes to |
|---|---|---|
| Q-SAL.1 | Main currency | config: `salary.currency` |
| Q-SAL.2 | Floor and target in your main market (gross per year) | config: `salary.floor`, `salary.target`; answers: Pay; form: 9 Pay |
| Q-SAL.3 | For each other country: currency, per year or per month, floor, target, and where the number came from | config: `salary.per_market[]`; answers: Pay, one row per market |
| Q-SAL.4 | How to answer a form that wants one number when no band is published | config: `salary.per_market_notes`; answers: Pay, No band |
| Q-SAL.5 | How to answer when a band is published | answers: Pay, Published band (start value: ask near the top) |
| Q-SAL.6 | Current pay, only if you are happy to share it where it is legal to ask | answers: Pay, Compensation |

## Q-AUTH. Right to work and availability

| Id | Question | Goes to |
|---|---|---|
| Q-AUTH.1 | For each target country: your status there (citizen, permanent resident, permit holder, needs a permit) | facts: `work_authorisation[].country`, `status`; profile: `02-authorisation.md`; answers: Work authorisation, Do you have the right to work here **(proof)** |
| Q-AUTH.2 | The document, and when it ends | facts: `work_authorisation[].document`, `valid_until` **(proof)** |
| Q-AUTH.3 | Any limit on hours per week | facts: `work_authorisation[].hours_cap_per_week`; answers: Work authorisation, Work hour cap |
| Q-AUTH.4 | Do you need sponsorship there, now or later | facts: `work_authorisation[].needs_sponsorship`; answers: Work authorisation, Do you need sponsorship, Visa sponsorship |
| Q-AUTH.5 | The one line for a CV header, if the country wants one | facts: `work_authorisation[].cv_line` |
| Q-AUTH.6 | The exact form answer, per country | facts: `work_authorisation[].form_answer`; form: 3 Work authorisation and visa |
| Q-AUTH.7 | Earliest start date | facts: `availability.earliest_start`; answers: Availability and dates, Earliest start date |
| Q-AUTH.8 | Notice period | facts: `availability.notice_period`; answers: Availability and dates, Notice period |
| Q-AUTH.9 | Hours per week you can work, and which days | facts: `availability.hours_per_week`; answers: Availability and dates, Hours per week, Which days |
| Q-AUTH.10 | If studying: when studies finish, and whether the role must be a mandatory internship | facts: `availability.end_of_studies`; answers: Availability and dates, When do studies finish, Is this a mandatory internship, Currently enrolled |
| Q-AUTH.11 | Do you have another job now | answers: Availability and dates, Do you have another job |
| Q-AUTH.12 | The availability sentence for a CV, per kind of track | facts: `availability.lines` |
| Q-AUTH.13 | For working-student, part-time or internship roles: the shortest and longest stay you can commit to, in months | facts: `availability.min_commitment_months`, `max_commitment_months`; answers: Availability and dates, Working student or internship duration |

## Q-EDU. Education (one block per school, most recent first)

| Id | Question | Goes to |
|---|---|---|
| Q-EDU.1 | School, city, country | facts: `education[].org`, `place`; profile: `03-education.md`; form: 5 Education |
| Q-EDU.2 | Degree and field | facts: `education[].degree`, `field` |
| Q-EDU.3 | Start and end (or expected end) month | facts: `education[].start`, `end`, `status` |
| Q-EDU.4 | Grade exactly as written, its scale, and any rank | facts: `education[].grade.value`, `scale`, `as_written`, `rank` **(proof)** |
| Q-EDU.5 | Any official grade conversion, and who issued it | facts: `education[].grade.conversions[]`; answers: Miscellaneous, Degree classification **(proof)** |
| Q-EDU.6 | Thesis or major project | facts: `education[].thesis` |
| Q-EDU.7 | Lines worth showing (courses, awards, exchange) | facts: `education[].bullets[]` |
| Q-EDU.8 | Certificates and tests: asked as the Q-CERT blocks below | facts: `certifications[]`; profile: `04-certifications.md`; form: 8 Skills, certifications and tests **(proof)** |

## Q-EXP. Work experience (one block per job, most recent first)

| Id | Question | Goes to |
|---|---|---|
| Q-EXP.1 | Employer, what it does in a few words, city | facts: `experience[].org`, `org_descriptor`, `place`; profile: `05-experience.md`; form: 6 Employment history |
| Q-EXP.2 | Job title exactly as on your contract or reference | facts: `experience[].role` **(proof)** |
| Q-EXP.3 | Kind of contract | facts: `experience[].employment_type` |
| Q-EXP.4 | Start and end month, or still there | facts: `experience[].start`, `end`, `current` |
| Q-EXP.5 | What you did and what changed because of it, with numbers | facts: `experience[].bullets[]` (each with `source`, `verified`) |
| Q-EXP.6 | Proof for each number (reference letter, payslip, report, email) | facts: `bullets[].source`; file in `03_SOURCES/`. A line with no proof yet stays `verified: false` and is listed in `13-open-items.md` until you prove it. |
| Q-EXP.7 | A reference who agreed to be named, if any | facts: `references[]` with `consent_given`; answers: Miscellaneous, References |

## Q-PROJ. Projects, side work, leadership, public work

| Id | Question | Goes to |
|---|---|---|
| Q-PROJ.1 | Projects you can show (course, personal, open source, freelance), with what you did yourself | facts: `projects[]`; profile: `06-project-evidence.md` |
| Q-PROJ.2 | Anything you founded or run on the side: asked as the Q-VENT blocks below | facts: `projects[]`; profile: `07-ventures.md` |
| Q-PROJ.3 | Societies, volunteering, team captaincy | facts: `leadership[]`; profile: `08-leadership.md` |
| Q-PROJ.4 | Public work with numbers you can prove (portfolio, publications, audience) | facts: `projects[]`; profile: `10-public-work.md` **(proof)** |
| Q-PROJ.5 | Assessments on file (personality or strengths tests) you are happy to use in interview prep | profile: `12-assessments.md` (never on a CV) |

## Q-VENT. Ventures (one block per thing you founded or run on the side)

| Id | Question | Goes to |
|---|---|---|
| Q-VENT.1 | Name, and what it does in a few words | facts: `projects[]` with `kind: "venture"`; profile: `07-ventures.md` |
| Q-VENT.2 | Your role, and start and end month (or still running) | facts: `projects[].role`, `start`, `end` |
| Q-VENT.3 | What you did and what changed, with numbers you can prove (customers, revenue, users) | facts: `projects[].bullets[]` **(proof)** |
| Q-VENT.4 | A public link, if any | facts: `projects[].link` |

## Q-CERT. Certificates and tests (one block each)

| Id | Question | Goes to |
|---|---|---|
| Q-CERT.1 | Name of the certificate or test | facts: `certifications[].name`; profile: `04-certifications.md`; form: 8 Skills, certifications and tests |
| Q-CERT.2 | Who issued it | facts: `certifications[].issuer` |
| Q-CERT.3 | Month and year, and the score if it has one | facts: `certifications[].date`, `score` **(proof)** |
| Q-CERT.4 | Credential id or link, if any | facts: `certifications[].id`, `link` |

## Q-SKILL. Skills

| Id | Question | Goes to |
|---|---|---|
| Q-SKILL.1 | Skills and tools, grouped (for example Data, Design, Clinical, Languages) | facts: `skills[].label`, `items`, `text`; profile: `09-skills.md` |
| Q-SKILL.2 | For each skill, the job, project or certificate that proves it | facts: `skills[].evidence` |
| Q-SKILL.3 | How you use AI tools at work, in one or two sentences | answers: Miscellaneous, AI tool use |
| Q-SKILL.4 | Interests you are happy to show where a country expects them | facts: `interests.text` |
| Q-SKILL.5 | Words that must never appear (skills you do not have, levels you have not reached, claims you cannot prove) | facts: `banned.never_appears`, `banned.true_but_risky`, `banned.never_about_self`; profile: `14-banned.md` |

## Q-LANG. Languages

| Id | Question | Goes to |
|---|---|---|
| Q-LANG.1 | Each language, your CEFR level (A1 to C2), native or not | facts: `languages[].language`, `cefr`, `native`; profile: `11-languages.md`; form: 7 Languages |
| Q-LANG.2 | Certificate and year, if any | facts: `languages[].certificate` **(proof)** |
| Q-LANG.3 | How it should be written on a CV | facts: `languages[].as_written` |

## Q-STYLE. How your documents look and sound

| Id | Question | Goes to |
|---|---|---|
| Q-STYLE.1 | Default CV length in pages | config: `style.cv_pages` (a country rule can override it; the stricter wins) |
| Q-STYLE.2 | Most words in a cover letter | config: `style.letter_words_max` |
| Q-STYLE.3 | Keep long dashes out of everything | config: `style.no_em_dashes` |
| Q-STYLE.4 | Link colour | config: `style.link_colour` |
| Q-STYLE.5 | A short summary of you in at most 75 words, or none | facts: `summary.text` |
| Q-STYLE.6 | Three things you have written yourself (emails, letters), so drafts sound like you | profile: `12-assessments.md` under Voice samples |

## Q-GATE. What Ledge may do alone

| Id | Question | Goes to |
|---|---|---|
| Q-GATE.1 | Start in park mode (fill, stop before Submit)? Always yes at the start | config: `submit_mode` = `"park"`. Only you change it later, by hand. |
| Q-GATE.2 | How many supervised submits before Ledge may submit alone | config: `supervised_ramp.required_supervised_submits` (1 or more, start value 10) |
| Q-GATE.3 | Confirm: no account creation, no passwords, no CAPTCHA solving, no payment details, no email to anyone but you | read back only; these are fixed guards and cannot be turned off |
| Q-GATE.4 | Consent boxes on forms (privacy policy, talent pool, marketing) | answers: Miscellaneous, Consent, data processing, privacy policy; Marketing and talent-pool opt-ins |
| Q-GATE.5 | How did you hear about us: the default answer | answers: Miscellaneous, How did you hear about us |
| Q-GATE.6 | Attestation questions (criminal record, background check): your own answer, or "ask me each time" | form: 10 Miscellaneous form questions. Ledge fills only mechanical fields on attestation forms. |

## Q-SCHED. When Ledge works

| Id | Question | Goes to |
|---|---|---|
| Q-SCHED.1 | Your time zone | config: `schedule.timezone` |
| Q-SCHED.2 | Keep the start times, or change any | config: `schedule.apply_batch`, `daily_hunt`, `evening_inbox`, `nightly_checks`, `monday_deep`, `monthly_contradiction`, `posting_watch`, `atlas_weekly_norms` |
| Q-SCHED.3 | Gmail label and search for the evening inbox run | config: `gmail.label`, `gmail.sweep_query` |
| Q-SCHED.4 | Job titles to skip in the board sweep, and the oldest posting worth reading, in days | config: `sweep.title_exclude` (a list, start value empty), `sweep.posted_max_days` (start value 30) |
| COMPANIES | Careers pages of the companies you want most (one URL per line in the form, a list in ledge-answers.json) | each one run through `python3 07_OPS/ats_sweep.py add <url>`: a found feed goes to `06_RESEARCH/boards/ATS-SLUGS.tsv`, no feed to `06_RESEARCH/boards/CAREERS-PAGES.tsv` |

## Q-MODEL. Which Claude model does what

| Id | Question | Goes to |
|---|---|---|
| Q-MODEL.1 | Which Claude model for heavy, medium and mechanical work (start values are fine for most people) | config: `models.heavy`, `models.medium`, `models.mechanical` |

## Q-OWN. Your own rulings (asked by the `ledge-onboard` skill)

| Id | Question | Goes to |
|---|---|---|
| Q-OWN.1 | A current CV or a LinkedIn PDF to start from? | file in `03_SOURCES/`; used only to propose answers you confirm, never proof of itself |
| Q-OWN.2 | Why this search, and why now, in a sentence or two | `00_ME/OWNER-STYLE.md` section 6 |
| Q-OWN.3 | Your 5-year goal, per track, in your own words | config: `goals.five_year` (a string, or `{"<track id>": "...", "default": "..."}`; `letter.py` prints it word for word in the goal paragraph), and `00_ME/OWNER-STYLE.md` section 3 |
| Q-OWN.4 | Things you always want, or never want, on your CV | `00_ME/OWNER-STYLE.md` section 1 |
| Q-OWN.5 | Things you always want, or never want, in a cover letter | `00_ME/OWNER-STYLE.md` section 2 |
| Q-OWN.6 | True lines that only fit some kinds of role, and where they must never go | `00_ME/OWNER-STYLE.md` section 4 |
| Q-OWN.7 | Which transcripts and certificates go out, in what order, and anything never to upload | `00_ME/OWNER-STYLE.md` section 5 |
| Q-OWN.8 | How to work with you: what to push back on, what you want first in every report, what never to do | `00_ME/OWNER-STYLE.md` section 6 |
| Q-OWN.9 | Days and times you prefer for interviews | `00_ME/OWNER-STYLE.md` section 6 |
| Q-OWN.10 | Dates you are not available, each with its source | `00_ME/OWNER-STYLE.md` section 6 |

---

## Form questions with no onboarding id

Some form questions only make sense per posting: a free-text "why us", "anything else", "anything not
listed above", a cover letter field. They are written fresh for each application from `facts.json`,
never stored as a standing answer. Logins are never stored: Ledge does not create accounts or type
passwords; a form behind a login is parked for you.
