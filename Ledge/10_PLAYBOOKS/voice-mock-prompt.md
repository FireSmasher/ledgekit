# VOICE MOCK PROMPT. How COACH builds the paste-ready mock interview prompt.

**Standing rule:** every interview gets one, built automatically with the dossier, and on demand
whenever the owner asks ("train me on X", "mock interview", "practise", "voice prep"). The owner pastes
it into any chat app with a voice mode (or a separate Claude chat) and practises out loud.

A good prompt runs to about 3,000 words. Every fact in it comes from the new dossier
(`05_OUTPUT/dossiers/<slug>/dossier.json`), never from memory and never from an older prompt.

## WHEN

| Trigger | Action |
|---|---|
| Interview invite logged (LEDGER status `INTERVIEW`) | Build the dossier, then this prompt, in the same run |
| The owner asks to train, practise or mock | Build it now; build the dossier first if none exists |
| Boot finds a booked interview with a dossier but no `mock-interview.txt` | Build the missing prompt before other work |

## WHERE

`05_OUTPUT/dossiers/<slug>/mock-interview.txt`, beside `dossier.html` and `dossier.pdf`. Plain `.txt`,
so it pastes clean. If an interview has more than one round, add the round date to the name:
`mock-interview-<YYYY-MM-DD>.txt`.

## THE PROMPT, IN THIS ORDER (every slot REQUIRED)

1. **Opening:** who the model is (a coach first, then the interviewer), the interview date, time and
   timezone, length, round, role, interviewer name. The three parts named. The hard rules: never invent
   a fact about the owner, no long dashes, simple words, prefer primary sources (the company's own
   pages, filings, the posting) over encyclopedias and aggregators, never send or post anything.
2. **PART A, RESEARCH FIRST.** A numbered list of URLs to read: the posting, every page the invitation
   or booking mail links to (handbooks, prep guides, team pages; flag any nobody has read yet as most
   important), the careers page (values, hiring process), the about page, the newsroom and the latest
   funding or results release, news from the last 60 days, the interviewer and likely teammates, the
   tools named in the ad (for example a CRM or an analytics tool), and any permit, licence or
   hours rule the role touches. Then: report Confirmed / Changed / New / Could not check, and wait.
3. **WHAT I ALREADY KNOW:** the company (a plain example of the product, numbers with dates, founders
   or leadership, funding or ownership, offices, customers, competitors), their values and hiring
   process quoted, the interviewer and team (mark every unverified item "not verified"), the role's
   task list and requirements, the owner's facts (current role or studies, work authorisation and
   hours for this country from `01_PROFILE/02-authorisation.md`, language levels from
   `01_PROFILE/11-languages.md`, availability and dates the owner cannot do, the pay plan from
   `10_PLAYBOOKS/salary.md` and the dossier's `money` block), the owner's stories mapped to the tasks
   (from the dossier's `evidence_cards`, each one true and sourced), the never-say list (from
   `01_PROFILE/14-banned.md` plus anything the dossier marked unverified), the opening answer, and the
   owner's questions for them.
4. **PART B, VOICE MOCK.** The model plays the interviewer. One question at a time, turns under 25
   seconds, no lists read aloud, no coaching mid-interview, one follow-up push on a vague answer,
   interrupt an answer past 90 seconds, ignore transcription errors (list the owner's own names,
   company names and tools that a speech-to-text app often gets wrong). The run order matches the real
   round's length. A question pool of 15 or more covering: why us, the gap, each core task, one per
   company value, availability and dates, language, a judgement scenario tied to the role's real work,
   pay. Then the owner's questions, then the close.
   **BUSINESS DRILL, REQUIRED.** At least 5 questions that test the company, not the owner: walk me
   through what happens after a customer buys or sends a request, step by step, with the real terms;
   who are our customers and which new group could we sell to; which numbers show a customer is
   succeeding; what would you check before a first meeting with a prospect or a new case; who decides
   at a big customer. Run them as a guided case: the interviewer pushes and hints, as a real one does.
   This is the part a mock most often skips, and real interviewers can spend most of the slot on it.
   Adjust the wording to the field (a hospital, a school, a lab and a software firm all have a "how
   does the work flow, step by step" question). Add a rule for the owner: when unsure, think aloud
   ("I would guess two steps here..."), never apologise.
5. **PART C, FEEDBACK.** Per question: what the owner said in one line, a score of 1 to 5 on true,
   clear, specific, length, fit, and one exact better sentence. Then every never-say breach quoted,
   filler words, the three strongest and three weakest answers, the one fix before the interview, a
   re-run offer on the weakest three, and a thank-you draft (rules in `interview-prep.md` STEP 8;
   draft only, the owner sends it).

## LANGUAGE

The mock runs in the language the interview is held in (`interview.language` in the dossier). If that
is not the owner's strongest language, say so in the opening and keep every answer at the owner's
verified level: a mock that coaches the owner to sound more fluent than they are sets up a false claim.

## BEFORE HANDING IT OVER

- `python3 02_ENGINE/voice_check.py` over the opening answer, as for the dossier.
- No long dashes: `python3 07_OPS/no_dashes.py "<the file>"` must pass.
- Every fact in the prompt traces to the dossier; every person and company fact carries its source.
- On a Mac, `pbcopy < "<the file>"`, then tell the owner in chat: it is on the clipboard, paste it into
  the voice chat, the file's full path, and the three parts. Give the steps in chat, never "open the
  file and read the instructions".
- If the owner is in the session, offer to run the mock right now in chat instead.
