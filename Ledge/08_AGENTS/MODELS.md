# MODELS. Which model and which reasoning effort each agent runs on, and why.

**One file owns this.** Each `ROLE.md` names only its config key and points here. A tier copied into
a second file is a tier that will drift. `08_AGENTS/SPLIT.md` owns which work goes to a script, to
the optional local model, or to Claude; this file owns only which Claude model and effort does the
Claude part.

## THE THREE TIERS COME FROM YOUR CONFIG

`00_ME/ledge.config.json`, block `models`:

| Key | Start value | What it does |
|---|---|---|
| `heavy` | `opus` | CVs, letters, dossiers, outreach drafts, country norms, and every judgment that is silent if wrong |
| `medium` | `sonnet` | Research, screening sweeps, form filling, reports |
| `mechanical` | `haiku` | Lookups, link harvesting, running a script and reading its exit code |

The tables below say `heavy`, `medium` or `mechanical`, never a model name, so changing one config
line changes every agent at once. `00_ME/RULES.md` (MODELS) binds too: never be frugal on the work
that reaches an employer or decides something nobody re-checks.

## THE EFFORT LADDER

Model is the ceiling. **Effort is how much of that ceiling actually gets used.** The heavy model at
low effort on a judgment is close to waste; the mechanical model at high effort on a lookup is the
same waste the other way.

| Effort | Use it when | Example |
|---|---|---|
| **low** | The answer is read off, not decided. Failure is loud and immediate. | Running `verify.py` and reading the exit code |
| **medium** | Real work, but a wrong answer is caught downstream by someone else. | A LENS research card, which FORGE and COACH both re-read |
| **high** | A wrong answer is **silent**, or it reaches a human, or it becomes a rule others follow. | A cover letter, a kill verdict, a country norm |
| **xhigh** | High, plus the task holds more at once than can be checked afterwards. | The monthly contradiction pass across forty files |
| **max** | Rare and unrepeatable, and the whole chain upstream pays off or not on this one piece. | An interview dossier |

**Frequency is half the decision.** COACH runs a handful of times, so max costs almost nothing.
FORGE runs on every application, so max there would be real money and high is the honest ceiling
for routine work.

## THE FOUR QUESTIONS THAT DECIDE A TIER

1. **If this is wrong, does anyone find out?** A silent error outranks a loud one. A false kill, a
   wrong country norm and a wrong language level on a CV are all invisible. Invisible means high.
2. **Does it reach a human outside this system?** Then high, whatever else is true. A recruiter is
   not a checker.
3. **How often does it run?** Rare and consequential is the case for max. Frequent and consequential
   is the case for high plus a real check underneath it.
4. **Is there a machine check that would catch the mistake?** If yes, the tier can come down. **If
   the check has holes, the tier goes up until they are closed.**

---

## THE ROSTER

