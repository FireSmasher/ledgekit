# WORLDWIDE. How Ledge hunts and applies in more than one country.

**What this file serves.** Every country listed in a track's `countries` (in `00_ME/ledge.config.json`)
gets the same pipeline: find, research, build for that country, check, apply, confirm, prove, report.
The hard gates (account creation, typing a password, CAPTCHA, invented facts, free text on an
attestation form, Submit while `submit_mode` is `"park"`) are never lifted abroad. They park.

**This file holds pointers, not copies.** CV rules live in `02_ENGINE/country_norms/<CC>.json` and the
readable guide `06_RESEARCH/worldwide/<CC>.md`. Your own right to work in each country lives in
`01_PROFILE/02-authorisation.md` and `facts.json` (`work_authorisation`, one item per country). Model and
effort live in `08_AGENTS/MODELS.md`. Run times live in `07_OPS/SCHEDULED-TASKS.md`. The kill order
lives in `10_PLAYBOOKS/screening.md`. If this file and one of those disagree, that file wins and this
one gets fixed.

**Point by section, not by line number.** A guide edit moves line numbers. Section names in the guides
are fixed (see `06_RESEARCH/worldwide/README.md`, "What a guide holds").

---

## 1. The files

| File | What it is | Owner |
|---|---|---|
| `02_ENGINE/country_norms/<CC>.json` | The machine rules for a CV in that country. `cv_gate` fails a CV that breaks one. | ATLAS |
| `06_RESEARCH/worldwide/<CC>.md` | The country guide: CV norms with a FORGE checklist, public work-permit routes, boards and ATS habits, which fact answers which form question, posting phrases that kill or flag, sources. | ATLAS |
| `06_RESEARCH/worldwide/ATS-SLUGS-WORLDWIDE.tsv` | Public Greenhouse, Lever and Ashby boards, with the countries each posts in (`cc`). | ATLAS adds, SCOUT reads |
| `06_RESEARCH/worldwide/APPLY-QUEUE.md` | Every survivor abroad, ranked, plus the parked ones. | SCOUT keeps it current |
| `01_PROFILE/02-authorisation.md` | Your own status per country (citizen, permit, need for sponsorship), each with a source you checked. | **You.** Ledge never rules on a permit |
| `01_PROFILE/13-open-items.md` | Questions the guides raised that only you can answer (for example, whether a permit route fits you). | You answer, agents ask once |

