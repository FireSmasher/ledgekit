# CONTEXT HYGIENE. What not to create.

**The rule is in `00_ME/RULES.md` (search for "State the rule, not the story"). This file is how to obey it.**
`07_OPS/tidy.py` finds what already went wrong. This file stops it happening again.

**Every token spent on something that does not change a decision is a token not spent on the work.**
A long instruction file does not fail loudly. It gets skimmed, and the rule you needed is the one that
was lost in the noise.

---

## NEVER CREATE A SECOND OF THESE

**One handoff.** `00_ME/HANDOFF.md`. Overwrite its STATE section.
**One lessons ledger.** `09_LEARNING/LESSONS.jsonl`.
**One claims ledger.** `07_OPS/claims.jsonl`.
**One record of applications.** `04_RECORD/LEDGER.tsv`.

**No session brief. No continuation prompt. No session starter. No status file. No scan report.**
In the system this kit came from, three handoffs once existed at the same time and contradicted each
other and the rules. It happened again one day after the rule was rewritten, and again that evening as
a file called `START HERE.md`. **If you find yourself writing a better launcher, edit the handoff.**

## NEVER LEAVE A STRAY BACKUP

**Supersede in place. The file is the record.** A leftover `.bak` is a second answer to the same
question, and the next session cannot tell which one is live. A 24 KB `HANDOFF.md.bak` once sat beside
the real handoff for three days.

**If you need the old text, quote it in the replacement**, in one line, saying what changed and when.
That is what a pointer costs. A whole second file is not a pointer.

A backup made on purpose just before an edit is fine, as long as it has a dated name and moves to
`_to_delete/` once the edit is checked (see DELETION below).

## NEVER WRITE A PROGRESS NOTE

**What you did goes in the agent's `LOG.md`, as one row.** Not a new file, not a dated markdown note,
not a summary of the session.

**"What I did today" helps nobody tomorrow.** It is the most common thing an agent creates that no
later run ever uses, and it is read into context every time something searches the folder.
The exception is a **behaviour change**, which goes to `LESSONS.jsonl` with evidence and a way to undo it.

## NEVER READ A LEDGER END TO END

`04_RECORD/Application Log.md`, `07_OPS/claims.jsonl` and `09_LEARNING/LESSONS.jsonl` grow every day.
After a few months each one is over 100 KB. **Search them with `grep`. Never open one whole.**
WARDEN reads `claims.jsonl` every night, which is the largest repeated context cost in the system, so
it reads only the newest rows.

**Ledgers rotate, they are never deleted.** Each month, the closed part moves to a dated archive and the
active file keeps the current month (`07_OPS/rotate.py`). The archive stays on disk and stays readable.

## NEVER CREATE A DATED FILE FOR A NOTE

A date in a file name is right for a **real artefact**: a CV that went to a company, a survivors list
a run produced, an archive of a rotated ledger. **It is wrong for anything you wrote to remember
something.** `Scan Report - 17 August.md` is the shape to avoid.

## BEFORE YOU WRITE ANY NEW FILE, ANSWER THIS

**Does a file already own this question?** Then edit that one. Nearly always, one does.
**Will anything read it next week?** If not, do not create it.
**Is it a fact, or a procedure?** A fact about the owner belongs in `01_PROFILE/` (and `facts.json` if a
CV may use it). A procedure belongs here, in `10_PLAYBOOKS/`. **Neither belongs in a `CLAUDE.md`**, which
is kept short because every subagent pays for it on every request.

## PUSH THE HEAVY READING INTO A SUBAGENT

**A subagent has its own context window. Only its final answer comes back.** Measured in the system this
kit came from: one research subagent spent about **134,000 tokens** across 29 tool calls and returned
about **5,000**. The main thread never saw the fetched pages or the failed links.

**Never sweep boards, crawl the web, or read a long document in the main thread.**
**But a subagent's verdict is a lead, not a verdict.** Re-read the deciding line on the source (the
language line, the location, the work-permit line) before building anything. And note that **a
`CLAUDE.md` in the folder is loaded into every subagent too**, so a line there is paid once per spawn,
not once per session.

## DELETION

**Disposable notes go.** Backups, session logs, scan reports, status files, continuation prompts,
dated note files, duplicates.
**Ledgers never go.** `LESSONS.jsonl`, `claims.jsonl`, `Application Log.md`, `FUNNEL.md`, `LEDGER.tsv`.
They carry evidence, ways to undo, and the record of what was actually sent. They rotate.

**No agent deletes. A guard blocks `rm`.** Move the file to `_to_delete/<date>-<reason>/` with a
`MANIFEST.md` naming what you checked each file against, **and tell the owner, because emptying that
folder is the owner's step.** **Same disk only:** a move from one disk or synced folder to another
copies instead of moving, **and still reports success.**

## THE ONE-LINE TEST

**Would removing this line cause a wrong decision on a typical run?**
If no, it does not go in a file that is always loaded. That is the whole playbook.
