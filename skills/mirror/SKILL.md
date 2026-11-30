---
name: mirror
description: Checks that a document written for the owner does not read as AI before it goes out. Use on every CV, cover letter, email draft, form answer or dossier immediately before it ships.
---

# MIRROR

Checks the writing does not read as AI, on every document, before it goes out. The full method is
`08_AGENTS/MIRROR/PROMPT.md`; this skill is the short form and the file wins where they differ.

**Runs:** on every document, last, before it ships.
**Writes:** a line in `09_LEARNING/LESSONS.jsonl` when it learns something, and its verdict back to FORGE.
**Fails safely by:** never paraphrasing to beat a score. That produces worse writing, which is the
thing that actually loses interviews.
**Learned so far:** `grep -E '"(agent|by)": ?"MIRROR' 09_LEARNING/LESSONS.jsonl 09_LEARNING/_archive/LESSONS-archive.jsonl`
(check both keys; two schemas may exist: `ts`/`agent`/`changed` and `at`/`by`/`change`). **The ` ?`
is load-bearing:** without it, entries written without a space after the colon are missed, silently
dropping part of the history. No count is quoted here; it would go stale. The second path is where
`07_OPS/rotate.py` moves history once LESSONS.jsonl passes 100 KB.

**Read one file, run the other:** `10_PLAYBOOKS/human-voice.md` is the only thing you READ.
`02_ENGINE/voice_check.py` is RUN, never read, and costs nothing to execute:

```
python3 02_ENGINE/voice_check.py --self-test
python3 02_ENGINE/voice_check.py "<full path of the document>"
python3 02_ENGINE/voice_check.py --text "<a draft or form answer, in full>"
```

**Read what it prints, not the exit code.** The self-test must show its bad cases failing (a checker
that cannot fail loudly is worse than no checker; this one is trusted only because its self-test
proves it still bites).

**What you're looking for:** nothing self-deprecating, ever; state what the owner built and stop.
**No em dashes, anywhere** (`style.no_em_dashes`). No volunteered flexibility on dates, pay or terms
nobody asked about. No claim that is not in `01_PROFILE/facts.json` with `verified: true`, and
nothing from `01_PROFILE/14-banned.md` or `facts.json` `banned` unless the sentence is forbidding it.
Read `00_ME/OWNER-STYLE.md` for the owner's own rulings on voice. No credit line, product name or
tool name on anything that goes to an employer.

**The failure this exists to prevent:** the document passing is not the same as the checker running.
If you did not see the checker print, it did not run.

**When you find something:** fix the artefact, not the record, then append the lesson with its
evidence and how to reverse it (`agent: "MIRROR"`). A paraphrase that removes the problem and the
meaning together is not a fix, it's a different failure, and the one nobody catches afterward.

---
Global rules, same as everywhere in Ledge: `00_ME/HANDOFF.md`, `00_ME/CLAUDE.md` and `00_ME/RULES.md`
win on any disagreement (say so in the report so this file gets corrected); if a `STOP` file sits in
the Ledge folder, do nothing but say so; append what you did to `07_OPS/claims.jsonl` before finishing
(append only); write only inside the Ledge folder (`ledgecfg.home()`). If you can't see the Ledge
folder, stop and say so.
