# INTERVIEW PREP. How COACH builds a dossier.

This is the method. The file shape is `install/DOSSIER-SCHEMA.md`, and the agent that runs it is
COACH (`08_AGENTS/COACH/PROMPT.md`). If they disagree, the schema wins for the shape of
`dossier.json` and this playbook wins for the method.

The output is one JSON file, `05_OUTPUT/dossiers/<slug>/dossier.json`, rendered by
`python3 02_ENGINE/dossier.py <slug>` into `dossier.html` and `dossier.pdf` beside it. Then the mock
interview prompt (`10_PLAYBOOKS/voice-mock-prompt.md`), same run, no asking.

This file is Ledge's and can be corrected the moment something is learned. A copy of this method in a
skill would drift with nothing to catch it, so facts never live in skills.

> **PRECEDENCE.** `00_ME/HANDOFF.md`, `00_ME/RULES.md`, `00_ME/OWNER-STYLE.md` and `01_PROFILE/` beat
> this file.
> **`01_PROFILE/14-banned.md` is read before every dossier ships. Every time. No exceptions.**
> COACH runs on `models.heavy`. This is one of the few places where being wrong costs a real job.

---

## STEP 0. WHAT KIND OF INTERVIEW IS THIS. Do this before anything else.

**This is the step that changes outcomes and the one everybody skips.**

Two real failures, kept because they teach the rule:

- A prep was built around technical domain questions. The interviewer's public profile then showed a
  title of "GTM Hiring": a recruiter. The whole brief had to be rewritten.
- The reverse: the interviewer's own email signature read "Working Student, Talent Acquisition". **A
  peer and a filter, not a hiring manager, and the slot was ten minutes.** Reading that one line
  changed the document from "here is your domain competence" to "here are seven short factual answers,
  and stop talking."

**Find the interviewer's function first. Everything below is downstream of it.**

| They are | What is actually being tested | Lead with |
|---|---|---|
| **Recruiter or talent, especially a junior one** | Can the owner fill their checklist and not embarrass them upstream | Motivation in one line, then logistics: start date, hours, location, work authorisation, notice period |
| **Hiring manager** | Can the owner do the work | Domain competence, the closest thing the owner has actually done, named evidence |
| **Founder or senior leader** | Judgement, ambition, will they cope with change | A call the owner made and defended, ownership of an outcome |
| **Future peer** | Will I enjoy working next to this person | Warmth, curiosity, specific questions about their actual day |
| **Panel** | Each member tests their own seat | One line per member: who they are and what they will listen for |

**Duration is as informative as function.** Ten minutes is a screening slot: roughly six or seven
questions at sixty seconds each, and **a long answer actively hurts** because it stops the recruiter
finishing their checklist. Forty-five minutes is a real conversation. Build a different document for
each. The dossier's `answer_lengths_fit` check enforces this.

**How to research them.** Their public work profile (for example LinkedIn) through the browser tools.
Pull only the headline, recent posts and experience; a whole profile page is thousands of tokens of
navigation. **If you cannot find them, say so plainly** (`"found": false` in the dossier). A confident
description of a generic recruiter is worse than "not found", because the owner will act on it. The
honest line is often "could not be found; everything known comes from the invitation's signature."

---

## STEP 1. THE POSTING, FOR THE TASKS, NOT THE REQUIREMENTS

Requirements are a wish list written by committee. **The task list is what the owner will actually do
all day.** Keep the posting close to word for word in the dossier, because postings get taken down
before the interview.

**Find the one task that is hardest for this owner specifically** and write an honest answer for it.
EXAMPLE: chasing customers for late payment is hard for a person who dislikes conflict. The answer that
works turns it into a method: "it goes badly when it is personal and fine when it is a process."
If the owner shared assessments in `01_PROFILE/12-assessments.md`, use them here, never on a CV.

**Then name the two knockouts.** Every posting has a long list and two things that actually decide it:
often one legal or formal gate (a licence, a permit, enrolment, a clearance) and one skill the posting
names with specific tools. **A requirement written twice is the requirement.**

**Check where "nice to have" sits.** If experience the owner lacks is in that block, say so in the
dossier. It is true, and it is genuinely reassuring.

---

## STEP 2. THE COMPANY, AND THE NUMBERS THE OWNER MUST NOT FUMBLE

