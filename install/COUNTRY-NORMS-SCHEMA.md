# COUNTRY NORMS. One file per country, read for every CV that goes abroad

**Why this exists.** Most silent rejections abroad come from format, not fit: a photo where photos are
harmful, no photo where one is expected, a date of birth in a country that bans age screening, three
pages where one is the habit, a US Letter page in an A4 country. Ledge stops these with one rule:

> **Every CV and letter is built for the posting's country.** The engine reads
> `Ledge/02_ENGINE/country_norms/<CC>.json` for that country, every time. `cv_gate` fails a CV that
> breaks a rule in it. **If the file is missing, nothing is built for that posting** until ATLAS writes it.

`<CC>` is the two-letter ISO 3166-1 code in capitals: `DE`, `FR`, `GB` (not UK), `US`, `IN`, `BR`, `JP`.
`07_OPS/ledgecfg.py` maps `UK` to `GB` for you and refuses anything that is not two letters.

The machine schema is `Ledge/02_ENGINE/country_norms/_schema.json` (JSON Schema 2020-12).
`ledgecfg.country_norms(cc)` loads the file, checks every required field is there and that
`country_code` matches the file name, and warns when `last_reviewed` is older than `review_after_days`.

## Who writes and refreshes it

- **ATLAS** (the research agent) writes a new country file the first time a posting there enters the
  queue, and refreshes every file once a week (`review_after_days`, start value 7).
- Every rule needs a source with the date it was read. A rule with no source is written as `status: "partial"`
  and noted in `contested`. A file with `status: "stub"` fails every CV for that country.
- Prefer sources in this order: the country's public employment service or the EU's EURES, university
  careers services in that country, equality or labour authorities (for what must stay off), then large
  recruiters. Never an encyclopedia page. Quote the line that backs the rule.
- Where good sources disagree, keep both in `contested`, say which one Ledge follows and why.

## Standing rules that no country file can override

1. One column always (`layout.one_column` is fixed `true`). Parsers read two columns as one jumbled line.
2. No hidden text and no keyword lists in the PDF title, author, subject or keyword fields.
3. Nationality appears only next to a work permit fact, never alone (`nationality_line` cannot be
   plain `include` unless a source shows the country expects it).
4. No long dashes anywhere.
5. Grades are written as the real grade and its scale. No invented equivalence, ever.
6. The owner's own `facts.json` decides what is true. Norms decide only what is shown and how.

## The fields

The include rule used by several fields:

| Value | Meaning | What cv_gate does |
|---|---|---|
| `never` | Harmful here (discrimination risk, firms discard such CVs) | FAIL if the item is on the CV |
| `omit` | Not the habit, leave it out | FAIL if the item is on the CV |
| `optional` | Either is fine | no check |
| `include` | Put it in when facts hold it | WARN if facts hold it and the CV does not show it |
| `expected` | Leaving it out is the mistake | FAIL if missing; if facts lack it, the build stops and asks the owner |

| Field | What it holds | Gate check |
|---|---|---|
| `country_code`, `country_name` | `GB`, `United Kingdom` | must match the file name |
| `last_reviewed`, `review_after_days` | date read, and how long it stays fresh | warns when stale |
| `status` | `verified`, `partial`, `stub` | `stub` fails every CV |
| `document_name` | what the document is called: `CV`, `Resume`, `Lebenslauf` | file name and PDF title use it |
| `cv_language.expected`, `english_ok`, `rule`, `spelling` | which language the CV must be in, and which spelling | FAIL if the CV language is not allowed |
| `length.max_pages`, `max_pages_early_career`, `preferred_pages`, `full_pages_only` | page limits | FAIL if over; the stricter of this and `style.cv_pages` wins |
| `paper` | `A4` or `Letter` | FAIL on the wrong size |
| `photo` | include rule | as above; a photo comes only from `facts.identity.photo` |
| `date_of_birth`, `marital_status`, `gender` | include rule | as above |
| `nationality_line` | `never`, `omit`, `with_permit_only`, `include` | FAIL on a nationality with no permit fact beside it when `with_permit_only` |
| `work_permit_line` | `omit`, `form_only`, `one_line_header`, `expected` | uses `facts.work_authorisation[].cv_line` for that country |
| `address_detail` | `none`, `city_country`, `full` | FAIL if a street is printed when `city_country` |
| `date_format` | `MMM YYYY`, `MM/YYYY`, `YYYY-MM` and more | every date is printed this way; dates in facts are `YYYY-MM` |
| `section_order` | list of section names, top to bottom | FAIL if the CV order differs |
| `education_first_early_career` | `true` puts education first for students and new graduates | used in the order check |
| `summary` | include rule for the profile block | as above |
| `europass` | `avoid`, `neutral`, `accepted`, `common` | `avoid` fails a Europass layout |
| `references` | `omit`, `on_request`, `name_referees`, `attach_certificates` | FAIL on named referees when `omit` or `on_request`; names come only from `facts.references` with consent |
| `attachments_expected` | for example employer reference certificates | listed in the form checklist |
| `salary.on_cv`, `on_form`, `in_letter`, `framing`, `period`, `currency` | how pay is asked and quoted | FAIL on a pay figure on the CV when `on_cv` is false; forms quote in `framing` and `period` |
| `cover_letter.habit`, `max_pages`, `words_max`, `tone`, `date_and_place`, `selection_criteria` | letter habits | FAIL if over the stricter of `words_max` and `style.letter_words_max`; `only_if_asked` means no letter unless the form asks |
| `signature.cv`, `letter`, `date_and_place_on_cv` | whether a signed, dated CV is the habit | `expected` uses `facts.signature` |
| `grades.show`, `local_scale`, `filter_line`, `rule`, `official_converter` | how grades are read here | FAIL on any converted grade that has no `issued_by` in facts |
| `hobbies` | include rule for interests | as above |
| `layout.one_column`, `no_tables_or_text_boxes`, `font_pt_min`, `file_format`, `max_file_mb` | file rules | FAIL on size, format, small type, or a table where `no_tables_or_text_boxes` is true |
| `ats_common`, `screening_notes`, `silent_rejection_risk` | what screens CVs here, tests and calendars, the top mistake | shown to FORGE and COACH, no gate |
| `variants` | overrides for one case: CV in the local language, one employer type, one seniority | applied before the gate runs |
| `changing` | norms that moved in the last few years: the field, which way it is moving, the source | shown in the build log; ATLAS rechecks these first each week |
| `contested` | rules where sources disagree, both sides, the choice and why. Where a market is split, Ledge follows the version that cannot hurt: leaving a photo out where some expect one is at worst a little unusual, adding one where it is unwelcome is a hard error | shown in the build log |
| `sources` | title, url, date read, which fields it backs, quality, quote | every rule field needs at least one source |

