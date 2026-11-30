# Country norms: how Ledge picks the CV rules for each posting

**What this is.** A CV that is right in one country can be quietly thrown away in another. A photo
helps in a few places and gets a CV set aside in others. A US resume is one Letter page; a UK CV is two
A4 sides. Ledge never guesses these. Every CV and letter is built for the country of the posting.

The rules live in two places, and they say the same thing:

| File | Who reads it | What it holds |
|---|---|---|
| `02_ENGINE/country_norms/<CC>.json` | the engine and `cv_gate` | the machine rules, one field per rule (schema: `02_ENGINE/country_norms/_schema.json`, explained in `install/COUNTRY-NORMS-SCHEMA.md`) |
| `10_PLAYBOOKS/country-norms/<cc>.md` | the owner and the agents | the same rules in plain words, with the sources and the dates they were read |

**If the two ever disagree, the JSON wins**, because that is what the gate checks. ATLAS then fixes the
page in the same edit.

## Countries on file

| Code | Country | JSON | Page | Status |
|---|---|---|---|---|
| GB | United Kingdom (postings often say UK; Ledge maps UK to GB) | `GB.json` | `country-norms/gb.md` | partial |
| US | United States | `US.json` | `country-norms/us.md` | partial |
| NL | Netherlands | `NL.json` | `country-norms/nl.md` | partial |
| SG | Singapore | `SG.json` | `country-norms/sg.md` | partial |
| HK | Hong Kong | `HK.json` | `country-norms/hk.md` | partial |
| any other | the generic fallback | `GENERIC.json` | `country-norms/generic.md` | partial, always flagged |

Other country files may sit in the same folder (other parts of the kit add them). The list of files in
`02_ENGINE/country_norms/` is the true list; this table can lag behind it.

`partial` means some fields still have no dated source. Each JSON names them in `unverified`. A partial
file is used, and the build log shows which rules are not yet backed. `stub` means not researched at all,
and every CV for that country fails until ATLAS fills it in.

## How the country is picked, every time

1. **Read the country from the posting.** The job location decides it, not the company's head office
   and not where the owner lives. A remote role open to one country uses that country. A remote role
   open "anywhere" uses the country of the hiring company's office named in the posting, and the
   brief says so.
2. **Turn it into a two-letter code** (ISO 3166-1): `GB`, `US`, `NL`, `SG`, `HK`. `07_OPS/ledgecfg.py`
   maps `UK` to `GB` and refuses anything that is not two letters.
3. **Load the file** with `ledgecfg.country_norms(cc)`. It checks every required field is there, that
   the code matches the file name, and warns when the file is older than `review_after_days`.
4. **Apply the variant** if one matches. Example: a Dutch CV for a Dutch posting uses the `nl` variant.
   Variants are keyed on the CV language, the employer type or the seniority.
5. **Pick the stricter rule** where the owner's own style and the country disagree: for example the
   page limit is the smaller of `length.max_pages` and `style.cv_pages` in the config, and the letter
   limit is the smaller of `cover_letter.words_max` and `style.letter_words_max`.
6. **Build, then gate.** `cv_gate` checks the built CV against the norms and fails it on any break (see
   below). A failed CV is never sent.

### No file for the country: the generic fallback

If there is no `<CC>.json`, the engine uses `GENERIC.json` and **flags the build: "norms unknown,
ATLAS to research"**. The flag goes in the build log, in the daily brief and on the application row,
so the owner sees it. The fallback picks, on every split rule, the version that cannot hurt: no photo,
no date of birth, no marital status or gender, nationality only next to a work permit fact, two pages
at most (one early in a career), A4, a short letter. ATLAS writes the real file for that country
before the next weekly refresh, and the next build for that country uses it.

The fallback is a safety net, not research. Some countries expect what it leaves out (a photo in parts
of the Gulf, a signed and dated CV in some of Europe), and a Letter-paper country needs Letter.
`generic.md` lists these traps.

