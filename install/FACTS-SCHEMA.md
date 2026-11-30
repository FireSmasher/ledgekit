# FACTS. The machine copy of who you are, for the CV and letter engine

`Ledge/01_PROFILE/facts.json` holds every fact the engine may put on a CV, a cover letter, a form or an
interview dossier. `Ledge/01_PROFILE/facts.example.json` is the same file for an invented person,
Jane Doe. Onboarding writes yours; the question ids that fill each key are in `01_PROFILE/FIELD-IDS.md`.

## The three rules

1. **Facts never change to fit a job.** Tailoring chooses which lines to show and in what order. It
   never writes a new line, a new number or a new word into a line. A tailored CV may only hold lines
   whose `id` is in this file.
2. **Every line carries `source` and `verified`.** `source` is a path inside the Ledge folder (a
   document in `03_SOURCES/`, or a section of a `01_PROFILE/*.md` file, written `file.md#section`).
   `verified` is `true` only when you, the owner, have checked the line against that source.
   **The engine refuses any line with `verified: false` or an empty `source`.** `source_check` and
   `cv_gate` both fail the build.
3. **Unknown stays empty.** An empty string or `null` means "not known". The engine never guesses one.
   If a country norm says a field is `expected` and facts leave it empty, the build stops and asks you.
   Keys that do not fit you stay empty: no studies means an empty `end_of_studies` and `education`
   entries with `status: "completed"`; no permit question means a `work_authorisation` item with
   `status: "citizen"`. The file works the same for a student and for someone 20 years into a career.

## Formats

- Dates in facts are `YYYY-MM` (or `YYYY-MM-DD` for days). The engine prints them in the country's
  `date_format`, so one fact works in every country.
- Countries are ISO 3166-1 two-letter codes. Languages use CEFR levels A1 to C2.
- Text has no long dashes. Use a comma, a colon or a full stop.

## The line object (every bullet)

| Key | What it is |
|---|---|
| `id` | Stable and unique, `<entry id>.<n>`, for example `exp.example-gmbh.1`. Never reuse or renumber: tailoring plans and logs point to it. |
| `text` | The line as it may appear. One claim, plain words, a number where you have one. |
| `tags` | Words the matcher uses to rank the line against a posting: skills, tools, kinds of work. |
| `numbers` | Every number in `text`, copied. `source_check` checks each against the source. |
| `source` | Where the proof is. Required. |
| `verified` | `true` after you checked it. Required. |
| `verified_on` | The date you checked it. |
| `note` | Optional. Why a line is held back, or how it may be used. |

## Top-level keys

| Key | What it holds | Used by |
|---|---|---|
| `schema_version`, `updated` | `1`, and the date you last changed the file | all |
| `identity` | names (`full_legal_name`, `first_name`, `last_name`, `cv_name`, `preferred_name`, `pronouns`), `date_of_birth`, `place_of_birth`, `nationalities` (list of codes), `marital_status`, `gender`, `photo` (`path`, `taken`), `contact` (`email`, `phone`, `linkedin`, `github`, `website`), `address` (`street`, `postcode`, `city`, `region`, `country`, `country_code`), `relocation`, `driving_licence` | CV header, letter header, forms. Which of these reach a CV is decided by the country norms file, never by the agent. |
| `work_authorisation` | one item per country: `country`, `status`, `document`, `valid_until`, `hours_cap_per_week`, `needs_sponsorship`, `cv_line`, `form_answer`, source and flag | CV permit line, every visa question on a form. You own these facts yourself; keep the permit or passport in `03_SOURCES/`. |
| `availability` | `earliest_start`, `notice_period`, `hours_per_week`, `end_of_studies`, `min_commitment_months` and `max_commitment_months` (for working-student, part-time or internship roles; `null` means no limit), and `lines` (availability sentences keyed by track `kind`, such as `full-time`, `part-time`, `working-student`, plus `default`) | CV availability line, start-date and duration questions. The engine uses the line for the posting's track kind, else `default`. |
| `summary` | `text` (75 words at most, a hard fail above), `max_words` | CV profile block where the country norm allows one |
| `experience` | entries: `id`, `org`, `org_descriptor` (a few words on what the company does), `place`, `role`, `employment_type`, `start`, `end`, `current`, `bullets` (line objects) | CV, letter, dossier answer outlines, employment-history forms |
| `education` | entries: `id`, `org`, `place`, `degree`, `field`, `start`, `end`, `status` (`completed` or `expected`), `grade` (`value`, `scale`, `as_written`, `rank`, `conversions`), `thesis`, `bullets` | CV, education forms. A grade conversion is printed only when `issued_by` names an official body. |
| `projects` | entries like experience, plus `url` | CV projects block, dossier evidence cards |
| `leadership` | entries like experience (societies, volunteering, sport captaincy) | CV, dossier |
| `certifications` | `id`, `name`, `issuer`, `date`, `credential_id`, `url`, source and flag | CV, certification forms |
| `skills` | groups: `id`, `label`, `items` (single skills), `text` (the line as printed), `evidence` (ids of lines that prove it), source and flag | CV skills lines, skill tick boxes on forms. A skill with no evidence is not printed. |
| `languages` | `language`, `cefr`, `native`, `certificate`, `as_written`, source and flag | CV, language questions, track `language_bars` |
| `interests` | `text` | CV, only where the norm allows hobbies |
| `references` | `name`, `role`, `org`, `email`, `phone`, `relationship`, `consent_given`, `consent_on` | Only where the norm says `name_referees`, and only with consent |
| `links` | `label`, `url`, `show_on_cv` | clickable links on CV and letter |
| `signature` | `image_path`, `place_for_dating` | only where the norm says a signed and dated CV is expected |
| `banned` | `never_appears` (words a build fails on), `true_but_risky` (`phrase`, `say_instead`, `why`), `never_about_self` | cv_gate, letter checks, voice check, dossier |

## How the engine reads it (for script writers)

- Load it with `ledgecfg.facts()`. It raises a loud error when the file is missing; there is no
  fallback to the example, so a real CV is never built from Jane Doe.
- A tailoring plan names line ids only: `{"experience": [{"id": "exp.example-gmbh", "bullets": ["exp.example-gmbh.1"]}]}`.
  The renderer looks each id up here and refuses an id it cannot find or that is not verified.
- Everything shown on a CV for one posting = facts, filtered by the country norms for the posting's
  country, ordered by the norms' `section_order`, trimmed to the norms' page limit.