### `variants`, the case that matters most

Some countries have two norms at once. A common example: in several European countries a CV written in
the **local language** follows the traditional national norm (photo, date of birth, signature, two pages),
while a CV in **English** for an international employer follows the international norm. Write the base
values for the case Ledge builds most, and a variant for the other:

```json
"variants": [
  {"when": {"cv_language": "de"},
   "overrides": {"photo": "optional", "date_of_birth": "include", "signature": {"cv": "customary", "letter": "expected", "date_and_place_on_cv": true}},
   "note": "Traditional national norm for a CV in the local language"}
]
```

## Worked example (EXAMPLE values: ATLAS must re-read every source before trusting it)

```json
{
  "country_code": "GB",
  "country_name": "United Kingdom",
  "last_reviewed": "2026-11-25",
  "review_after_days": 7,
  "status": "partial",
  "document_name": "CV",
  "cv_language": {"expected": ["en"], "english_ok": "yes", "rule": "British spelling"},
  "length": {"max_pages": 2, "max_pages_early_career": 2, "preferred_pages": 1, "full_pages_only": true},
  "paper": "A4",
  "photo": "never",
  "date_of_birth": "never",
  "nationality_line": "omit",
  "work_permit_line": "one_line_header",
  "marital_status": "never",
  "gender": "never",
  "address_detail": "city_country",
  "date_format": "MMM YYYY",
  "section_order": ["contact", "summary", "education", "experience", "skills", "interests"],
  "education_first_early_career": true,
  "summary": "optional",
  "europass": "neutral",
  "references": "omit",
  "salary": {"on_cv": false, "on_form": "common", "in_letter": "never", "framing": "gross per year", "period": "year", "currency": "GBP", "history_question_legal": true},
  "cover_letter": {"habit": "expected", "max_pages": 1, "words_max": 400, "tone": "moderate", "date_and_place": false, "selection_criteria": false},
  "signature": {"cv": "no", "letter": "no", "date_and_place_on_cv": false},
  "grades": {"show": "include", "local_scale": "First, 2:1, 2:2, Third", "filter_line": "2:1 or above at many graduate schemes", "rule": "State the real grade and its scale. Never claim a UK class no official body issued."},
  "hobbies": "optional",
  "layout": {"one_column": true, "font_pt_min": 10, "file_format": "pdf", "max_file_mb": 2},
  "ats_common": ["Workday", "Greenhouse", "Lever", "SuccessFactors"],
  "screening_notes": "Graduate schemes often run online tests and a recorded video interview before a person reads the CV. Every timed test goes to the owner with its deadline.",
  "silent_rejection_risk": "A photo or date of birth: some firms discard such CVs to avoid discrimination claims.",
  "contested": [],
  "sources": [
    {"title": "University of Kent careers, writing a CV", "url": "https://student.kent.ac.uk/careers/making-applications/cv", "accessed": "2026-11-25", "supports": ["length", "photo", "date_of_birth", "marital_status", "gender", "references"], "quality": "university"}
  ]
}
```

## How ATLAS researches a new country, step by step

1. Copy the field list above. Fill each field from a source, quoting the line in `sources[].quote`.
2. For each "never" or "omit", look for the legal or equality reason, and name it in the source.
3. Check the CV language question first: does the country expect the local language? Is English fine
   when the posting is in English? Put the other case in `variants`.
4. Fill `salary` from how local forms ask (gross or net, year or month, number of payments a year).
5. Set `status` to `verified` only when every required field has a dated source. Otherwise `partial`.
6. Run `python3 -c "import sys; sys.path.insert(0, '07_OPS'); import ledgecfg; print(ledgecfg.country_norms('XX')['status'])"`
   (put the code in place of XX). It must print the status with no error.
