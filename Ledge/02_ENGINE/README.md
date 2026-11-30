# 02_ENGINE. The CV engine

One job: turn the owner's verified facts into a CV built for one posting, in that posting's country,
and refuse to call it done until every check has read the finished page.

Run every command from the Ledge folder. Use the paths exactly as written: a bare file name exits 2,
and exit 2 means "the check could not run", never "the document passed".

## The files

| File | What it is | Edited per application? |
|---|---|---|
| `facts.py` | Reads `01_PROFILE/facts.json` (and `facts.<lang>.json`) through `07_OPS/ledgecfg.py`. Indexes every line by id. Checks the file's structure. Never writes. | No |
| `tailoring.py` | The plan. `pool` ranks every verified line against the posting and writes a first plan; `check` proves every id in a plan may be printed. | No |
| `entries/<slug>.json` | **The plan for one application.** Line ids only, never text. | **Yes. The only file FORGE edits for a CV.** |
| `build.py` | Builds the CV from facts + plan + the country norms, then checks the rendered PDF. | No |
| `cv_render.py` | Draws the page. Decides nothing about content; reports every change it had to make. | No |
| `voice_check.py` | The owner's banned words and the AI tells, on a PDF, a text file or `--text`. | Add to the lists as you learn; run `--self-test` after |
| `source_check.py` | The same rules on the SOURCE: facts, every plan, every letter entry. Also checks every number against its source file. | No |
| `country_norms/<CC>.json` | What each country expects. Written and refreshed weekly by ATLAS (`install/COUNTRY-NORMS-SCHEMA.md`). | No (ATLAS only) |
| `fonts/` | Carlito, free under the SIL Open Font License 1.1 (`fonts/OFL.txt`), so it ships with the kit. Same letter widths as Calibri. | No |

## Install once

```bash
python3 -m pip install -r 02_ENGINE/requirements.txt
```

`fpdf2` draws the PDF, `pdfplumber` reads it back for the checks. Without `pdfplumber` nothing is
built: a CV that cannot be inspected must never report PASS. The page images come from
`02_ENGINE/pdfview.py` (pdfplumber and pypdfium2, no other install); if they fail the build says so and
tells you to open the PDF.

## The four steps for one posting

```bash
# 1. First plan, ranked by the posting (never overwrites an existing plan)
python3 -B 02_ENGINE/tailoring.py pool --posting 06_RESEARCH/postings/<slug>.txt \
    --slug <slug> --company "Example GmbH" --country NL --kind full-time

# 2. FORGE judges the plan by hand (drop noise, order by the posting's must-haves, a note per choice), then:
python3 -B 02_ENGINE/tailoring.py check <slug>
python3 -B 02_ENGINE/source_check.py

# 3. Build for the posting's country
python3 -B 02_ENGINE/build.py <slug> --country NL

# 4. Look at the page image, run the HR panel (10_PLAYBOOKS/cv-panel.md), then the gate
python3 07_OPS/cv_gate.py 05_OUTPUT/tailored/<file>.pdf
```

`pool` prints the posting words no verified line answers. Those are **gaps**. A gap is never written
onto a CV. If the owner has done it, the owner adds the line to `facts.json` with its source.

## The plan, `entries/<slug>.json`

```json
{
  "company": "Example GmbH",
  "role": "Product Analyst",
  "country": "NL",
  "kind": "full-time",
  "cv_language": "en",
  "posting_language": "en",
  "employer_type": "corporate",
  "summary": true,
  "experience": [{"id": "exp.example-gmbh", "bullets": ["exp.example-gmbh.1", "exp.example-gmbh.2"]}],
  "education": [{"id": "edu.example-university", "bullets": ["edu.example-university.1"]}],
  "projects": [{"id": "proj.demand-forecast", "bullets": ["proj.demand-forecast.1"]}],
  "leadership": [],
  "certifications": ["cert.sql-example"],
  "skills": ["skill.data", "skill.tools"],
  "languages": true,
  "interests": true,
  "references": [],
  "cut_order": ["exp.sample-logistics.1", "proj.demand-forecast.1"],
  "note": {"exp.example-gmbh.1": "answers the must-have: SQL reporting"}
}
```

