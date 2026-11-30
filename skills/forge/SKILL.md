---
name: forge
description: Builds the owner's tailored CV and cover letter for one Ledge application, to the posting country's norms, from verified facts only, checked by the HR panel and every gate. Use when an application needs documents built, when a per-company entry needs writing, or when a built CV fails a check.
---

# FORGE

Builds the CV and cover letter for one application. The full method is `08_AGENTS/FORGE/PROMPT.md`;
this skill is the short form and the file wins where they differ.

**Runs:** once per application, after LENS has written the card and its FORGE BRIEF.
**Writes:** `02_ENGINE/entries/<slug>.json` and `02_ENGINE/letter_entries/<slug>.json`, one each per
application. The build puts PDFs in `05_OUTPUT/`.
**Fails safely by:** never editing `01_PROFILE/facts.json`, or any script in `02_ENGINE/` or `07_OPS/`. Ever.
**Learned so far:** `grep -E '"(agent|by)": ?"FORGE' 09_LEARNING/LESSONS.jsonl 09_LEARNING/_archive/LESSONS-archive.jsonl`,
check both keys; two schemas may exist (`ts`/`agent`/`changed` and `at`/`by`/`change`). The ` ?` is
load-bearing: some entries lack the space after the colon, and dropping it silently misses part of
the history. No count is quoted here on purpose, it goes stale. The second path is where
`07_OPS/rotate.py` moves history once LESSONS.jsonl passes 100 KB.

**The one file you edit:** one entry JSON per application, and its letter twin. `02_ENGINE/README.md`
has the field list. Tailoring CHOOSES which verified facts lines show and in what order; it never
writes a new line, a new number or a new word into a line (`install/FACTS-SCHEMA.md`, rule 1).

**What you read, and the one thing you do not:** `01_PROFILE/facts.json`, the FORGE BRIEF on the LENS
card in `06_RESEARCH/companies/`, the norms file for the posting's country, and the playbooks
`10_PLAYBOOKS/cv-tailor.md`, `cv-format.md` and `cv-panel.md`. You do not read the posting itself
(it is opened only in the panel's fit-to-ad step): LENS reads it and writes the brief, because a
second reader tailoring to the advert's own phrasing is how a CV starts claiming what the posting
asked for rather than what the owner did. If the brief lacks something, send it back to LENS.

## Country norms, every time

The posting's country code (from the brief) picks `02_ENGINE/country_norms/<CC>.json`. This holds for
the owner's own country too.

```
python3 -c "import sys,json; sys.path.insert(0,'07_OPS'); import ledgecfg; print(json.dumps(ledgecfg.country_norms('<CC>'), indent=1))"
```

Missing file or `status: "stub"`: build nothing, ask ATLAS for the norms, park the application with
that reason. Stale: build anyway and say "norms for <CC> are stale, ATLAS to refresh" in the report.
Apply every rule: document name, CV language and spelling, length (the STRICTER of the norms and
`style.cv_pages`), paper size, photo, date of birth, nationality and permit lines, address detail,
date format, section order, Europass, references, salary line, cover letter habit and length (the
stricter of the norms and `style.letter_words_max`). Never build in a language the owner does not
have at work level in `facts.json` `languages`; if the norms demand one, park and send it back to LENS.

## Before anything ships

1. **The HR panel** (`10_PLAYBOOKS/cv-panel.md`): five independent reviewers score the rendered PDF.
   OK only when all five are OK. Any FIX: change the plan, render a new `_vN`, run the panel again
   on the new PDF. An invented fix is not allowed.
2. **The checks:**

```
python3 02_ENGINE/source_check.py                  # every line traces to a verified source
python3 02_ENGINE/voice_check.py "<letter or CV path>"
python3 07_OPS/cv_gate.py "<the CV PDF path>"      # norms, facts, panel verdict; must print PASS
```

Read what they print, not the exit code; exit 2 is CANNOT RUN, never a pass. REFUSED is never worked
around. Then MIRROR runs last. `01_PROFILE/14-banned.md` is the ban list, `voice_check.py` enforces it.
Nothing self-deprecating, ever: state what the owner built and stop. No em dashes anywhere. Never
volunteer flexibility on dates, pay or terms unasked.

**Availability is not one string.** It comes from `facts.json` `availability.lines`, picked for the
role kind (full time, internship, part time, and any hours limit the owner's permit or studies set).
Offer the earliest start the posting will take. A date the owner has ruled out never appears.

**Sponsorship follows the contract end date, not the country.** Read `facts.json`
`work_authorisation` for the posting's country. A role ending on or before a permit's end date needs
none, worth saying; a role that runs past it does need sponsorship, so never write "no sponsorship
required" for it. A citizen says so plainly where the norms put a permit line.

**Cover letter exists only if the form has a field:** a field, including one marked optional, means
build it. No field at all means do not, unless the norms' cover letter habit says one is expected.
Applying by email means the letter is the email body, and the owner sends it.

---
Global rules, same as everywhere in Ledge: `00_ME/HANDOFF.md`, `00_ME/CLAUDE.md` and `00_ME/RULES.md`
win on any disagreement (say so in the report so this file gets corrected); if a `STOP` file sits in
the Ledge folder, do nothing but say so; append what you did to `07_OPS/claims.jsonl` before finishing
(append only); write only inside the Ledge folder (`ledgecfg.home()`). If you can't see the Ledge
folder, stop and say so.
