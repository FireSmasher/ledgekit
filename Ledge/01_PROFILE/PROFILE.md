# PROFILE. The source of truth about {{OWNER}}

This folder is the only place Ledge learns who the owner is. Every CV, cover letter, form answer
and interview dossier is built from it. Onboarding fills it in from the questions in `FIELD-IDS.md`;
the owner keeps it right from then on.

> **THE ONE RULE.** Nothing appears in any CV, letter or application that is not in these files and
> marked VERIFIED. Tailoring changes emphasis and selection, never content. No invented numbers.
> No long dashes anywhere.

> **NEVER RE-DERIVE A VERIFIED FACT FROM A RAW DOCUMENT.** A flattened PDF can make an unticked
> checkbox read like a ticked one, or a table column slide into the wrong row. If a document seems to
> contradict these files, render the page as an image and look before saying a word, then log it in
> `CONFLICTS.md` and ask the owner. A verified fact changes only when the owner says so.

## Two copies of every fact, kept in step

| Copy | Who reads it | What it holds |
|---|---|---|
| `facts.json` | the CV and letter engine, `cv_gate`, `source_check`, the voice check | the fact itself, with `source`, `verified` and `verified_on` (shape: `facts.example.json`, explained in `install/FACTS-SCHEMA.md`) |
| the numbered `.md` files below | the owner and every agent that needs context | the same fact, the proof, the story behind it and how it may be said |

Change both in the same edit. If they ever disagree, nothing ships with that fact until the owner rules,
and the disagreement goes in `CONFLICTS.md`.

Every field in these files carries the id of the onboarding question that fills it (for example
`Q-ID.1`). If a field is empty, an agent asks the owner that exact question once, writes the answer
here and in `facts.json`, and never asks again.

---

## READ THIS MUCH, AND NO MORE

Never read this folder end to end. Read the ONE file the task needs.

| You are doing | Read |
|---|---|
| Filling any form | `00_ME/FORM-FACTS.md` first (one flat sheet in form order). Then `ANSWER BANK.md` if a field is missing or looks stale. `ANSWER BANK.md` wins any disagreement. |
| Anything at all, before it goes out | `14-banned.md`. Every time. |
| Writing an education block | `03-education.md` |
| Writing experience bullets | `05-experience.md`, then `06-project-evidence.md` |
| A role where audience, portfolio or publications count | `10-public-work.md` |
| A skills or tools line | `09-skills.md`, then `14-banned.md` |
| A languages line | `11-languages.md` |
| Right to work, permit, start date | `02-authorisation.md` |
| Interview or pay prep | `12-assessments.md`, `06-project-evidence.md` |
| Wondering if something is settled | `13-open-items.md`, then `CONFLICTS.md` |
| Application counts, rates, speed | `04_RECORD/FUNNEL.md`. Never count by hand. |
| Screening a posting | `10_PLAYBOOKS/screening.md` |
| An interview | `10_PLAYBOOKS/interview-prep.md` |
| Pay, an offer, a band | `10_PLAYBOOKS/salary.md`, plus `ANSWER BANK.md` Pay |
| Writing to a named person | `10_PLAYBOOKS/outreach.md` and `10_PLAYBOOKS/human-voice.md` |
| A posting in another country | `02_ENGINE/country_norms/<CC>.json` and `10_PLAYBOOKS/country-norms.md` |
| An application form behaving oddly | `10_PLAYBOOKS/ats-mechanics.md` |

The index points outside this folder on purpose: a pay question answered from the Answer Bank alone
gets the number and misses the method in the salary playbook.

---

## THE THIRTY SECOND VERSION

Written by the owner, in plain words. Agents read this when they need the gist and nothing more.

| Field | Value | Id |
|---|---|---|
| The job wanted, where, and by when | {{FILL}} | `Q-GOAL.1` |
| Summary of the owner, at most 75 words | {{FILL}} | `Q-STYLE.5` |

## THE TRACKS

The kinds of search (full time, internship, part time and so on) live in `00_ME/ledge.config.json`
under `tracks`, and nowhere else, so they cannot drift. Questions `Q-TRACK.1` to `Q-TRACK.6` fill them.

---

## FILE MAP

| File | Holds | Filled by |
|---|---|---|
| `ANSWER BANK.md` | Every standing answer a form asks for. Grows every time the owner answers something new. | `Q-ID`, `Q-AUTH`, `Q-SAL`, `Q-GATE` |
| `01-identity.md` | Name, contacts, address, links, photo, relocation | `Q-ID.1` to `Q-ID.17`, `Q-ID.20`, `Q-COUNTRY.1` |
| `02-authorisation.md` | Right to work per country, permits, hour limits, every start date | `Q-AUTH.1` to `Q-AUTH.13` |
| `03-education.md` | Every school, degree, grade exactly as written, official conversions | `Q-EDU.1` to `Q-EDU.7` |
| `04-certifications.md` | Certificates and tests | `Q-EDU.8` |
| `05-experience.md` | Every job, title as on the contract, bullets with proof, the summary | `Q-EXP.1` to `Q-EXP.7`, `Q-STYLE.5` |
| `06-project-evidence.md` | What the owner personally did on each project. Often the strongest material in the system. | `Q-PROJ.1` |
| `07-ventures.md` | Anything founded or run on the side | `Q-PROJ.2` |
| `08-leadership.md` | Societies, volunteering, captaincy, references | `Q-PROJ.3`, `Q-EXP.7` |
| `09-skills.md` | Skills safe to claim, each with its proof, and interests | `Q-SKILL.1`, `Q-SKILL.2`, `Q-SKILL.4` |
| `10-public-work.md` | Portfolio, publications, audience numbers, and the approved way to say each number | `Q-PROJ.4` |
| `11-languages.md` | Every language at an honest level | `Q-LANG.1` to `Q-LANG.3` |
| `12-assessments.md` | Personality or strengths tests for interview prep, and voice samples | `Q-PROJ.5`, `Q-STYLE.6` |
| `13-open-items.md` | What is still unproven, and what would prove it | `Q-EXP.6` and every line with `verified: false` |
| `14-banned.md` | The single ban list. Machine checked on every build. | `Q-SKILL.5` |
| `CONFLICTS.md` | Places where two sources disagree, what was fixed, and what needs the owner | written by agents |
| `FIELD-IDS.md` | Every onboarding question and where its answer goes | fixed |
| `facts.json` | The machine copy of every fact (start from `facts.example.json`) | onboarding |
| `photo/` | Headshot files, only used where the country norms expect a photo | `Q-ID.15` |
| `_archive/` | Old versions and folded sections. Nothing is deleted. | agents |

## Status words used in every file

| Status | Meaning |
|---|---|
| VERIFIED | A proof is named in the Source column: a file in `03_SOURCES/`, or, for things only the owner can know (a preference, a consent), the owner's own dated statement. |
| UNVERIFIED | Not yet proven. Never printed on a CV, letter or form. Listed in `13-open-items.md`. |
| OWNER RULING | The owner decided how a true fact is said. Keep the date. |
| SUPERSEDED | Replaced. Kept for the record with the date it stopped being true; never used. |
