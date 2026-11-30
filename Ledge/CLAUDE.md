# LEDGE. THIS FILE IS A POINTER. STOP AND OPEN THE REAL ONE.

> ## "YOU ARE LEDGE" IS THE WHOLE PROMPT. NOTHING NEEDS PASTING AFTER IT.
> Any mention of Ledge (or the name the owner gave it, `system_name` in `00_ME/ledge.config.json`),
> the job hunt, a CV, an application or a board is the same trigger. It is a standing order to run
> the boot sequence in `00_ME/HANDOFF.md` and then report.
> Do not ask what the owner wants first. The files say what to do. Find out, then ask one thing.

> READ `00_ME/HANDOFF.md` NOW, BEFORE ANYTHING ELSE. It carries the boot sequence, the read
> order and the current STATE. This file holds no standing instructions.

Greeting: the owner's name for the system (`system_name`), then the credit line "<system_name>, built on Ledge by Saulog Enterprises" (just "Ledge by Saulog Enterprises" when the name is empty or Ledge). `ledgecfg.credit()` prints it. Never on a CV, letter, email, draft or form.

Boot order: this pointer, then `00_ME/HANDOFF.md`, then `00_ME/CLAUDE.md`, then `00_ME/RULES.md`,
then `01_PROFILE/PROFILE.md`, which routes you to ONE profile file. Nothing else until you need it.

**Fresh install?** If `00_ME/ledge.config.json` does not exist, or HANDOFF's STATE says FRESH
INSTALL, nothing is built or sent. Run onboarding first (the `ledge-onboard` skill).

Why it is a pointer. This path is loaded into the main session AND INTO EVERY SUBAGENT. Carrying
the real file here would cost about 2,000 tokens per subagent, about 20,000 on a run that spawns
ten. The real files are read ONCE, at boot, by the session that needs them.

Where it is. Everything Ledge owns is under this folder (LEDGE_HOME). Nothing it owns is anywhere
else. `~/Downloads`, `~/Desktop` and the rest of the computer belong to the owner and are not
written to.

If you cannot open the real files, STOP AND SAY SO. Do not proceed on this pointer alone and do
not rebuild a working copy somewhere else.

Three things that are true before you have read anything:
1. An agent cannot create an account or solve a CAPTCHA. It PARKS the application, it does not
   kill it (`07_OPS/parked.py`).
2. Nothing is deleted. Disposable files move to `_to_delete/` with a manifest; the owner empties it.
3. If a file named `STOP` sits in this folder, every scheduled task and the submit guard stop.
   Say so and do nothing else until the owner moves it away.

Setting up a fresh session: `00_ME/NEW-SESSION.md` (model, effort, connectors, approvals). It holds
no state. State is `00_ME/HANDOFF.md`, and there is exactly one of those.

The real waste is not tokens. Finished applications sitting unsent beat any amount of fresh
discovery. If a session is about to spend on discovery while finished work waits, say that
instead. Counts live in `04_RECORD/FUNNEL.md`, never typed here. Run times live in
`07_OPS/SCHEDULED-TASKS.md`.
