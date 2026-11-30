# Country guides (06_RESEARCH/worldwide)

One guide per country where Ledge can apply. Each one is general: it fits an applicant of any nationality, field and
level. None of them holds anything about you. Your own status (citizen, permit, need for sponsorship) lives in
`01_PROFILE/02-authorisation.md` and `01_PROFILE/facts.json` (`work_authorisation`, one item per country). You own those
facts yourself, with sources.

## The 11 guides

| File | Country | Norms file the engine reads | Notes |
|---|---|---|---|
| `AU.md` | Australia | `02_ENGINE/country_norms/AU.json` | |
| `CA.md` | Canada | `02_ENGINE/country_norms/CA.json` | |
| `CN.md` | China (mainland) | `02_ENGINE/country_norms/CN.json` | |
| `DE.md` | Germany | `02_ENGINE/country_norms/DE.json` | |
| `FR.md` | France | `02_ENGINE/country_norms/FR.json` | |
| `HK.md` | Hong Kong | `02_ENGINE/country_norms/HK.json` | |
| `IE.md` | Ireland | `02_ENGINE/country_norms/IE.json` | |
| `NL.md` | Netherlands | `02_ENGINE/country_norms/NL.json` | Salary floors change every 1 January. |
| `SG.md` | Singapore | `02_ENGINE/country_norms/SG.json` | |
| `UK.md` | United Kingdom | `02_ENGINE/country_norms/GB.json` | Postings say UK; the ISO code is GB. Ledge maps UK to GB. |
| `US.md` | United States | `02_ENGINE/country_norms/US.json` | H-1B rules move often; review monthly. |

Other files here:
- `ATS-SLUGS-WORLDWIDE.tsv`: public company job boards (Greenhouse, Lever, Ashby) found for these countries, with the
  countries each one posts in (`cc`). Public data, no account needed. Add your own rows in the same 5 columns.
- `APPLY-QUEUE.md`: postings abroad waiting to be built and filled. Empty on a fresh install.

## What a guide holds

Each guide has the same parts, so an agent knows where to look:
- **CV and application norms**, with a FORGE checklist: document name, length, paper size, photo, date of birth, permit
  line, section order, grades, cover letter habit, references, salary line, language.
- **Work permit routes**: the public routes for that country, quoted from the government source, with the date read.
- **Boards and ATS habits**: where jobs are posted and which application systems need an account.
- **Form answers**: which fact in `facts.json` answers which form question. Never the answer itself.
- **Posting phrases**: what kills a posting for you and what only flags it.
- **Sources**, numbered, each with the date it was read. A line with no source is a gap and says so.

## How a track picks its countries

1. In `00_ME/ledge.config.json`, each item in `tracks` has a `countries` list of two-letter codes, EXAMPLE
   `"countries": ["NL", "DE"]`. Onboarding writes it. Change it whenever you want.
2. SCOUT sweeps the boards for those countries only: the board list in each guide, plus every row of
   `ATS-SLUGS-WORLDWIDE.tsv` whose `cc` column holds one of the codes. `UK` and `GB` count as the same country.
3. SCOUT screens each posting against that country's posting phrases, the track's `kill_rules` and `language_bars`, and
   your `work_authorisation` item for that country. Survivors go to `APPLY-QUEUE.md`.
4. FORGE builds the CV and letter with the country's FORGE checklist, and `02_ENGINE/country_norms/<CC>.json`. cv_gate
   fails any CV that breaks that country's norms. No norms file for the country means no CV: the engine stops loudly.
5. HANDS fills the form from `facts.json`, using the guide's form answer table to pick the right fact.

## A country with no guide yet

Add the code to a track. Before any CV can be built there, ask ATLAS to write `<CC>.md` in the same parts as the guides
above and `02_ENGINE/country_norms/<CC>.json` (rules in `install/COUNTRY-NORMS-SCHEMA.md`). Sources must be official
(government, the public employment service, a university career service), each with the date read.

## Keeping them fresh

ATLAS refreshes norms weekly and re-reads each guide's permit sources monthly, sooner where a guide says "Review by".
Permit rules, fees and salary floors change often. A guide is a starting point, never legal advice: check your own case
with the official source before you rely on it, and write what you found into `02-authorisation.md`.
