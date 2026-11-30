# Onboarding: setting up your own Ledge

Onboarding turns your answers into your own Ledge, checks that everything works, and then walks you
through one real application with you watching every step. Nothing is sent or submitted during
onboarding.

## The fast way (about 15 minutes of chat)

1. Fill in the form in `START-HERE.html`. Take your time: it saves as you type. Press **Save my
   answers** at the end to get `ledge-answers.json`.
2. Put `ledge-answers.json` and copies of your documents in `~/Documents/Agents/Ledge/03_SOURCES/`,
   with plain names: `passport.pdf`, `degree-certificate.pdf`, `contract-example-gmbh.pdf`. In the form,
   each school, job, venture and certificate has a "proof document" box: type the same file name there.
3. Open Claude Code in your Ledge folder (`cd ~/Documents/Agents/Ledge && claude`) and say
   **"You are Ledge"**.
4. It reads your answers and tells you how many came in, how many are vague and how many need proof.
   Then it asks only about those, in short rounds.

Before or after, connect Gmail (read only) and set up job alert emails: `SETUP.md` sections 3 and 4.
Ledge reads those alerts every day and never sends mail. Careers pages you list in the form's
"Companies" box are added to the daily sweep.

No answers file? Onboarding offers the form first, or interviews you from scratch in about 20 rounds
(about an hour and a half). Stop any time with "stop for now"; everything is saved.

## How it treats your answers

- **It never makes anything up.** Every fact comes from you, or from one of your documents that you
  then confirm. "I don't know" is a good answer.
- **Vague answers get one follow-up.** "I improved sales a lot" gets "by how much, over what time, and
  where is it written down?". That is what makes the CV strong.
- **Every CV claim needs proof.** A line without its document is kept, marked unverified, listed in
  `01_PROFILE/13-open-items.md`, and never printed until you prove it.
- **Your goals come back as numbers** for your yes, for example "15 applications a week, 5 interviews
  per 100, about 10 interviews in 90 days".
- **Never type a password, a key or bank details** into the chat or the form. Ledge never needs them.

Your answers stay in your Ledge folder on your Mac. They are never sent to a web search.

## At the end

1. A one-screen read-back for your yes.
2. The self-test.
3. Country rules: every country you apply to needs a CV rules file (photo or not, length, date
   format and so on). Missing ones are built before any CV goes there.
4. A supervised dry run on one real posting you would truly apply to: screen, country rules, company
   research, a tailored CV and letter from your verified facts, the five-reviewer HR panel, every
   gate, then the form filled. It stops before Submit. You read every line and press Submit yourself.

## After onboarding: you stay in charge

- **Park mode.** Ledge fills each application and stops before Submit. You check it and submit it.
- **The ramp.** After each one you submit, count it up yourself: `supervised_ramp.done` in
  `00_ME/ledge.config.json`, in a text editor. When it reaches your number (10 unless you chose
  another) and you trust what you saw, you may set `submit_mode` to `"submit"` yourself. No agent can
  make that change; a guard refuses it.
- **STOP.** `touch ~/Documents/Agents/Ledge/STOP` stops every task and every submit at once. Move the
  file away to start again.
- **Change an answer later:** say "change my answer to Q-SAL.2" or "redo the experience round".
