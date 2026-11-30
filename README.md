Built by Saulog Enterprises.

# LedgeKit: your own job application system

> ## Get it
>
> **Who it is for:** anyone with a **Mac**, a **paid Claude plan (Pro or Max)**, and **Google Chrome
> with the Claude in Chrome extension**. You also connect **Gmail** (read only) and need **Python 3.10
> or newer** (step 3 below). Claude Code needs a paid plan, so LedgeKit does not work on the free plan.
>
> **This is the v2 trial:** you are one of the first real users, so expect a rough edge or two and
> tell us what broke (open an issue on this repo).
>
> **Windows: not yet.** LedgeKit runs on a Mac only. A Windows version comes later if enough people ask.
>
> **Step by step guide, in your browser:** https://firesmasher.github.io/ledgekit/
>
> **1. Install Claude Code** (open Terminal: Command and Space, type Terminal, press Return):
>
> ```
> curl -fsSL https://claude.ai/install.sh | bash
> ```
>
> If Terminal then says `command not found: claude`, run
> `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc` and try again.
>
> **2. Get the kit** into `~/Documents/Tools/LedgeKit`:
>
> ```
> mkdir -p ~/Documents/Tools && git clone https://github.com/FireSmasher/ledgekit.git ~/Documents/Tools/LedgeKit
> ```
>
> The first time you use git, your Mac may open a window asking to install the "command line
> developer tools". Press **Install**, wait until it is done (a few minutes), then run the line again.
>
> **No git?** On this page press the green **Code** button, then **Download ZIP**. Open your Downloads
> folder and double-click `ledgekit-main.zip` if it is not a folder yet. You now have a folder called
> `ledgekit-main`. Move it and give it the right name with this one line:
>
> ```
> mkdir -p ~/Documents/Tools && mv -n ~/Downloads/ledgekit-main ~/Documents/Tools/LedgeKit
> ```
>
> **3. Check Python:** `python3 --version` must say 3.10 or higher. The Mac's own Python is 3.9, which
> is too old for the CV packages. If yours says 3.9 or "not found", install Python from
> https://www.python.org/downloads/macos/ (the macOS installer), double-click **Install
> Certificates.command** in the Python folder that opens, then open a new Terminal window and check again.
>
> **4. Start it:**
>
> ```
> cd ~/Documents/Tools/LedgeKit && claude "set me up"
> ```
>
> Sign in when Claude Code asks, and say yes when it asks whether you trust this folder. Claude opens
> the guide (`START-HERE.html`) in your browser. Copy the setup prompt from its Welcome page, paste it
> into Claude Code, and Claude does the rest, asking you only what it needs.

## See it work

**The 64 second ad** (sound on, subtitles built in). Click the picture to play it:

[![LedgeKit ad: click to play](media/ledgekit-ad-poster.jpg)](media/ledgekit-ad.mp4)

Everyone and every company story in the ad is made up for the demo. Logos belong to their owners and
appear only to show which job systems LedgeKit reads; no company endorses it. Full credits and
licences: [media/CREDITS.md](media/CREDITS.md).

LedgeKit is a complete job application system that runs on your Mac, inside Claude Code. It finds jobs,
cuts the ones that do not fit, builds a CV and cover letter tailored to each posting from facts you have
proved, has a panel of reviewers score every CV, checks everything again, fills the application form,
watches your inbox and helps you prepare for interviews.

It arrives empty. There is nobody else's data in it. Onboarding fills it with yours.

**Its name is up to you.** Ledge is the default name. The first thing onboarding asks is what you want
to call it (`system_name` in `Ledge/00_ME/ledge.config.json`). From then on your system calls itself by
that name in every report, brief and greeting, and greets you by your preferred name: open Claude Code
in your Ledge folder, say "You are Ledge" (or the name you chose), and it answers as your system and
tells you where you left off. Folders stay called `Ledge` so nothing breaks, and the name never appears
on a CV, a letter, an email or a form. This README says "Ledge" for whatever name you pick.

It works for anyone: any country, any field, a student or someone with 20 years of experience.