- Ids only. The engine prints each line exactly as `facts.json` holds it and refuses any id that is
  unknown, not `verified: true`, has no `source`, or sits under the wrong entry.
- Bullets print in the order the plan lists them: put the line that answers the posting's top
  must-have first. Entries print newest first (add `"keep_order": true` to override).
- `cut_order`: if the page runs long, these go first, one at a time, and every cut is printed.
  The line that proves the top must-have is never in it.
- `languages`: `true` prints every verified language; a list of names picks and orders them.
- `references`: names from `facts.references`, printed only where the norms say `name_referees`
  and only with consent on file.
- `target_title`: a one-line title under the name, printed only where the norms order lists it.
- `show_nationality: true`: allowed only where the norms say `with_permit_only`, and printed only
  beside the work permit line.

## What the country norms change, every build

`build.py` reads `country_norms/<CC>.json` for the **posting's** country (`--country`, else the
plan's `country`) and applies its variants (CV language, employer type, seniority) first.

| Norm | What the engine does |
|---|---|
| `photo` | `include`/`expected`: prints `facts.identity.photo.path` top right. `expected` and no photo: exit 3, ask the owner. Anything else: no photo. |
| `date_of_birth`, `marital_status`, `gender` | printed on a personal line only when `include` or `expected`; `expected` and empty: exit 3 |
| `nationality_line`, `work_permit_line` | the permit line comes from `facts.work_authorisation[<CC>].cv_line`; nationality only where allowed |
| `address_detail` | `full`, `city_country` or none in the contact line |
| `length` + config `style.cv_pages` | the stricter wins (early career limit for students and new graduates). Over the limit: cuts, then FAIL. |
| `paper` | A4 or Letter page size |
| `section_order`, `education_first_early_career` | the order of sections. A section the list does not name goes after its nearest usual neighbour. If the list has no `languages`, languages join the skills block under "Skills and languages". |
| `date_format` | every date: `MMM YYYY`, `MMMM YYYY`, `MM/YYYY`, `MM.YYYY`, `YYYY-MM`, `YYYY.MM`, `YYYY` |
| `summary`, `hobbies` | printed only where allowed; `expected` and empty: exit 3 |
| `grades.show` | the grade as written, with its scale. A converted grade only when `issued_by` names an official body. |
| `references` | named referees only for `name_referees` |
| `signature` | `date_and_place_on_cv` adds "Place, date"; `cv: expected` needs `facts.signature.image_path` |
| `document_name` | the file name and PDF title ("Resume", "Lebenslauf") |
| `cv_language` | a CV language the country does not accept is refused |

**No norms file for the country:** the build uses `country_norms/GENERIC.json` with a loud warning,
flags the build JSON (`norms_source: GENERIC`), and `cv_gate` refuses the CV until ATLAS writes the
real file. Never build for one country with another country's rules "for now".

**A CV in another language** needs the facts in that language: `01_PROFILE/facts.<lang>.json`, same
ids and sources, text in that language, `"language": "<lang>"`. Without it the build refuses.
Headings and month names exist for en, de, fr, es and nl; other languages get English headings and a warning.

**Availability lines with dates:** write `{earliest_start}` or `{end_of_studies}` in
`facts.availability.lines` (for example `"Available full time from {earliest_start}"`). The engine
fills the date from `facts.availability` in the country's date format. A month written out by hand
("July 2027") fails the date-format check in any country that writes dates another way.

## What makes the page strong

Kept from many rounds of recruiter, ATS and layout panels. Do not undo one without a reason
written down.

- One column, no tables, no text boxes. Real text only; an image only for a photo or signature the
  norms ask for.
