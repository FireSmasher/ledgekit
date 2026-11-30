---
name: interview-prep
description: 'Build an interview dossier for the owner of Ledge: research a company, interviewer or job description, prep a "tell me about yourself" answer, find what a hiring manager screens for, build a mock interview prompt, or draft a thank-you note.'
---

# Interview prep

**This skill is deliberately one page: no facts about the owner, no rules, only pointers.** Nothing
checks skills for drift the way the monthly contradiction pass checks the handoff, rules, profile,
engine, agent prompts, playbooks and scheduled tasks. **A skill carrying only pointers cannot
drift.**

Paths are relative to LEDGE_HOME (the environment variable, else `ledge_home` in
`00_ME/ledge.config.json`, else `~/Documents/Agents/Ledge`).

## Do this

**Run COACH: read `08_AGENTS/COACH/ROLE.md` and `08_AGENTS/COACH/PROMPT.md` and follow them.** The
method is in `10_PLAYBOOKS/interview-prep.md`: what kind of interview it is and who the interviewer
is, reading the posting for tasks rather than requirements, which three pieces of the owner's
evidence to use and how to phrase the numbers, the opening answer, the honest-gap answer, the money
sentence (with `10_PLAYBOOKS/salary.md`), the questions to ask, and the thank-you note.

The dossier covers the company, the interviewer(s) and the job description. It is written as
`05_OUTPUT/dossiers/<slug>/dossier.json` in the shape set by `install/DOSSIER-SCHEMA.md`, then
rendered to HTML and PDF:

```
python3 02_ENGINE/dossier.py <slug>
```

The pack goes to the owner only when both `dossier.html` and `dossier.pdf` exist and every check in
`dossier.json` is true. Exit 2 from `dossier.py` is a setup fault: report it as the headline, never
as a finding.

**Every interview also gets a mock interview prompt, same run, unasked:**
`05_OUTPUT/dossiers/<slug>/mock-interview.txt`, built from `10_PLAYBOOKS/voice-mock-prompt.md`.
"Train me", "mock" or "practise" means build it now.

## Read these too, every time

- **`01_PROFILE/14-banned.md`.** Before the dossier ships, every time. The single ban list.
- **`01_PROFILE/PROFILE.md`.** The index; it tells you which one profile file to read. Never read
  that folder end to end.
- **`00_ME/RULES.md` and `00_ME/OWNER-STYLE.md`.** Standing rulings, including the write boundary
  and the owner's preferred interview days and dates they are not available.

## The four things true regardless

1. **Never invent a fact about the owner, never add an unverified claim.** Only facts in
   `01_PROFILE/facts.json` with `verified: true`. If it is not there, say you do not know and ask
   the owner once. A gap is named honestly, never covered.
2. **No long dashes.** Anywhere.
3. **The dossier goes to `05_OUTPUT/dossiers/`**, not `~/Downloads/`. The write boundary is
   LEDGE_HOME, nothing else.
4. **Every message to a human is a draft**, the thank-you note included. Email is sent only to
   `owner.own_email` from the config.

## Model

`models.heavy` from the config (see `08_AGENTS/MODELS.md`). An interview is one of the few places
where being wrong costs a real job.

## If you cannot see the Ledge folder

**Stop and say so.** Do not rebuild a working copy elsewhere, do not write the dossier from memory.
