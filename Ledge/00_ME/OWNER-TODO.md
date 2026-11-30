# OWNER TODO. The one-time setup only you can do.

This is a setup checklist, not a live list. **What is waiting on you day to day lives in
`00_ME/HANDOFF.md`, "WAITING ON THE OWNER", and only there.** Tick a line here when it is done; once
every line is ticked, this file is finished and stays as a record.

## 1. Install (once)

- [ ] Run `bash install/install.sh` from the LedgeKit folder. It puts the Ledge folder in place, the
      skills, the fixed guards from `guards/` and the scheduled task templates. Read what it prints.

## 2. Onboarding (once, about 15 minutes of chat)

- [ ] Open Claude Code in the Ledge folder and say "You are Ledge". Onboarding starts by itself.
- [ ] Answer every question. "I don't know" is a fine answer: it goes to
      `01_PROFILE/13-open-items.md` and is asked again later, never guessed.
- [ ] Read back `00_ME/ledge.config.json` (`python3 -m json.tool 00_ME/ledge.config.json`).

## 3. Proof documents

Put a copy of each in `03_SOURCES/`. A fact marked (proof) in `01_PROFILE/FIELD-IDS.md` stays
unverified, and off your CV, until its document is there.

- [ ] Passport or ID page
- [ ] Work permit or visa, for every country where you need one
- [ ] Degree certificates and transcripts
- [ ] Language and other certificates
- [ ] A recent headshot in `01_PROFILE/photo/`, if any country you apply to expects one

## 4. Your work-permit facts

- [ ] Write `01_PROFILE/02-authorisation.md` with your own verified facts: what you may do, where,
      until when, with the source document named. Ledge never works these out from the web. If a
      rule is unclear, check it with the authority or an adviser, then write it down.

## 5. Connectors

- [ ] Gmail connected (read and draft). Send is blocked to anyone but your own address.
- [ ] Claude in Chrome installed and allowed on the job sites you use.
- [ ] Optional: Google Calendar, a password manager connector.

## 6. Scheduled tasks

- [ ] Check the times in `ledge.config.json` `schedule` and your `timezone`.
- [ ] Load them as `install/install.sh` explains. Each task checks for the `STOP` file first.

## 7. The supervised ramp

- [ ] Watch your first applications being filled. Check each one, then press Submit yourself.
- [ ] After each one, count it up yourself in `supervised_ramp.done` in `ledge.config.json`.
- [ ] When `done` reaches `required_supervised_submits` (start 10) and you trust what you saw,
      set `submit_mode` to `"submit"` yourself. No agent can change it for you.
- [ ] Know the kill switch: `touch STOP` in the Ledge folder stops everything. Move it away to restart.
