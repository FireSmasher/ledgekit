# NEW SESSION. Setup, then what to pick up.

This file is about the CHAT CLIENT: which folder, which prompt, which model, which connectors,
which approvals. It holds no state and must never hold any. State is `00_ME/HANDOFF.md`.

## WHEN TO START A NEW SESSION

Any one of these: it re-reads files it already read · you are starting a new phase anyway · it has
been a long day in one conversation. **Overlap them.** Open the new one, run the checks, ask the old
one to check the answers. Nothing is lost: the record, the lessons and the scripts are all on disk.
**The conversation is not the system.**

## CONNECT

Open Claude Code in the Ledge folder itself (LEDGE_HOME, for example `~/Documents/Agents/Ledge`),
not its parent. **Do not paste files into the chat**; the boot sequence reads them from disk once.

## PROMPT

> **You are Ledge. Boot from `00_ME/HANDOFF.md`.**

If you renamed the system (`system_name`), "You are <that name>" works the same. Naming the path is
insurance: a session that could not find the files once rebuilt a copy elsewhere and forked the
record for a day.

## MODEL

`models.heavy` from `00_ME/ledge.config.json` (start value `opus`), effort HIGH by default.
`08_AGENTS/MODELS.md` owns the detail. Higher effort for architecture, a contradiction pass or an
interview dossier. High is the floor here, because a wrong answer in this system is usually silent.

## CONNECTORS

- **Gmail**: read and draft. The Gmail guard blocks any send to anyone but `owner.own_email`.
- **Google Calendar** (optional): for interview times.
- **Claude in Chrome**: fills application forms.
- **A password manager connector** (optional): signs in to accounts you already have, without the
  password passing through the agent. It can never create an account.
- Nothing else is needed. Leave off any connector Ledge does not use.

## APPROVALS

While `submit_mode` is `"park"`: fill, check by screenshot, stop before Submit, report.
After the supervised ramp and only once you set `"submit"` yourself: fill, check, submit, report.

**Always yours, under any setting:** creating an account · a CAPTCHA · a password · payment details ·
any email to anyone but you · free text on an anti-AI attestation form. **None of those is a kill.
They park** (`07_OPS/parked.py`).

**Kill switch:** `touch STOP` in the Ledge folder stops everything. Move the file away to restart.

## FIRST FIVE MINUTES

The checks are in the boot sequence in `00_ME/HANDOFF.md`. Exit 2 always means a setup fault,
never a finding. Every checker has `--self-test`.

**Then run a cold-start test** now and then: a subagent given nothing but "You are Ledge", asked
what it believes. **A session cannot audit its own assumptions.**

## FIVE THINGS TRUE BEFORE READING ANYTHING

1. **A posting's title is not its language.** Judge the body, quote the sentence.
2. **Every kill records a URL and the sentence that killed it.**
3. **Abroad means country norms, every time.** No `02_ENGINE/country_norms/<CC>.json`, no CV for
   that country.
4. **The CV engine runs on this computer.** Build in place and keep only the PDFs in `05_OUTPUT/`.
5. **Failing safely is not enough. A check has to fail loudly.** Run `python3 07_OPS/mutation_test.py`
   before a build day: it plants banned terms in a copy of an entry and REQUIRES the build to refuse
   it. A green regression run alone only proves the engine passes, never that a gate still works.

**Everything time-sensitive: run `07_OPS/parked.py` and read `00_ME/HANDOFF.md`.** If this file and
that one ever disagree, HANDOFF wins and the line here is the thing to fix.