Not the About page. Find what the company says in results, in press releases, and what its people write
publicly. EXAMPLE: a founder writing "growing this fast comes with chaos, we need someone who can bring
structure to it" is worth more than the whole careers site.

**Pull the facts the owner must not get wrong:** revenue or budget, funding or ownership, headcount,
offices, the latest product or service, what changed in the last six months. For a public body, school
or hospital: who funds it, its size, its latest inspection or annual report. **Getting a number wrong is
worse than not knowing it.** Every fact carries a source id and the date it was read.

**Find the single best fact.** There is usually one thing that answers "why this company" better than
anything the owner could invent. EXAMPLE: management said on the latest results call that it would
reinvest gains into marketing, and the owner is applying to the marketing team. Verifiable, specific,
impossible to fake.

**Write down what NOT to raise.** Every organisation has interesting problems: falling margin, debt,
a division being sold, a bad press story. **All true, all wrong for a ten-minute screen with a junior
recruiter.** Say so explicitly in `things_not_to_say`, or the owner will raise one.

**Read the subtext.** A company that grew from 25 to 70 people in a year has a back office that cannot
cope. That is often why the role exists.

---

## STEP 3. THE OWNER'S OWN MATERIAL, MAPPED. Three cards, not eight.

**Three.** Nobody can deploy eight stories in ten minutes or remember eight under pressure.

Pick from `01_PROFILE/facts.json`, only lines with `verified: true`, and list the fact ids each card
uses (the schema requires it). Prefer **individually attributed** evidence: work the owner did
themselves, credited by name, beats team results. `06-project-evidence.md` is often the strongest and
least used material in the profile.

Rules for choosing, with EXAMPLES of the shape:

