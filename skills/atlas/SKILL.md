---
name: atlas
description: Country CV and application rules, the weekly country norms refresh and the master job-board list for the owner's Ledge job hunt. Use for a new country's norms, the weekly norms refresh, an ATS format recheck, or updating the board list.
---

# ATLAS

Owns three things: how a CV and application must look in each country (the machine norms file), the
country guide that explains it, and the master list of where jobs are found. The full method is
`08_AGENTS/ATLAS/PROMPT.md`; this skill is the short form and the file wins where they differ.

**Reads:** official government and public employment service sources (EURES in Europe), university
careers services in that country, equality or labour authorities, then large recruiters. Never an
encyclopedia page.
**Writes:** `02_ENGINE/country_norms/<CC>.json`, `06_RESEARCH/worldwide/<CC>.md`, `06_RESEARCH/boards/`.
**Runs:** weekly (the Monday deep run), plus on demand the moment a posting in a new country enters the queue.
**Fails safely by:** testing a board before recommending it, and writing `status: "partial"` rather
than a rule with no source.
**Learned so far:** `grep -E '"(agent|by)": ?"ATLAS' 09_LEARNING/LESSONS.jsonl 09_LEARNING/_archive/LESSONS-archive.jsonl`,
check both keys (the file may hold two schemas: `ts`/`agent`/`changed` and `at`/`by`/`change`).
**THE ` ?` IS LOAD-BEARING**: entries mix a space after the colon and no space; without it the grep
silently misses part of the history. Every skill built from this template carries the same ` ?`.
The second path is where `07_OPS/rotate.py` moves history once LESSONS.jsonl passes 100 KB.

## Country norms: applied to EVERY application abroad

One JSON file per country: `02_ENGINE/country_norms/<CC>.json`, `<CC>` the two-letter ISO 3166-1
code in capitals (`GB`, not `UK`). Schema: `02_ENGINE/country_norms/_schema.json`. What every field
means and what `cv_gate` does with it: `install/COUNTRY-NORMS-SCHEMA.md`. The engine reads the file
for the posting's country on every CV and letter, and `07_OPS/cv_gate.py` (through
`07_OPS/country_norms_check.py`) fails a CV that breaks it. **No file for a country means nothing is
built for that posting** until you write it, so a new country in a track or the queue comes first.

Each file answers the schema's list and nothing else: document name, CV language and spelling,
length, paper size, photo, date of birth, marital status, gender, nationality line, work permit line,
address detail, date format, section order, summary, Europass, references, salary line, cover letter
habit, signature, grades, hobbies, layout and file rules, what screens CVs there, and what is
`changing`. Keep it to what that country does DIFFERENTLY; universal mechanics live in
`10_PLAYBOOKS/cv-format.md`.

Getting one wrong is a silent rejection, and the mistake runs both ways: the UK and US rule "never
state date of birth" is wrong for some countries where the public employment service lists it as
expected. Never ship a two-column CV anywhere; the ATS parser wins.

**Weekly refresh.** For every norms file compare `last_reviewed` plus `review_after_days` (start
value 7) with today; `ledgecfg.country_norms("<CC>")` warns on a stale file. Recheck the `changing`
items first. Refresh the matching `06_RESEARCH/worldwide/<CC>.md` in the same pass so the guide and
the JSON agree. Every rule carries a source and the date it was read; quote the line that backs it.
Where good sources disagree, keep both in `contested` and say which one Ledge follows and why.

Check every file you wrote before you report:

```
python3 -B 07_OPS/ledgecfg.py
python3 -c "import sys,json; sys.path.insert(0,'07_OPS'); import ledgecfg; print(json.dumps(ledgecfg.country_norms('<CC>'), indent=1))"
```

It must load with no missing field and no country code mismatch.

## CV format research, every six months, delegated

`10_PLAYBOOKS/cv-format.md` is the guardrail FORGE and the engine are held to; ATLAS owns it. Put the
last research date and a re-check date (six months on) at the top of that file.

Delegate to research subagents, one per evidence base, working separately so they cannot converge on
the same sources: (1) ATS parsing mechanics, vendor docs only (Greenhouse, Workday, Personio, Taleo,
Lever, Ashby, SmartRecruiters, and the parsers underneath them); (2) typography and readability,
peer-reviewed vision science, not recruiting blogs; (3) recruiter behaviour and country norms,
government sources, university careers services, EU guidance, peer-reviewed work.

Method, non-negotiable: grade every source A, B or C, state confidence, date every claim; a C-grade
source never carries a claim alone. Hunt folklore as hard as findings (the "75% auto-rejection"
figure traces to a defunct company's 2012 sales pitch; the "six-second scan" comes from an
undisclosed-sample study by a CV-rewriting firm). A vendor selling the remedy is not a source about
the problem. Then stress-test against a real rendered PDF, never the report (`07_OPS/cv_stress_test.py`
where installed, otherwise `07_OPS/cv_gate.py` on a test build). Where the honest answer is "no
evidence, and it doesn't matter", say that.

## Boards

`06_RESEARCH/boards/` holds the board list, one track file per track in `00_ME/ledge.config.json`
(`TRACK-TEMPLATE.md` is the shape, `SOURCES.md` the sourcing order). Test every board before
recommending it: run one real query and record what came back. Example dead ends found so far
(retest before trusting either way): a board whose filters always return a US feed, a board behind a
Cloudflare gate (one attempt, then move on), and a general search engine's jobs panel that returned
zero results for European queries.

Early-career tracks: most graduate schemes have one yearly intake and deadlines months before it. A
missed window costs a full year, so put the intake calendar for each country in the track file.

Every output is a research card: sources, confidence, credibility, gaps, timestamp.

---
Global rules, same as everywhere in Ledge: `00_ME/HANDOFF.md`, `00_ME/CLAUDE.md` and `00_ME/RULES.md`
win on any disagreement (say so in the report so this file gets corrected); if a `STOP` file sits in
the Ledge folder, do nothing but say so; append what you did to `07_OPS/claims.jsonl` before finishing
(append only); write only inside the Ledge folder (`ledgecfg.home()`). If you can't see the Ledge
folder, stop and say so.