## What the gate checks (a CV that breaks its norms is caught)

| Norm field | The check |
|---|---|
| `photo`, `date_of_birth`, `marital_status`, `gender`, `summary`, `hobbies` | `never` or `omit`: FAIL if it is on the CV. `expected`: FAIL if missing. |
| `length` | FAIL if over the page limit (early-career limit for students and new graduates). |
| `paper` | FAIL on the wrong paper size (A4 or Letter). |
| `cv_language.expected` | FAIL if the CV is not in an allowed language. |
| `nationality_line` | `with_permit_only`: FAIL on a nationality with no permit fact beside it. |
| `address_detail` | `city_country`: FAIL if a street address is printed. |
| `date_format` | every date printed this way. |
| `section_order` | FAIL if the sections come in a different order (education first for early career where `education_first_early_career` is true). |
| `references` | `omit` or `on_request`: FAIL on named referees. |
| `salary.on_cv` | `false`: FAIL on a pay figure on the CV. |
| `cover_letter.words_max` | FAIL if the letter is longer. |
| `europass` | `avoid`: FAIL on a Europass layout. |
| `layout` | FAIL on two columns, too-small type, the wrong file type or a file over the size limit. |

Each check reads only the norm fields above, so a CV with one broken rule fails for that rule alone.
Every country file must also load with `ledgecfg.country_norms()` with no error.

## Weekly refresh by ATLAS

ATLAS (the research agent, `skills/atlas`) runs once a week, on the Monday deep run in the config
schedule (`schedule.monday_deep`), and on demand when a posting arrives from a country with no file.

Each week ATLAS:

1. Opens every file whose `last_reviewed` is older than `review_after_days` (start value 7).
2. Re-checks the `changing` and `contested` entries first; these are the rules most likely to have moved.
3. Re-reads each source in `sources`. If a page moved or changed, it finds the new page and updates the
   quote and the date. A source it cannot read again keeps its old date and is noted in the brief.
4. Tries to back each field listed in `unverified`. A field with a new dated source leaves that list.
   When the list is empty and every field has a source, `status` becomes `verified`.
5. Writes a new country file for every posting country that used the generic fallback this week.
6. Updates `last_reviewed`, writes the same changes into the matching page in `country-norms/`, and runs
   `ledgecfg.country_norms(cc)` on each changed file. It must load with no error.

Source order ATLAS follows: the country's public employment service or the EU's EURES, then equality,
labour or privacy authorities (for what must stay off a CV), then university careers services in that
country, then large recruiters. Never an encyclopedia page. Never a CV-builder site: they copy each other
and still repeat rules national bodies have dropped. Every rule quotes the line that backs it.

## Rules no country file can change

1. One column, always. Parsers read two columns as one jumbled line.
2. No hidden text and no keyword lists in the PDF title, author, subject or keyword fields.
3. Nationality only next to a work permit fact, never alone.
4. No long dashes anywhere.
5. Grades are the real grade with its scale and which end is best. Never an invented equivalence.
6. The owner's own `01_PROFILE/facts.json` decides what is true. Norms decide only what is shown and how.
7. Where good sources disagree, Ledge follows the version that cannot hurt. Leaving a photo out where
   some expect one is at worst a little unusual; adding one where it is unwelcome is the hard error.

## The five format mistakes most likely to cause a silent rejection

1. **A two-column CV, anywhere.** The parser mixes the columns and the dates. The owner never finds out.
2. **A missing document the country expects**, most often the cover letter (much of Europe), or a
   separate answer to listed selection criteria (some markets).
3. **The wrong language.** A Dutch posting answered in English when English was not invited.
4. **A bare grade with no scale.** The same number is excellent on one scale and a near-fail on another.
5. **Personal data that is unwelcome or unlawful to use there**: a photo, date of birth, marital status
   or gender on a US, UK or Singapore application.