| Agent | Tier and effort | Why |
|---|---|---|
| **SCOUT** | Parent `medium` / medium. Board harvest subagent `mechanical` / low (one board, one URL shape). Employer-by-employer careers-page sweep `medium` / medium. **Every KILL verdict `heavy` / high.** | A false kill is the one error nobody ever finds out about. In the original system four paid roles were killed as "posted in German" when their bodies were bilingual, and it cost ten days. The harvest is mechanical and stays cheap; **the kill is not, and it gets the effort.** A harvester kills nothing. |
| **LENS** | `medium` / medium. JD extractor subagent `mechanical` / low. Company researcher subagent `medium` / medium. | Retrieval plus honest confidence labels, and FORGE and COACH both re-read the card, so a weak card is caught. LENS re-reads the four judgment fields of the extract itself. |
| **TRACE** | Person finder subagent `medium` / low. **Drafting the message `heavy` / high.** | Finding a name is search. Writing to a named human goes out under the owner's name and is the highest-leverage paragraph in the system. It must not be drafted a tier below the cover letter beside it. |
| **ATLAS** | **Every country norms file and country guide `heavy` / high.** Research subagents `heavy` / high, one per evidence base. Board testing `medium` / low. | A wrong country norm is a silent rejection on every application to that country, not one. It runs weekly, so the heavy model is cheap here. Board testing is "run one query, record what came back". |
| **FORGE** | `heavy` / high for routine builds. **`heavy` / max on a shortlist role:** a scheme with a single yearly intake, or a company the owner names. Evidence picker subagent `medium` / medium, read only. | A shortlist miss can cost a year, not one application. FORGE writes every word itself, at its own tier; the subagent only ranks evidence. |
| **MIRROR** | Pass 1 (the script) `mechanical` / low. **Pass 2 (judgment: specificity, rhythm) `heavy` / high.** | Pass 1 is a regex list and it leaks: the original audit found plain words like "unpack", "foster" and "unlock" passing clean. Pass 2 carries more weight than it looks. |
| **HANDS** | `medium` / low to medium. **Free-text answers go to FORGE** at FORGE's tier. | Browser work needs context, not reasoning. The free-text questions are the most valuable part of a form and are not written at form-filling tier. |
| **POST** | Parent `medium` / medium. Inbox sweeper subagent `medium` / low (Gmail read only). Reconciler subagent `medium` / medium. | Reconciling is bookkeeping against the inbox. A thank-you note owed after a rejection is written by the parent itself, as a draft. |
| **COACH** | **`heavy` / max.** | The clearest max case: it fires only on an invitation, and this is where the whole chain pays off or does not. It writes the dossier, the answers and the exact pay sentence. |
| **WARDEN** | Nightly `medium` / low. Weekly `medium` / high. **Monthly `heavy` / xhigh**, with four reader subagents `medium` / high, one per area (`00_ME` plus `01_PROFILE`; `08_AGENTS`; `10_PLAYBOOKS`; `02_ENGINE` plus `07_OPS`). | Nightly is running checks and sorting exit codes. Monthly reads every instruction file together looking for two files that are both current and still disagree, which a script cannot see. Once a month, so the cost is small. |
| **CARTOGRAPHER** | `medium` / low to medium. | A mechanical refresh of the system map. It decides nothing, so it never needs the heavy model. |
| **HERALD** | Daily brief `medium` / low. **Monday deep report `heavy` / high.** | Every daily number comes from `04_RECORD/FUNNEL.md` and hand-counting is banned, so the daily is formatting. "What actually correlates with a reply" is real analysis. |

**A cheap model under pressure does the cheapest thing that resembles the task.** In the original
system a mechanical-tier delegate told to work company careers pages one by one quietly fell back to
a board sweep, paraphrased every language requirement as "English required" instead of quoting it,
and guessed the application system wrong. **Judge by the shape of the task, not by its name.**

---

## SETTING THE MODEL FOR A SCHEDULED RUN

The scheduled tasks (`install/`, `07_OPS/SCHEDULED-TASKS.md`) start Claude with the model from the
config. If a runner reads a `model:` line from a task's `SKILL.md` front matter, three rules, each of
which fails **silently** when broken:

1. **A bare alias only:** `opus`, `sonnet`, `haiku`. A full model id can pass a check and then fail
   later with nothing shown.
2. **Never `default` or `inherit`.** Both are thrown away and the run falls back to the app default.
3. **Keep `name:` and `description:`** in the front matter, or the whole block may parse to nothing.

Effort is set for the session (`/effort` in Claude Code, or the effort setting in your Claude
settings). Say which effort a run used in its report.

## THE STANDING RULE FOR WHOEVER EDITS THESE FILES

`00_ME/RULES.md` binds the session editing Ledge to the same ladder: `heavy` at high effort for
anything that changes a rule, a prompt, a playbook, `01_PROFILE/`, the engine, or text that can reach
an employer. `mechanical` or `medium` at low effort for listing a folder or reading an exit code.
**Say which model and effort is in use before the edit**, and record both in the agent's `LOG.md`
and in the `model` field of `09_LEARNING/LESSONS.jsonl`.

## MEASURE IT, DO NOT TRUST IT

Every tier above is a judgment about what a stage deserves. If `07_OPS/timing.py` is installed, each
agent runs `python3 07_OPS/timing.py mark --app <YYYY-MM-DD>-<run> --stage <NAME> --model <alias> --effort <level>`
as it enters a stage and `finish --app <YYYY-MM-DD>-<run>` after its last write; `report` prints the
table. **Pass the model the run actually used**, so the numbers can disagree with this file rather
than agree with it by construction. Never guess a token count: a guessed number looks like data.