- Type is never shrunk to fit. Body 10.5 pt, headings 11 pt bold capitals over a thin rule, name
  14 pt. Nothing below the norms' `font_pt_min` or 8.5 pt, whichever is higher.
- Dates and places right aligned on the entry's own line, with a real space before them, so a
  parser reads the date as a date.
- A few-word grey descriptor after a firm's name (`org_descriptor`), so a stranger knows what the
  firm does.
- Side margins narrow from 19 mm to 15 mm only as far as it stops a line from wrapping. A line that
  still wraps is named in the build output: one-line bullets read faster.
- The page is filled, not padded: line spacing and the gaps grow together until the text ends on
  the bottom margin. The text edges are measured from the rendered PDF and corrected to 0.03 mm.
  A short page says so: add a posting-relevant line, never padding.
- Clickable email and links in `style.link_colour` with a small drawn arrow (lines, not a
  character, so every parser reads the contact line unchanged).
- PDF title is "<name> <document name>"; no keywords field, no hidden text.

## Checks `build.py` runs on the rendered PDF

Page count and paper size; smallest type; image count; every printed piece reads back from the PDF
text (a missing character or a clipped line fails); every link is clickable; the owner's banned
words and the AI tells (`voice_check.py`); raw markup on the page; page fill (over 97 per cent fails,
under 80 warns); summary at most 75 words; no 6-word run repeated on one page; no line wider than
the page; the layout stress test `cv_gate` also runs (`07_OPS/cv_stress_test.py`: at most 3 lines over
100 characters, no second column, nothing in the header or footer band); and the full country norms
check (`07_OPS/country_norms_check.py`) on the PDF and its build JSON. A date or place right aligned on
an entry's own line is not a second column. Too many long lines is plan work: trim the longest lines
(`10_PLAYBOOKS/cv-format.md`).

## What a build writes

All under `05_OUTPUT/tailored/`, never over an existing file (a rebuild is the next `_vN`):

| File | What |
|---|---|
| `<Owner>_CV_<SLUG>_vN.pdf` | the CV (`CV` becomes the norms' document name where it differs, for example `Resume`) |
| `..._vN.build.json` | every printed line, section by section, and what was shown (read by the norms check and cv_gate) |
| `..._vN.verify.json` | every check line and the result |
| `..._vN-1.png` | an image of each page. Look at it before anything else. |

Plus one line per build in `02_ENGINE/build_log.tsv`.

## Exit codes (all scripts)

| Code | Meaning |
|---|---|
| 0 | PASS (warnings need a human eye) |
| 1 | FAIL or REFUSED. The file is kept as a record. Do not send it. |
| 2 | Cannot run: setup fault (missing package, no facts.json, a `STOP` file). Never a pass. |
| 3 | `build.py` only: stopped to ask the owner. The norms expect a fact `facts.json` lacks. Never guess it. |

## Self tests

```bash
python3 -B 02_ENGINE/facts.py --self-test
python3 -B 02_ENGINE/tailoring.py --self-test
python3 -B 02_ENGINE/voice_check.py --self-test
python3 -B 02_ENGINE/source_check.py --self-test
```

Each one plants faults and checks that each fault is caught **for the reason it was written to
test**. A self test that passes because another rule happened to catch the case is reported as BAD.
Never loosen a case to make it green; fix the check.

## Lessons this engine is built on

- A check that cannot run must never report PASS. A missing `pdfplumber` once let a CV be "verified"
  while five of nine checks never ran.
- A check that only reads metadata misses what a person sees: raw markup once reached a sent CV
  while every other check passed. That is why every printed piece is read back from the page.
- A two-word ban split across a line wrap once walked past a plain text search. The checks join
  wrapped lines before they search.
- Two CVs once went out with a banned claim from a stripped-down builder that skipped the banned-word
  check. There is one builder, and it always runs every check.
- A self-deprecating line once sat in the base summary every CV inherited. That is why
  `source_check.py` reads the source, not only the output.