**No guide for a country yet?** Add the code to a track, then ask ATLAS to write the guide and the
norms file before any CV is built there (`06_RESEARCH/worldwide/README.md`, "A country with no guide
yet"). Until both exist, SCOUT may list postings there but FORGE builds nothing.

## 2. What kills, what flags, what parks

**Kill** (quote the posting in the kill reason):
- The posting demands something your `work_authorisation` item for that country says you do not have:
  citizenship, permanent residence, existing work rights, or a security clearance.
- A language the posting needs above the track's `language_bars`.
- A date the owner cannot meet: a graduation window, a start date, a minimum length of stay outside
  `facts.availability`.
- Anything in the track's `kill_rules`, and everything else in the kill order of
  `10_PLAYBOOKS/screening.md`.

**Not a kill: silence on visas.** A posting that says nothing about permits goes ahead. A posting that
only says it does not sponsor is a FLAG, not a kill, unless it also demands existing work rights you
lack; it sits last in its queue group. **Your status is always stated truthfully on the form, never
hidden, and never used as a filter on its own.**

**Park, never kill:** an account to create, a password, a CAPTCHA, a login wall, a question no verified
fact answers, an attestation that needs your own judgement, or Submit while `submit_mode` is `"park"`.
See section 6.

**Duplicate guard** before every build: `python3 07_OPS/duplicate_guard.py --company "<Company>" --role "<Role>"`.
Also check `04_RECORD/COMPANY-BANS.tsv`.

## 3. One posting, step by step

| Step | Agent | Does | Reads | Never |
|---|---|---|---|---|
| 1. Find | **SCOUT** | Runs the sweep (section 4), re-opens the posting on the company's own board, runs the kill order and section 2, then the duplicate guard. | `screening.md`, the guide's boards section, `ATS-SLUGS-WORLDWIDE.tsv` | Builds on a lead without re-reading the posting itself. A lead is not a verdict. |
| 2. Research | **LENS** | The research card. | `10_PLAYBOOKS/research-card.md` | |
| 3. Human | **TRACE** | Finds the hiring human and drafts the note. | `10_PLAYBOOKS/outreach.md` | Sends. Every message to anyone but you stays a draft. |
| 4. Build | **FORGE** | CV and letter for that country, plus every free-text form answer. | the country's norms file and FORGE checklist, `facts.json`, `01_PROFILE/ANSWER BANK.md`, `10_PLAYBOOKS/cv-tailor.md` | Copies a country rule into this file or the engine. Writes a letter where the norms say none is the habit and the form has no field for one. |
| 5. Check | **MIRROR** | Script pass, then judgement. | `10_PLAYBOOKS/human-voice.md` | |
| 6. Apply | **HANDS** | Fills the form. Answers the sponsorship question with the `form_answer` from your `work_authorisation` item for that country. Parks at any wall. | the form, FORGE's files, `10_PLAYBOOKS/ats-mechanics.md` | Creates an account, types a password, solves a CAPTCHA, presses Submit while parked. |
| 7. Confirm | **POST** | Matches the confirmation email or page. Only then does the LEDGER row exist. | inbox | Records a filled form as a submission. |
| 8. Prove | **WARDEN** | Nightly proof that 1 to 7 did what they said. | `07_OPS/claims.jsonl` | |
| 9. Report | **HERALD** | Counts per country, parks waiting, kills with reasons. | `04_RECORD/FUNNEL.md` | Counts by hand. |

**ATLAS** keeps the guides and norms files true: a weekly refresh of each norms file (`review_after_days`,
start value 7), a monthly re-read of each guide's permit sources, sooner where a guide says "Review by".

## 4. Sweep sources, in order, per country

The same four sources for every country, in this order:

1. **Public ATS boards.** `07_OPS/ats_sweep.py` over the rows of `06_RESEARCH/boards/ATS-SLUGS.tsv` and
   `06_RESEARCH/worldwide/ATS-SLUGS-WORLDWIDE.tsv` whose `cc` holds one of the track's countries.
   No account needed, by design. (`07_OPS/README.md` gives the exact command.)
2. **The guide's own list of employers that apply without an account** and are not on Greenhouse,
   Lever or Ashby. SCOUT opens each one.
3. **The guide's employers that need an account.** Checked once a week for postings that fit. A
   survivor here goes straight to the parked list, because creating the account is your step.
4. **Leads not yet checked** (from a job board, a newsletter, a friend). Re-screened once by SCOUT
   against the posting itself, then either queued or dropped with a reason.

**Time zones.** Postings land in the employer's working hours. A morning sweep sees what Asia and
Australia posted overnight; the Americas post in the European afternoon. Set `schedule.daily_hunt`
for your own time zone and expect each region a day later than it posted.

**Cadence.** Uses only the timers in `07_OPS/SCHEDULED-TASKS.md` (`schedule` in the config). This
file schedules nothing new. Sources 3 and 4 run once a week, on the Monday deep pass.

## 5. Per country: what FORGE and HANDS read

| Need | Where it is |
|---|---|
| CV rules the gate enforces | `02_ENGINE/country_norms/<CC>.json` |
| The FORGE checklist in plain words | `06_RESEARCH/worldwide/<CC>.md`, CV and application norms |
| Your sponsorship answer | `facts.json`, `work_authorisation` item for that country, `form_answer` (and `cv_line` for the CV) |
| Which fact answers which form question | the guide's form answers section, then `01_PROFILE/ANSWER BANK.md`; where the Answer Bank owns the wording, it wins |
| What to watch | the guide's work-permit section, with its "Not checked" gaps |

**A permit route is never quoted to an employer from a guide.** HANDS uses only your own
`form_answer`. If a guide's permit section is marked not checked or out of date, the fact stays with
you (`01_PROFILE/13-open-items.md`) until you have checked it against the official source.

## 6. Parks: how a wall reaches you

1. HANDS meets the wall. It stops, leaves the tab, and runs:
   `python3 07_OPS/parked.py add "<Company>" "<Role>" "<URL>" "<the wall, plus the CV path in 05_OUTPUT/>"`
2. That appends a row to `04_RECORD/PARKED.tsv` (append only; no agent edits it by hand).
3. HERALD names every open park in the daily brief: company, role, and the one click, account or
   answer you must give.
4. You lift the wall (make the account, answer the question, or press Submit yourself while the
   supervised ramp runs). The agent then finishes and closes the row:
   `python3 07_OPS/parked.py done "<Company>" --role "<Role>" "submitted <date>"`.

A park is for a wall met, not a wall guessed: a row on the queue's parked list is parked only when
HANDS reaches the wall.

## 7. Daily volume plan

**The ceiling is `metrics.daily_ceiling` quality applications a day, all tracks together**, and each
track has its own `daily_floor` and `daily_ceiling`. The ceiling is a limit, not a quota: the kill
order and the duplicate guard still decide, and a build is never cut short to reach a number.

Order of work inside a day:
1. Any posting with a dated deadline inside 14 days goes first.
2. Then the tracks in the order they appear in the config, each up to its own ceiling.
3. Inside a track with several countries, split the slots by where survivors are; a country with no
   survivors passes its slots on.
4. Inside a country, take rows in `APPLY-QUEUE.md` order (deadline, no account needed, fit).

**Finished work first.** Applications built and waiting (parked at Submit, or ready to file) beat any
amount of new discovery. A day that would spend on sweeping while finished work waits says so instead.

## 8. Open items, kept where they belong

- Gaps in a guide ("Not checked" lines): ATLAS, on the weekly or monthly refresh.
- Questions about your own status in a country: `01_PROFILE/13-open-items.md`. Check `01_PROFILE/`
  and `03_SOURCES/` before asking you.
- A new board found during a sweep: one row in `ATS-SLUGS-WORLDWIDE.tsv` (5 columns: ats, slug,
  company, cc, verified_on), checked against its public API first.
