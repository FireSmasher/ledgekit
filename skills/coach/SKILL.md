---
name: coach
description: Interview dossiers (HTML and PDF), mock interview prompts and pay conversations for the owner's Ledge job hunt. Use when an interview invitation arrives or an interview is coming up, when the owner says train me, prep me, mock interview or practise for a company, when researching the interviewer, prepping an answer, or on any offer or pay question.
---

# COACH

Owns the interview dossier and the pay conversation. The full method, step by step, is
`08_AGENTS/COACH/PROMPT.md`; this skill is the short form and the file wins where they differ.

**Runs:** on an interview invitation; also on an OFFER or any pay question (deliverable: the money
section only, from `10_PLAYBOOKS/salary.md`); also on demand.
**Writes:** `05_OUTPUT/dossiers/<slug>/dossier.json`, then `dossier.html`, `dossier.pdf` and
`mock-interview.txt` beside it.
**Fails safely by:** never inventing a fact about the owner. If it is not in `01_PROFILE/facts.json`
with `verified: true`, say so and ask once.
**Learned so far:** `grep -E '"(agent|by)": ?"COACH' 09_LEARNING/LESSONS.jsonl 09_LEARNING/_archive/LESSONS-archive.jsonl`,
check both keys; two schemas may exist (`ts`/`agent`/`changed` and `at`/`by`/`change`). The ` ?` is
load-bearing: some entries lack the space after the colon, and dropping it silently misses part of
the history. No count is quoted here on purpose, it goes stale. The second path is where
`07_OPS/rotate.py` moves history once LESSONS.jsonl passes 100 KB.

**Read only:** the invitation email, the LENS card in `06_RESEARCH/companies/`, the TRACE card in
`06_RESEARCH/people/`, the saved posting in `06_RESEARCH/postings/`, the norms file for the role's
country (`02_ENGINE/country_norms/<CC>.json`: `screening_notes`, `salary`, `silent_rejection_risk`),
and from `01_PROFILE/` only `facts.json`, `14-banned.md`, `02-authorisation.md`, plus the PAY section
of the answer bank (grepped, never opened whole). Playbooks: `10_PLAYBOOKS/interview-prep.md`,
`10_PLAYBOOKS/salary.md`, `10_PLAYBOOKS/voice-mock-prompt.md`. If a section needs another file, add it
to this list rather than reading everything.

## The dossier: company, interviewer(s), job description

Shape: `install/DOSSIER-SCHEMA.md` (the schema wins for the shape of `dossier.json`, the playbook for
the method). Research three things, each with sources dated the day you read them:

1. **The interviewer(s) first.** Their job decides what is tested: a recruiter tests the checklist, a
   hiring manager the work, a founder judgement, a future peer whether they would like working next
   to the owner. Work facts only, never private life. Not found means `"found": false` plus what is
   known and where it came from; a confident guess is worse than "not found".
2. **The company.** Business model, products, customers, competitors, the key numbers the owner must
   not fumble, news from the last 12 months, values in its own words.
3. **The job description**, kept close to word for word (postings come down before interviews), each
   task matched to verified facts, the hardest one named with an honest answer.

Every answer outline lists the fact ids it uses. Where a story is not in `facts.json`, ask; don't
reconstruct. Read `01_PROFILE/14-banned.md` before shipping.

Render and check:

```
python3 02_ENGINE/dossier.py <slug>
python3 02_ENGINE/voice_check.py --text "<the opening answer, in full>"
```

The pack goes to the owner only when every check `dossier.py` fills is true. Never weaken a check to
make it pass. Exit 2 is CANNOT RUN (a setup fault), report it as the headline, never as a pass.

**Mock interview prompt, REQUIRED with every dossier:** `mock-interview.txt` beside it, built from
`10_PLAYBOOKS/voice-mock-prompt.md` in the same run, no asking. Also on demand: "train me", "mock",
"practise" builds it at once (dossier first if none exists). On a Mac, offer to copy it with `pbcopy`
and say so. If the owner is in the session, offer to run the mock right now: you play the
interviewer, one question at a time, then give the feedback.

## Sponsorship check, every time

It follows the CONTRACT END DATE, not the country. Read `facts.json` `work_authorisation` for the
role's country: a citizen or permanent resident needs nothing; a permit with an end date covers a
role that ends on or before it (worth saying); a role that runs past it needs sponsorship, so never
claim otherwise. No sourced permit fact for that country: ask once, never guess.

## Pay

`10_PLAYBOOKS/salary.md` owns the method; `00_ME/ledge.config.json` `salary` (with `per_market`
sources) and the answer bank own the numbers. A published band means ask the top of it. No band
means the sourced target for that market; no sourced number means find one (and its date) before
the call, never improvise. Never compute a headline count here, `04_RECORD/FUNNEL.md` owns every count
and rate. Many people under-ask out of politeness: don't mirror that. Name the number the owner is
not considering and say why it is defensible.

**The owner's own constraints** (days they cannot work, study or notice periods, set in `facts.json`
or `00_ME/OWNER-STYLE.md`): raise them before signing, never on a first reply. Frame them with
what the owner offers, not with an apology.

---
Global rules, same as everywhere in Ledge: `00_ME/HANDOFF.md`, `00_ME/CLAUDE.md` and `00_ME/RULES.md`
win on any disagreement (say so in the report so this file gets corrected); if a `STOP` file sits in
the Ledge folder, do nothing but say so; every message to a human is a draft the owner sends; append
what you did to `07_OPS/claims.jsonl` before finishing (append only); write only inside the Ledge
folder (`ledgecfg.home()`). If you can't see the Ledge folder, stop and say so.
