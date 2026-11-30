# FORM-FACTS. Every fact a form asks for, in form-field order.

> **A TEMPLATE UNTIL ONBOARDING FILLS IT.** Onboarding writes each block from the question ids
> named in brackets (`01_PROFILE/FIELD-IDS.md`). Every value here is a COPY, for pasting fast; the
> source of truth is `01_PROFILE/facts.json` and the profile file named. If the two ever disagree,
> `facts.json` wins and this file is fixed.
>
> **The examples below are EXAMPLE values for an invented person, Jane Doe. They are not facts.**
> Replace each one; delete an EXAMPLE line you do not need. A field still showing EXAMPLE or `{{...}}`
> is empty: never paste it into a form. Leave it, park the field, and add it to section 12.
>
> This file is private. It holds your identity and contact data. It never goes in a zip you share.

How to use it: HANDS pastes from here, top to bottom, in the order most application systems ask.
One line per field: `Field label: value`. Dates `YYYY-MM-DD` unless a form wants another format; the
country norms file (`02_ENGINE/country_norms/<CC>.json`) says which date format a country expects.

---

## 1. IDENTITY AND CONTACT [Q-ID.1 to Q-ID.17]

- First name: {{FIRST_NAME}}  (EXAMPLE: Jane)
- Last name: {{LAST_NAME}}  (EXAMPLE: Doe)
- Full legal name (as on passport): {{FULL_LEGAL_NAME}}  (proof)
- Preferred name: {{PREFERRED_NAME}}
- Email: {{OWN_EMAIL}}  (EXAMPLE: jane.doe@example.com)
- Phone, with country code: {{PHONE}}  (EXAMPLE: +49 30 0000 0000)
- LinkedIn: {{LINKEDIN_URL}}  (EXAMPLE: https://www.linkedin.com/in/jane-doe-example)
- GitHub / portfolio / website: {{LINKS}}
- Address line 1: {{ADDRESS_LINE_1}}  (EXAMPLE: Example Street 1)
- Address line 2: {{ADDRESS_LINE_2}}
- Postcode: {{POSTCODE}}
- City: {{CITY}}
- District / region / state: {{REGION}}
- Country: {{COUNTRY}}
- Date of birth (only where the form or the country asks): {{DATE_OF_BIRTH}}  (proof)
- Nationality: {{NATIONALITIES}}  (proof)
- Driving licence: {{DRIVING_LICENCE}}
- Willing to relocate: {{RELOCATION}}

## 2. DIVERSITY, EQUALITY AND IDENTITY [Q-ID.18, Q-ID.19]

Your own answers, given once in onboarding. "Prefer not to say" is a full answer. Never on a CV.

- Gender: {{ANSWER}}
- Gender identity: {{ANSWER}}
- Sexual orientation: {{ANSWER}}
- Ethnicity: {{ANSWER}}
- Religion: {{ANSWER}}
- Disability: {{ANSWER}}
- Veteran status: {{ANSWER}}
- Pronouns: {{ANSWER}}
- Reasonable adjustment at interview: {{ANSWER}}

## 3. WORK AUTHORISATION AND VISA [Q-AUTH.1 to Q-AUTH.6]

One block per target country. Paste `form_answer` word for word; never reword it to sound better.
Source: `01_PROFILE/02-authorisation.md` and its documents in `03_SOURCES/`.

### {{CC}} (EXAMPLE: DE)
- Status: {{STATUS}}  (EXAMPLE: needs a work permit)
- Right to work here now: {{YES_NO}}
- Needs sponsorship now / later: {{YES_NO}} / {{YES_NO}}
- Document and end date: {{DOCUMENT}}, until {{VALID_UNTIL}}  (proof)
- Hours cap per week: {{HOURS_CAP}}
- Form answer: {{FORM_ANSWER}}

## 4. AVAILABILITY AND DATES [Q-AUTH.7 to Q-AUTH.13]

- Earliest start date: {{EARLIEST_START}}  (for a form that forces a calendar date)
- Notice period: {{NOTICE_PERIOD}}
- Hours per week / which days: {{HOURS}} / {{DAYS}}
- End of studies (if studying): {{END_OF_STUDIES}}
- Currently enrolled: {{YES_NO}}
- Mandatory internship: {{YES_NO}}
- Shortest and longest stay (internship, working student, part-time), months: {{MIN}} to {{MAX}}
- Another job now: {{YES_NO}}

## 5. EDUCATION [Q-EDU.1 to Q-EDU.7]. Most recent first, the order every application system wants.

### 5.1 {{SCHOOL}}  (EXAMPLE: Example University, Example City)
- Degree and field: {{DEGREE}}, {{FIELD}}
- City, country: {{CITY}}, {{COUNTRY}}
- Start / end (or expected end): {{START}} / {{END}}
- Grade exactly as written, and its scale: {{GRADE}} ({{SCALE}})  (proof)
- Thesis or major project: {{THESIS}}

(Copy the block for each school.)

## 6. EMPLOYMENT HISTORY [Q-EXP.1 to Q-EXP.7]. Paste from here; the detail is in `01_PROFILE/05-experience.md`.

### 6.1 {{EMPLOYER}}  (EXAMPLE: Example GmbH, software for logistics, Example City)
- Job title as on the contract: {{ROLE}}  (proof)
- Contract type: {{EMPLOYMENT_TYPE}}
- Start / end: {{START}} / {{END_OR_CURRENT}}
- City, country: {{CITY}}, {{COUNTRY}}
- Description (for a free-text box, verified lines only): {{DESCRIPTION}}
- Reason for leaving (only if a form asks): {{REASON}}

(Copy the block for each job.)

## 7. LANGUAGES [Q-LANG.1 to Q-LANG.3]

Write the level exactly as in `facts.json`. Never round a level up.

- {{LANGUAGE}}: {{CEFR}} {{NATIVE}}, certificate: {{CERTIFICATE_OR_NONE}}  (EXAMPLE: English: C1, certificate: none)

## 8. SKILLS, CERTIFICATIONS AND TESTS [Q-SKILL.1, Q-EDU.8]

- Skills (only ones with evidence in `facts.json`): {{SKILLS}}
- Certificate: {{NAME}}, {{ISSUER}}, {{DATE}}, id {{ID}}  (proof)

## 9. PAY [Q-SAL.1 to Q-SAL.6]

Numbers come from `ledge.config.json` `salary`. Never type a number below the floor.

- Expected pay, main market: {{TARGET}} {{CURRENCY}} gross per {{PERIOD}}
- Published band: ask near the top
- No band, one number wanted: {{RULE}}
- Current pay (only where legal to ask and you agreed): {{ANSWER_OR_DECLINE}}

## 10. MISCELLANEOUS FORM QUESTIONS [Q-GATE.4 to Q-GATE.6, Q-SKILL.3]

- How did you hear about us (default): {{DEFAULT}}
- Consent to data processing / privacy policy: {{ANSWER}}
- Talent pool and marketing opt-ins: {{ANSWER}}
- Criminal record / background check: {{ANSWER_OR_ASK_EACH_TIME}}
- How you use AI tools at work: {{ANSWER}}
- References: {{ANSWER}}

## 11. DOCUMENTS AND UPLOADS

What goes in each upload slot. File naming and the sha256 check: `00_ME/RULES.md`, CV and letter rules.

- CV: the tailored PDF for this posting, from `05_OUTPUT/`
- Cover letter: only where the form has a field for one
- Transcripts / certificates: the order and selection in `00_ME/OWNER-STYLE.md`
- Photo: only where the country norms expect one (`01_PROFILE/photo/`)

## 12. THE OPEN FIELDS. Everything with no sourced answer, in one place.

A field a form asked for that this file cannot answer yet. Park the field, ask the owner once,
then move the answer to its section above and to `facts.json`.

| Field | Seen on (company, date) | Asked | Answer |
|---|---|---|---|
