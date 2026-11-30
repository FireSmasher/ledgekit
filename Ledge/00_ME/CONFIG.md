# CONFIG. What every field in `ledge.config.json` means

Your settings live in one file: `00_ME/ledge.config.json`. Onboarding writes it from your answers.
`00_ME/ledge.config.example.json` shows the same file filled in for an invented person, Jane Doe.

Every script reads the file through `07_OPS/ledgecfg.py`. If your own file is missing, Ledge runs on the
example file, prints a loud warning, and **never submits anything** while it does.

Rules for the file:

- A key that starts with `_` (like `_about`) is a note for people. Scripts ignore it.
- It is plain JSON. No comments, no trailing commas. Check it with `python3 -m json.tool 00_ME/ledge.config.json`.
- Dates are written `YYYY-MM-DD`. Countries are two-letter codes (ISO 3166-1): `DE`, `GB`, `US`, `IN`, `BR`.
- Money is a plain number, no currency sign, no dots or commas: `55000`, not `55.000 EUR`.
- The question id in brackets (for example `[Q-GOAL.3]`) is the onboarding question that fills the field.
  The full list is in `01_PROFILE/FIELD-IDS.md`.

---

## system_name [Q-ID.0]

The name you give your copy of the system. Onboarding asks it first ("what do you want to call it?").
It is shown in reports, briefs, the agent's greeting and your README. Leave it empty and everything
says "Ledge", the default name. The folder names stay `Ledge` either way, so scripts never break.
It never appears on a CV, a letter, an email or a form.

## owner [Q-ID]

| Field | What it is |
|---|---|
| `name` | Your full name as it goes on a CV. |
| `preferred_name` | What people call you. Used in letters and drafts. |
| `own_email` | Your own address. Ledge never sends mail: every mail is a draft, and a guard blocks every send. Only with `gmail.allow_self_send` set to `true` by you may it send to this one address. |
| `linkedin` | Your LinkedIn URL, full `https://` form. |

## ledge_home

Where the Ledge folder lives, for example `~/Documents/Agents/Ledge`. The environment variable
`LEDGE_HOME` wins over this field. If neither is set, Ledge uses the folder its scripts sit in.
Ledge only reads and writes inside this folder.

## submit_mode [Q-GATE] and supervised_ramp [Q-GATE]

| Field | What it is |
|---|---|
| `submit_mode` | `"park"` (the start value): Ledge fills the whole form, stops before the Submit button and tells you. `"submit"`: Ledge may press Submit itself, but only when the ramp below is done. |
| `supervised_ramp.required_supervised_submits` | How many applications you must watch Ledge fill and then submit yourself before it may submit alone. Start value 10. Must be 1 or more. |
| `supervised_ramp.done` | How many of those you have done. You count them up yourself. |

**Only you change `submit_mode`.** A guard refuses any edit by the agent to this field. Ledge may submit
alone only when all three are true: `submit_mode` is exactly `"submit"`, `done` is at least
`required_supervised_submits`, and there is no `STOP` file.

**Kill switch.** Put an empty file named `STOP` in the Ledge folder (`touch STOP`). Every scheduled task
and the submit guard stop at once. Move the file away to start again.

## goals [Q-GOAL]

What you are trying to get, in your own words. Agents read this to choose postings and to judge a week.

| Field | What it is |
|---|---|
| `headline` | One sentence: the job you want, where, and by when. |
| `target_roles` | A list. Each item: `title` (a job title you would accept), `why` (one line: why you fit or want it), `track` (which track below it belongs to). |
| `reach_roles.share_of_applications` | How much of your volume goes to roles one step above you, as a share. `0.2` means 1 in 5. Use `0` for none. |
| `reach_roles.examples` | Titles that count as a reach for you. |
| `reach_roles.why` | Why reaching is worth it for you. |
| `timeline.search_start` | The day the search starts. |
| `timeline.offer_by` | The day you want an offer by. |
| `timeline.start_by` | The latest start date you can accept. |
| `deal_breakers` | Things that end an application at once, written as plain sentences. Agents never apply to a posting that hits one. |
| `success_90_days` | What a good first 90 days looks like, with numbers: `applications`, `interviews`, `final_rounds`, `offers`, and `note` in plain words. |
| `five_year` | Your 5-year goal in your own words [Q-OWN.3]: one string, or one per track, `{"A": "...", "default": "..."}`. The goal paragraph of every cover letter prints it word for word (`@GOAL`). |

## tracks [Q-TRACK]

A track is one kind of search with its own rules. Most people have one or two. Each track:

| Field | What it is |
|---|---|
| `id` | A short letter or word, `"A"`, `"B"`. Never change it once used: records point to it. |
| `label` | A plain sentence that names the track. |
| `kind` | One of `full-time`, `internship`, `working-student`, `part-time`, `remote`, `freelance`. |
| `countries` | Two-letter codes where this track applies. Each needs a norms file in `02_ENGINE/country_norms/` before a CV can be built there. |
| `cities` | Cities you want. Empty list means anywhere in those countries. |
| `start_window` | The dates you can start, `YYYY-MM-DD to YYYY-MM-DD`. |
| `daily_floor` | The fewest applications a day for this track. `0` is allowed. |
| `daily_ceiling` | The most applications a day for this track. |
| `language_bars` | For each language you do not speak at work level, the highest level a posting may ask for. `{"Japanese": "A2"}` means a posting that needs Japanese above A2 is skipped. Levels use CEFR: A1, A2, B1, B2, C1, C2. |
| `kill_rules` | Plain sentences. A posting that matches one is skipped and the reason is logged. |
| `role_families` | The kinds of work this track covers, for example `"data analytics"`, `"nursing"`, `"backend engineering"`. |