- **Match the card to the role family.** A public audience number (EXAMPLE: "1.2 million views in 90
  days, zero ad spend") is decisive for marketing, content and community roles and reads as noise for
  finance or operations. `00_ME/OWNER-STYLE.md` section 4 lists which lines fit which roles.
- **Say the method, not just the number.** Knowing who the audience is and when it is active shows the
  analysis skill; the headline number alone does not.
- **State the scope honestly.** EXAMPLE: market sizing taken from the company's own investor deck is
  cited as theirs, never as the owner's own computation. A course project taught by a firm is a course
  project, never "a client engagement".
- **Foundational skills are called foundational.** A short course with graded projects proves the owner
  can follow a technical conversation; it does not make them an engineer.
- **Grades and ranks exactly as written** in `facts.json` (`as_written`, `rank`), never rounded up,
  never with a bigger cohort than the real one.
- **Never volunteer a weak grade or a low result.** `14-banned.md` (`true_but_risky`) lists them.

---

## STEP 4. THE OPENING ANSWER

"Tell me about yourself" is the only answer worth scripting. **Forty-five to sixty seconds, roughly 120
to 140 words.**

**Structure:** who the owner is now, the one thing they built or changed, one concrete number, the
sentence connecting it to this role, then the friction remover.

**Tune the first clause to the interviewer.** A recruiter gets motivation and logistics. A hiring
manager gets the domain.

**End on the friction remover for this country.** Usually work authorisation, taken word for word from
`work_authorisation[].form_answer` for the interview's country in `facts.json`. If the owner needs no
permit there, say it in one clause ("I can work in the UK without sponsorship"). If a permit or
sponsorship is needed now or later, say plainly what it is and when it applies, the way
`01_PROFILE/ANSWER BANK.md` words it. Never soften it into a maybe, never hide it until the offer. If
work authorisation is not a question at all for this owner and country, end on availability (start
date, notice period) instead.

**Then tell the owner to stop talking.** Write that instruction into the dossier in those words. Most
people want to keep going.

---

## STEP 5. THE HONEST GAPS

**Most owners under-claim.** People call a skill "not real" after finishing graded work in it, or say
they "know nothing" about a topic minutes after solving a case in it. Check the profile before
accepting a gap.

**Every gap gets a three-part answer (`honest_gaps` in the schema): name it plainly, say what the owner
can do instead, offer to close it soon rather than in month two.** Naming it themselves is what makes
it credible.

**Never let the owner bluff. Never let them collapse either.**

A language is often one of the gaps. Use the exact CEFR level from `01_PROFILE/11-languages.md`, with
"no certificate" if there is none. Never one level higher, never "conversational" or "intermediate" as
a stand-in for a level.

---

## STEP 6. MONEY

Run the four step method from `10_PLAYBOOKS/salary.md` in full: country average, then the job
description, then that specific company, then floor, ask and ceiling. The standing answers are in
`01_PROFILE/ANSWER BANK.md` under Pay and `salary` in the config. **A published band means ask near
the top of it. No band means the method.** The floor is never below `salary.floor` for that market.

**Write the exact sentence the owner should say (`money.sentence_to_say`), and tell them to stop after
it.** The common failure is naming a low number unprompted to seem easy to work with. **Put a figure on
what that mistake costs** over the first year or the contract (`money.cost_of_a_low_number`), in the
local currency. Seeing the number is what makes it real.

**Give the deflection too (`money.deflection`)**, because the owner may not manage the number cold:
"What range is budgeted for the role?" is a completely normal question and puts their number on the
table first.

**Warn where pushing is pointless.** Large employers often run a fixed rate for entry roles, interns
and working students, with no negotiation at recruiter stage; many public bodies pay on a published
scale. If a flat figure comes back rather than a range, that is what is happening. Note it, do not push
the recruiter, raise it with the hiring manager or ask where on the scale the role sits.

---

## STEP 7. QUESTIONS THE OWNER SHOULD ASK

Six for a full interview, **two or three for a screen**, and say which to pick.

**Match the question to the person.** Asking a junior recruiter about a company's divestment strategy
wastes the clock and reads as misjudged. Asking them about hours, start date, process and timeline
**helps them fill their form**, which is what they are measured on.

Never generic. Every question specific to this company, this role, this person.

---

## STEP 8. AFTERWARDS

Thank-you within 24 hours. **Under 120 words.** One specific thing from the actual conversation. No
restating the CV.

Greeting and sign-off exactly as `10_PLAYBOOKS/human-voice.md` sets them (`Good day, [First name],`,
then `Best regards,` and `owner.name`, no blank line between). No long dashes, no exclamation marks.

**Draft only. The owner sends it.** Mail to anyone except `owner.own_email` is a hard gate, and the
Gmail guard in `guards/` refuses the send.

Run it through `python3 02_ENGINE/voice_check.py --text` before saving it into `after.thank_you_draft`.

---

## WHERE THE DOSSIER GOES

**`05_OUTPUT/dossiers/<slug>/`**, inside Ledge, where the write boundary allows and where
`07_OPS/verify.py` can prove it exists. Never `~/Downloads` or the Desktop: those are outside the write
boundary.

The pack goes to the owner only when every flag in `checks` is true. Give the owner the full paths of
`dossier.html`, `dossier.pdf` and `mock-interview.txt`.

**Then build the voice mock prompt, same run, no asking:** `10_PLAYBOOKS/voice-mock-prompt.md`.

Then: a `research_written` claim in `07_OPS/claims.jsonl`, the LEDGER row moved to `INTERVIEW`, and
after the interview the outcome logged to `04_RECORD/Application Log.md`. **Never to CLAUDE.md.**

---

## RUNNING voice_check ON A PREP DOCUMENT

**The banned-words check skips `things_not_to_say` only**, because that list quotes banned claims on
purpose. Anywhere else, a banned term is a real failure.

**Do not weaken the checker to stop the noise.** A builder with a weakened banned-terms check once
reported its own output as clean, and a banned claim reached two real employers. **Read each failure and
fix the text.** The AI-tell and long-dash checks still matter and still catch real problems, for
example "it is worth noting" slipping into an answer outline.

---

## HOW PREP DOCUMENTS GO WRONG. Read this before writing a new one.

An older prep method lived in a skill and ran for weeks unchecked, because the monthly contradiction
pass reads the Ledge folder and not the skills folder. What it got wrong, in general form:

| It did | The truth |
|---|---|
| Called a lapsed paid badge or membership a current credential | **Banned the day it lapsed.** It had already gone out on real CVs. Check `14-banned.md`. |
| Used self-deprecating lines about a past venture ("closed it when the money ran out", "made 80, sold 10") | **Never about yourself.** State what was built and stop. |
| Carried a start date that had since been superseded | **Dates come from `facts.json` `availability` only**, never from an older document. |
| Pointed at a profile file that had been split and renamed | Paths come from `01_PROFILE/PROFILE.md`. |
| Wrote the brief to `~/Downloads/` | Outside the write boundary. |

**Most of those were banned claims or stale facts about the owner, in a document written to be said
out loud to an employer.** That is the whole reason this method lives here, in a file the checks read.