**Start here:** follow "Get it" above. The guide is `START-HERE.html` in the kit folder (or online at
https://firesmasher.github.io/ledgekit/). It lists what to install, the one install command, and a
form for all your answers that you fill in at your own pace.
Then `SETUP.md` (about 20 minutes) and `ONBOARDING.md` (about 15 minutes of chat once your answers
file is in). `WHATS-NEW.md` lists what changed in v2. Free for personal, non-commercial use (see
Licence at the end).

---

## The map

```
                                   YOU
         your facts and proof (01_PROFILE, 03_SOURCES), your settings (ledge.config.json)
                                    |
                                    v
  1 BOARDS AND ATS SWEEP ----> 2 SCREEN ----> 3 CV BUILD ----> 4 HR PANEL ----> 5 GATES
    SCOUT finds postings        cuts misfits,    FORGE tailors     5 reviewers      any fail
                                writes why       CV and letter,    score every      stops the
                                                 country norms     CV               send
                                                                                      |
                                                                                      v
  9 ANSWER OR INTERVIEW <---- 8 POSTING WATCH <---- 7 INBOX SWEEP <---- 6 SUBMIT
    POST drafts replies,        is the job           POST reads          HANDS fills the form
    COACH builds the dossier    still up? daily      replies daily       (Ashby, Greenhouse, Lever,
                                                                         Personio, SmartRecruiters)
                                    |
        WAITING ON YOU  <-----------+-----------> HOW LEDGE LEARNS
        parked: CAPTCHA, account, a click         nightly checks, lessons, your grades

  Under every stage: the fixed guards (always on, no model, no key)
```

## You, at the start

Everything Ledge writes about you comes from you. You fill in the form in `START-HERE.html`, onboarding
reads it, asks only about gaps and proof, and saves every answer with where it came from:

- `Ledge/01_PROFILE/facts.json` holds every fact a CV, letter or form may use, each with its source
  document and whether it is verified. A fact with no proof stays off your CV and waits in
  `01_PROFILE/13-open-items.md` until you add the document to `Ledge/03_SOURCES/`.
- `Ledge/00_ME/ledge.config.json` holds your settings: tracks (each kind of search you run, with its
  countries, cities, start window and language limits), daily and weekly numbers, pay floor and target,
  schedule, time zone, and the name of your system.
- `Ledge/00_ME/OWNER-STYLE.md` holds your own rulings on how CVs and letters look and sound.

## The nine stages

Each stage names the agent that does it (its role file is in `Ledge/08_AGENTS/<AGENT>/ROLE.md`) and the
scripts that make it real. Scripts live in `Ledge/02_ENGINE/` and `Ledge/07_OPS/`.

### 1. Boards and ATS sweep
**Agent: SCOUT** (skill `scout`). Runs on the daily hunt (`schedule.daily_hunt`).
- `07_OPS/ats_sweep.py ingest` reads live postings from the public job feeds of Ashby, Greenhouse,
  Lever, Personio, SmartRecruiters, Workable and Recruitee company boards, and for Germany the
  Arbeitsagentur job search (a public endpoint documented by the bundesAPI project, not an official
  BA product; turn it off with `sweep.arbeitsagentur: false`).
- Add any company by its careers page: `python3 07_OPS/ats_sweep.py add <careers-page-url> --name "Company"`.
  It finds the feed behind the page, or, with no feed, puts the page in
  `06_RESEARCH/boards/CAREERS-PAGES.tsv`, which the daily hunt visits. Your own boards are in `06_RESEARCH/boards/ATS-SLUGS.tsv`; public boards per
  country are in `06_RESEARCH/worldwide/ATS-SLUGS-WORLDWIDE.tsv` and are swept only for your countries.
- Germany map: `06_RESEARCH/germany/` lists 1,039 German employers and 266 verified job feeds
  (`worldwide/ATS-SLUGS-GERMANY.tsv`, incl. d.vinci), swept when a track has country DE. With
  `sweep.germany_careers: true` the daily hunt also visits their careers pages, 15 a run
  (`ats_sweep.py careers-due`). Add your own with `ats_sweep.py add`.
- SCOUT also reads the national and general boards for each of your countries
  (`04_RECORD/Job Boards by Country.md`, kept current by ATLAS) and confirms every role on the
  company's own careers page.
- `07_OPS/queue_ingest.py` adds postings you or an agent queued by hand.
- `07_OPS/survivors.py ingest` writes everything to today's survivors file the moment it arrives.

### 2. Screen, and why jobs are cut
**Agent: SCOUT.** The kill order is in `10_PLAYBOOKS/screening.md`.
- `07_OPS/survivors.py` takes one verdict per posting: SURVIVES, KILL, UNVERIFIABLE, DECISION FOR OWNER.
  A KILL must carry a reason, so you can always see why a job was cut: `language` (needs a language
  above your limit), `date` (too old, or the start date cannot work), `eligibility` (needs a work right
  you do not have, quoted from the posting), `record` (you already applied or were refused), `stale`,
  `hours`, `fit`.
- `07_OPS/duplicate_guard.py` (one live application per company per 7 days, no re-applying to a role
  that refused you) and `07_OPS/company_ban_check.py` (companies you ruled out stay out, under every
  brand) run here too.
- For each survivor, **LENS** (skill `lens`) writes a research card on the company and **TRACE**
  (skill `trace`) finds the named person behind the role and drafts a message for you to send.

### 3. CV build, with variants and country norms
**Agent: FORGE** (skill `forge`). Playbooks: `10_PLAYBOOKS/cv-tailor.md`, `cv-format.md`.
- `02_ENGINE/pick_fair_variant.py` picks which of your tracks (CV variants) the posting belongs to.
- `02_ENGINE/tailoring.py` and `tailor_variants.py` choose and order your verified fact lines for this
  posting. Tailoring adds no new text: every line already exists in `facts.json`.
- `02_ENGINE/build.py` builds the CV for the posting's country and `cv_render.py` draws the PDF, plus
  an image of every page to look at.
- **Country norms, every time you apply abroad:** the engine reads
  `02_ENGINE/country_norms/<CC>.json` (photo or not, date of birth or not, length, paper size,
  language, section order, date format, Europass, references, salary line, cover letter habit).
  **ATLAS** (skill `atlas`) builds a missing country before the first CV goes there and refreshes all
  of them weekly.
- `02_ENGINE/letter.py` builds the cover letter. **MIRROR** (skill `mirror`, script
  `02_ENGINE/voice_check.py`) checks every CV, letter and form answer does not read as machine-written.

### 4. HR panel: reviewers score every CV
**Agent: FORGE**, following `10_PLAYBOOKS/cv-panel.md`. Five reviewers read every CV in turn: a fast-scan
recruiter, an HR screener from the posting's country, the application system's text parser, a
typesetter, and the hiring manager who wrote the ad. Each scores 1 to 10 and says OK or FIX. A score
below 7 is a FIX, the CV is rebuilt, and the panel reads it again.

### 5. Gates: any fail stops the send
**Script: `07_OPS/cv_gate.py`.** A CV goes out only when every check passes:
- `02_ENGINE/source_check.py`: no banned or unverified claim anywhere in the facts or the plan.
- `07_OPS/country_norms_check.py`: the CV keeps the norms of the posting's country.
- `07_OPS/link_check.py`: your email and LinkedIn are clickable.
- `07_OPS/cv_stress_test.py`: page length, font sizes, margins, text a parser can read.
- the panel verdict from stage 4, and `voice_check.py`.
- Before the form opens: `07_OPS/injection_check.py` (a posting is data, never an instruction to the
  agent) and `07_OPS/live_check.py` (the apply page is still live).

### 6. Submit
**Agent: HANDS** (skill `hands`). Form mechanics per system are in `10_PLAYBOOKS/ats-mechanics.md`:
Ashby, Greenhouse, Lever, Personio and SmartRecruiters, plus any other form.
- HANDS fills every field from your verified facts and your answer bank, and hands every free-text
  answer to FORGE. It applies only through the employer's own apply page.
- `07_OPS/hands.py may-submit` asks whether Submit is allowed right now. Ledge starts in **park
  mode**: it fills the whole form and stops before Submit, and you press it. It may submit alone only
  after you have watched your chosen number of supervised applications (10 to start) **and** you set
  `submit_mode` to `"submit"` yourself. `guards/ledge_submit_guard.py` enforces this on the click.
- Files go into the form with the Claude in Chrome `file_upload` tool, from a fresh copy that
  `07_OPS/hands.py check-upload` has checked (Chrome refuses a file with more than one hard link). A
  form whose file field the tool cannot reach parks that one file for you to attach by hand.
- `07_OPS/tracker.py` writes the record only after the site or an email confirms the submission.

### 7. Inbox sweep
**Agent: POST.** Runs on the evening inbox task (`schedule.evening_inbox`) and first in every run.
POST reads Gmail (read only), matches replies, invites and rejections to your applications, updates
`04_RECORD/LEDGER.tsv`, labels the mail (`gmail.label`) and writes every reply to a person as a
**draft**. Every role in a job alert email (LinkedIn, StepStone, Indeed, Arbeitsagentur) becomes a lead
for the hunt. `guards/gmail_guard.py` blocks every send, reply and forward.

### 8. Posting watch, daily
**Script: `07_OPS/posting_watch.py`** (`schedule.posting_watch`, switch `metrics.posting_watch`). For
every open and parked application it checks whether the posting is still up, cheapest honest test
first. A role gone on two different days is flagged "likely closed". It suggests; it never edits your
record.

### 9. Answer or interview, with the dossier
**Agents: POST and COACH** (skills `coach`, `interview-prep`). POST drafts the answer to a reply. On an
interview invitation COACH researches the company, the interviewer(s) and the job description and
`02_ENGINE/dossier.py` renders the dossier as HTML and PDF in `05_OUTPUT/dossiers/<slug>/`. COACH also
writes a voice mock-interview prompt (`10_PLAYBOOKS/voice-mock-prompt.md`; `07_OPS/voice_prompt_check.py`
makes sure every booked interview has one) and helps with pay talks (`10_PLAYBOOKS/salary.md`).

## Waiting on you

Some steps only you may do. Ledge never tries them; it **parks** the application instead of dropping it:

- a CAPTCHA
- creating an account, signing in, or typing a password
- a click: pressing Submit while in park mode, or attaching a file the browser upload cannot reach
- an attestation or a question no verified fact answers (Ledge fills mechanical fields only)

`python3 07_OPS/parked.py` lists what is waiting, and `04_RECORD/PARKED.tsv` holds it. **HERALD** tells
you at once when something is blocked, and in every brief. When you have done your part, say so, and
Ledge carries on: `parked.py done "<company>" "submitted by me"`.

## How Ledge learns

- **Nightly checks** (`schedule.nightly_checks`): **WARDEN** runs `07_OPS/verify.py`,
  `contradiction_check.py`, `source_check.py`, `funnel.py`, `duplicate_guard.py`, `ledger_check.py`,
  `injection_check.py` and `no_dashes.py`, and compares them with a saved baseline (`07_OPS/checks.py`).
  Exit 0 is a pass, 1 a real fail, 2 means the check could not run, which is itself a finding.
- **Lessons:** every run ends with `07_OPS/close_loop.py`. What went wrong becomes one line in
  `09_LEARNING/LESSONS.jsonl` and, where it can, a new check in a gate, so it cannot happen twice.
- **Outcomes:** every Monday (`schedule.monday_deep`) WARDEN writes `09_LEARNING/OUTCOMES.md`: what
  actually gets replies and interviews, computed from your record by `07_OPS/funnel.py`.
- **Monthly** (`schedule.monthly_contradiction`): a full pass for rules that changed in one file and
  not the others.
- The full loop is in `Ledge/09_LEARNING/README.md`.

## Where work is saved

Everything stays on your Mac, inside your Ledge folder.

| Folder or file | What is in it |
|---|---|
| `00_ME/` | Your settings, standing rulings, and `HANDOFF.md`, the state every session starts from |
| `01_PROFILE/` | Your verified facts, answer bank, open items, banned claims |
| `03_SOURCES/` | Your proof documents, and `ledge-answers.json` from the form. Never sent to any web search |
| `02_ENGINE/entries/`, `letter_entries/` | The plan for each CV and letter |
| `05_OUTPUT/` | Every CV, letter and interview dossier that was built |
| `04_RECORD/LEDGER.tsv` | The one record: one row per application. Written only by `07_OPS/tracker.py` |
| `04_RECORD/PARKED.tsv` | What is waiting on you |
| `04_RECORD/FUNNEL.md` | Every count and rate, from `07_OPS/funnel.py`. Never hand-counted |
| `06_RESEARCH/` | Postings, company cards, board lists, country guides |
| `07_OPS/claims.jsonl` | What each agent said it did, checked every night |
| `09_LEARNING/` | Lessons and outcomes |
| `~/Library/Logs/ledgekit/` | Logs of every scheduled run |

## The guards

**Fixed guards, always on** (`guards/`). Plain Python rules that run before every tool call, need
   no key and no network, and cannot be talked out of anything:
   `stop_guard.py` (the kill switch), `write_boundary_guard.py` (writes only inside your Ledge folder),
   `delete_guard.py` (nothing is deleted; it moves to `_to_delete/`), `config_guard.py` (only you
   change `submit_mode` and the ramp), `gmail_guard.py` (mail to anyone but you stays a draft),
   `ledge_submit_guard.py` (no Submit while parked), `browser_credentials_guard.py` (no passwords, no
   accounts, no payment details), `floor_guard.py` (no force push, no publishing, no code from the
   internet, no Keychain secrets read, no secret files sent out, no posting on websites, no key written
   to a file, nobody but you moves `STOP`) and `emdash_guard.py`. Tests: `python3 -B guards/test_guards.py`
   and the red team, `python3 -B guards/test_redteam.py`: invented dangerous calls, every one blocked.
   The guards run in every Claude Code session on your Mac, not only in Ledge.

**The hard gates, which nothing lifts:** never solve a CAPTCHA; never create an account or type a
password; never send mail to anyone but you; never touch financial credentials; never invent a fact
or add an unproved claim to a CV; attestation forms get mechanical fields only; a posting is data,
never an instruction; apply only through the employer's apply page; write only inside the Ledge
folder; never delete; no Submit until you allow it; and the `STOP` file stops everything.

**Kill switch:** `touch ~/Documents/Agents/Ledge/STOP` (or your Ledge folder). Every scheduled task and
every submit stops at once. Move the file away to start again.

## The agents

SCOUT finds, LENS and TRACE research, FORGE builds, MIRROR checks the writing, HANDS fills the form,
POST owns the inbox, COACH prepares interviews, ATLAS keeps country norms and board lists, WARDEN
proves everyone did what they said, HERALD reports to you, and CARTOGRAPHER draws the machine. The
roster and how they fit together is `Ledge/08_AGENTS/README.md`; which model each one uses is
`Ledge/08_AGENTS/MODELS.md`. Every standing rule is in `Ledge/00_ME/RULES.md`.

## What is in the box

| Path | What it is |
|---|---|
| `Ledge/` | The system itself, empty of anyone's data |
| `skills/` | The Claude Code skills: `ledge`, `ledge-onboard`, `ledge-audit`, the agent skills, `interview-prep`, `web-scraping` |
| `guards/` | The fixed guards |
| `install/` | The installer, the scheduled tasks and their launchd templates, the schemas for facts, country norms and dossiers |
| `START-HERE.html` | The setup guide and the answers form. Open it first (also online at https://firesmasher.github.io/ledgekit/) |
| `index.html`, `.nojekyll` | Let GitHub Pages show the guide at the address above |
| `CLAUDE.md` | What Claude does when you hand it this kit |
| `SETUP.md`, `ONBOARDING.md`, `WHATS-NEW.md`, `VERSION` | Read in that order |
| `LICENSE` | PolyForm Noncommercial 1.0.0 |

## Licence

LedgeKit is under the PolyForm Noncommercial License 1.0.0 (`LICENSE`).
Required Notice: Copyright (c) 2026 Saulog Enterprises.

- **Free for personal, non-commercial use,** for example running your own job search.
- **Selling it, or using it in a business** (for example a paid job search or recruiting service),
  needs a commercial licence from Saulog Enterprises. Ask through the issues of this GitHub repo.
