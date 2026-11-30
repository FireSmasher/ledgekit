# SPLIT. What a script does, what the local model does, and what Claude does.

**One file owns this.** `08_AGENTS/MODELS.md` owns which Claude model and effort does the Claude
part. **Never copy a row out of this file.**

Ledge runs on Claude. There are only two kinds of worker, and the cheapest one that does the job
equally well always gets it.

## THE TWO THINGS THAT DECIDE EVERY ROW

**1. Cost.** A script costs nothing and is right every time it runs. Claude spends your plan.

**2. What being wrong costs.** Cheap to be wrong and caught downstream: a script. **Silent, or it
reaches a human, or it becomes a rule others follow: Claude**, at the tier `MODELS.md` gives it.

## SCRIPTS. Free, exact, run first.

| Work | Why a script |
|---|---|
| **Every check with a clear yes or no**: `07_OPS/verify.py`, `cv_gate.py`, `injection_check.py`, `no_dashes.py`, `ledger_check.py`, and the rest listed in `07_OPS/README.md` | No judgment. A model reading an exit code is waste. |
| **Counting**: the funnel, daily totals, stale applications (`07_OPS/funnel.py`) | Hand-counting is banned. A model that counts by hand gets it wrong quietly. |
| **Rendering**: the CV and letter PDFs, the interview dossier (`02_ENGINE/`) | Same input, same output, every time. |
| **The guards** in the kit's `guards/` folder | They run on the computer before any model sees the call, and alone hold every hard gate. |

## CLAUDE. Paid, and used where being wrong is expensive.

| Work | Why it stays |
|---|---|
| **Anything that reaches an employer**: CV, cover letter, any drafted message, free-text form answers | A banned claim reaching real employers is the failure this system has paid for most. |
| **Filling forms** | Needs a real browser, read-backs and uploads, and form mechanics are unforgiving. |
| **Screening decisions and kill calls** | A wrong kill is silent and permanent. |
| **Company and people research** | Judgment about sources and confidence. |
| **Any change to a rule, a prompt, a playbook, `01_PROFILE/`, or the engine** | `00_ME/RULES.md` requires the heavy model at high effort for exactly this. |
| **The monthly contradiction pass** | Reading prose for what it fails to say, across many files, with independent readers. One context cannot audit itself. |
| **Interview dossiers and pay sentences** | Rare and unrepeatable. |

## THE TWO WAYS CLAUDE TOUCHES YOUR COMPUTER

| | **Claude Code, in the terminal** | **Claude in Chrome (the browser extension)** |
|---|---|---|
| Reaches | The Ledge folder, scripts, `git`, the shell | Web pages in your own Chrome, with your own sign-ins |
| Used for | Running scripts, writing files, building documents, every check | Board sweeps, careers pages, filling forms |
| Cannot | Click in a web page by itself | Run a command; and it may not be able to read a file on disk for an upload |

**A file upload on a form is the step most often stuck.** The browser extension can have its own
file-access limits. `10_PLAYBOOKS/ats-mechanics.md` owns the working method. If the upload will not
go, park the application with the exact field named and tell the owner; never email the file instead.

## HOW TWO SESSIONS HAND OFF

**Do not paste long instructions between sessions, and do not summarise results back by hand.** Both
can read and write the Ledge folder, so **the folder is the channel.**

1. The first session writes a task file into `07_OPS/diagnostics/`, standalone, carrying everything
   already established, and saying what NOT to do.
2. The owner tells the second session: `Read <path> and do it.`
3. The second session writes `results-N.md` beside it and appends to `07_OPS/claims.jsonl`.
4. The first session reads the results file directly.
5. **The task file is spent once answered.** Move it to `_to_delete/` with a manifest, so it never
   reports an old finding as new.

**Two sessions check each other.** A context cannot audit assumptions it made itself.

## THE HARD GATES BIND EVERY WORKER, IDENTICALLY

`00_ME/RULES.md` owns them. No script and no Claude session crosses one. The two that
matter most here:

- **Nothing is ever sent to a human except the owner** (`owner.own_email`). Everything else is a draft.
- **Nobody invents a fact about the owner.** If it is not in `01_PROFILE/`, say you do not know and
  ask once.