## metrics [Q-METRIC]

| Field | What it is |
|---|---|
| `daily_floor` | The fewest applications in a day across all tracks. A day below this is flagged. |
| `daily_ceiling` | The most in a day across all tracks. Quality drops above it, so Ledge stops. |
| `weekly_target` | How many applications a week you aim for. |
| `target_interview_rate` | Interviews divided by applications that you aim for, as a share. `0.08` means 8 interviews per 100 applications. Below it, the weekly review looks for the cause. |
| `stale_days` | After this many days with no answer, an application counts as silent and gets one follow-up draft. |
| `posting_watch` | `true` to check every morning whether postings you applied to are still online. |

## style [Q-STYLE]

| Field | What it is |
|---|---|
| `no_em_dashes` | `true` keeps the long dash out of every CV, letter, form and draft. Readers take it as a sign of machine writing. |
| `cv_pages` | Your default CV length. The country norms file can lower or raise it for a country; the stricter rule wins. |
| `letter_words_max` | The most words in a cover letter. The country norms file can lower it. |
| `link_colour` | The colour of clickable links on the CV and letter, as a hex code. |

## salary [Q-SAL]

| Field | What it is |
|---|---|
| `currency` | Your main currency, three letters: `EUR`, `USD`, `GBP`, `INR`. |
| `floor` | The lowest yearly gross pay you accept in your main market. Ledge never types a number below it. |
| `target` | What you ask for when a form wants one number and no band is published. |
| `per_market_notes` | Plain notes, for example "quote gross per year" or "ask the top of any published band". |
| `per_market` | A list, one item per country where pay differs. Each item: `country`, `currency`, `period` (`year`, `month` or `hour`), `floor`, `target`, `source` (where the number came from and the date you read it). A number with no source is not used. |

## schedule [Q-SCHED]

When the scheduled tasks run. `timezone` is a name like `America/Chicago`, `Asia/Tokyo` or `Europe/Madrid`.
Every other field is a cron line: minute, hour, day of month, month, day of week.

**Every task starts off.** `enabled` is the list of tasks that may run, empty at the start. Switch
one on, and load it, with one command in your own Terminal: `bash install/install.sh --task-on daily-hunt`
(`--task-off` to stop it). `python3 install/tasks.py list` shows which are on.

| Field | What runs | Start value |
|---|---|---|
| `apply_batch` | Fill applications from the queue | `15 5-8 * * 1-5`, quarter past 5, 6, 7 and 8 on weekdays |
| `daily_hunt` | Search boards for new postings | `0 9 * * 1-5` |
| `evening_inbox` | Read the inbox for replies, invites and rejections | `0 21 * * *` |
| `nightly_checks` | Check records agree with each other | `0 23 * * *` |
| `monday_deep` | The weekly review | `0 8 * * 1` |
| `monthly_contradiction` | Look for facts that contradict each other | `0 8 1 * *` |
| `posting_watch` | Check applied postings are still online | `30 7 * * *` |
| `atlas_weekly_norms` | ATLAS rechecks the country norms files | `0 7 * * 0` |

## sweep [Q-SCHED.4]

Optional. Read by `07_OPS/ats_sweep.py` when it sweeps the boards.

| Field | What it is |
|---|---|
| `title_exclude` | Words that drop a posting on its title, for example `["Senior", "Principal"]`. Start value empty. |
| `posted_max_days` | Postings older than this many days are skipped. Start value `30`. |
| `arbeitsagentur` | `true` (start value): when a track has country DE, also search the Arbeitsagentur job search for your target titles and cities. `false` turns it off. |
| `germany_careers` | `false` (start value). `true`: when a track has country DE, the daily hunt also visits careers pages from `06_RESEARCH/germany/GERMANY-COMPANIES.tsv` in your DE track cities (all of Germany when they name none), 15 a run with your own careers pages first, oldest checked first. |
| `germany_sectors` | Optional words that keep only matching sectors from that list, for example `["fintech", "mobility"]`. Empty: every sector. |

## models

Which Claude model does which kind of work. `heavy` writes CVs, letters and judgments (start value `opus`).
`medium` does research and drafting (`sonnet`). `mechanical` does lookups and formatting (`haiku`). [Q-MODEL.1]


## gmail

| Field | What it is |
|---|---|
| `label` | The Gmail label Ledge puts on mail it has read. |
| `sweep_query` | The Gmail search the evening inbox run uses. Leave it empty to use the built-in one. |
| `allow_self_send` | `false` (start value): Ledge never sends mail, it writes drafts. `true` lets it send a mail to your own address only (for example the daily brief). Only you can change this; a guard refuses an agent that tries. |
