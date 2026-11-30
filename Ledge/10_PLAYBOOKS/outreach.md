# OUTREACH. Writing to a named person.

> **PRECEDENCE.** `00_ME/HANDOFF.md`, `00_ME/RULES.md` and `01_PROFILE/` beat this file.
> **Read `01_PROFILE/14-banned.md` before anything goes out.**
> Voice rules are `10_PLAYBOOKS/human-voice.md`. This file is who to write to and why.
> The agent that runs it is TRACE (`08_AGENTS/TRACE/PROMPT.md`).

---

## THE GATE

**NEVER SEND ANYTHING. Draft only.** Gmail drafts, or text in chat for LinkedIn and other platforms.
**Mail may go to `owner.own_email` and nowhere else**; the Gmail guard in `guards/` refuses every other
send. The owner sends every message themselves. This includes connection notes.

**No long dashes. Anywhere.**

**Target list and running log: `06_RESEARCH/outreach-targets.md`**, inside Ledge. Never in `~/Downloads`
or anywhere outside the write boundary.

---

## THE WORKFLOW. Read the profile first, always.

**Never draft from a name alone.** A generic message is worse than no message and it costs the owner
account trust.

**1. Open the profile.** Browser tools (load them with ToolSearch if they are deferred). If only a name
and company are known, search and confirm the match before reading. **Confirm whose account the browser
is signed in as first**: a browser profile signed in as someone else has happened before.

**2. Pull these specifics and nothing else.** Current role, exact title and how long in it. The
company's one-line description in their own words. Their most recent post and what it actually said.
Any career switch, move or unusual jump. Shared ground with the owner, from `01_PROFILE/` only: the same
school, a former employer, a home country or city, a field.

**3. Find the single most specific true thing.** One. **The test: could this sentence be sent to anyone
else in their role?** If yes, go back and read more.

**4. Draft in the register below.**

**If the profile is thin, say so and recommend a blank connection request.** A forced compliment reads
worse than silence.

---

## REGISTER. A good colleague, not a job applicant and not a friend.

Adjust for the owner's seniority (`01_PROFILE/`): a student writing to senior people, and a senior
person writing to a peer, sound different. The rules below hold for both.

**Aim for:** warm, direct, specific, **at most one ask, small enough to answer in a sentence**. Most
people want to help, so a small ask is the default. Leave it out only when a thank-you or the
relationship itself is the point. Short sentences fine. The owner is allowed to sound like a person.

**Avoid:** corporate throat-clearing, flattery, more than one exclamation mark (never doubled
punctuation), "I would like to express my interest", "excited", "passionate", emoji, long dashes, any
contraction on "I" (full forms always, `human-voice.md`).

**Allowed:** "reaching out" and "hope this finds you well". No study backed a ban, and real people use
both.

**Flagged, never a hard ban:** a bare command with no please, let or would ("send it", "tell me"), the
closers "if you need anything else" / "anything else", a bare "I want to" (say "I would like to"
instead), "thanks in advance" on a favour nobody agreed to, and opening by explaining how the owner found
the person. "Could you" is fully allowed.

**Who gets a first name.** Startups and informal sectors: first name from the first message. **Formal
cultures and sectors** (many corporates, small and mid-sized family firms, public bodies and
universities in, for example, German-, French- or Japanese-speaking settings): surname, not first name,
until they use the owner's first name first. The country guide `06_RESEARCH/worldwide/<CC>.md` and the
country norms file (`cover_letter.tone`) say which applies. **Never prefix "Mr", "Ms", "Dr" or
"Professor"** unless the owner rules a greeting form for it in `OWNER-STYLE.md` and the harness rules
(`07_OPS/harness/rules/outreach.json`, if installed) are changed in the same edit. `Good day, Example,`
is correct; `Good day, Dr Example,` bounces off the contract. The greeting word itself never changes.

EXAMPLES, all names invented:

**Too stiff:** *"Dear Ms Example, I am writing to express my interest in connecting with you regarding
potential opportunities at Example GmbH."*

**Too casual:** *"Hey Sam! Love what you guys are building, would be awesome to chat sometime :)"*

**Right:** *"Hi Sam, thank you for coming back to me so quickly last week, that is rarer than it should
be. I am a data analyst in Exampletown and can start in March. I would like to stay connected either way
and see how Example GmbH grows."*

The third one carries a real fact about the exchange, states who the owner is in one clause, and asks
for nothing. Asking for nothing is allowed; a small ask is the default.

**Someone whose post the owner read:** *"Hi Lee, your post on why your team stopped running paid
acquisition made me rethink something I had assumed. I spent last year growing an audience without ads,
so it landed. Following either way."*

**A fellow alum:** *"Hi Alex, we both came out of Example University's analytics programme. I saw you
moved from it into operations at Example Labs. I would like to connect and follow what you are doing, no
agenda."*

**Someone who rejected the owner:** *"Hi Jordan, thank you again for replying properly back in July, most
companies do not. No ask here. I would like to stay in touch as Example GmbH grows."*

---

## WHY WARM BEATS COLD, and it is measured

Granovetter's *Strength of Weak Ties*, tested on LinkedIn by Rajkumar, Saint-Jacques, Bojinov,
Brynjolfsson and Aral across **20 million people over five years**, published in *Science* (2022).
Weak ties beat strong ties for job mobility, **and the effect is strongest in digital sectors.**

**But the curve is an inverted U.** The very weakest ties are not the most useful either. The sweet spot
is the acquaintance who knows *of* the owner. Two consequences:

1. **A rejection from a named person is an asset**, not a closed door. They already know who the owner is.
2. **Pure cold volume is the worst-performing strategy available**, and the most likely to get the
   account throttled.

### Order of operations

1. **Live threads.** Reply well, on time, no request needed.
2. **Named people who replied once, including rejections.**
3. **Alumni of the owner's schools and former employers.** The strongest free accept signal. Use the
   school's alumni directory and careers platform if the owner has access.
4. **People who engaged with the owner's content.** They accept at two to three times cold rates. This
   only exists if the owner posts.
5. Talent and people leads where a role is live or plausible.
6. Founders and hiring managers at small companies (under about 30 people).
7. **Genuine cold. Last, lowest volume, only with a real hook.**

---

## THE HOOKS. Pick ONE per message. Never stack them.

Build the owner's hook list from `facts.json` lines with `verified: true`, and write it here or in
`OWNER-STYLE.md` section 4 with the roles each one fits. The kinds that work, as EXAMPLES:

- **No sponsorship needed**, for a country and contract where that is true
  (`work_authorisation[].needs_sponsorship`). For a small employer it removes cost, delay and legal risk.
  **Never use it where it is not true for that role**: a contract that runs past the owner's permit may
  need sponsorship after all, and `ANSWER BANK.md` owns that rule.
- **A rare, provable public result**, for example an audience number with its platform and time window
  ("1.2 million views in 90 days, zero ad spend"). Decisive for the roles it fits, noise for the rest.
  **Never a lapsed badge, membership or title** (`14-banned.md`).
- **An award or a talk**, for anything communication-facing.
- **A course or project taught with a well-known firm**, described exactly as it was. **Never call a
  course project a client engagement.**
- **A rank or grade exactly as written** in `facts.json`, never rounded up.

---

## LINKEDIN LIMITS

Limits change. **Check the current figure on LinkedIn Help before relying on any of these**, and update
this table with the date you checked.

| Limit | Number (last checked by the system builder, re-check) |
|---|---|
| Connection note length | **200 characters**, spaces and emoji included |
| InMail subject | **200 characters** |
| InMail body | **1,900 characters** |
| Personalised notes, free account | **about 5 per month** |
| Weekly invitations | 100 to 200 depending on account history |
| Safe daily pace | **15 to 20 at most**, never more than 10 in an hour |
| Acceptance rate floor | below **30 per cent**, LinkedIn throttles the account |
| Pending invites | withdraw after 3 to 4 weeks; about 1,500 pending triggers a block |
| Re-invite after withdrawal | blocked for about 3 weeks |
| **The 3 per cent rule** | never invite more than 3 per cent of the owner's first-degree network in a week |

Premium does not raise the invite ceiling. It removes the note cap and adds InMail credits. **Account
trust is what raises the ceiling:** acceptance rate, real activity, no "I don't know this person" reports.

**Never use automation tools** (auto-connect, auto-message or scheduling bots for LinkedIn). An account
with real reach loses more to a restriction than any tool saves.

---

## STRUCTURE AND TIMING

**Connection note, within the platform limit.** One concrete thing about them, one clause about the
owner, and **at most one small ask** if it fits. Its first job is to earn the accept. **No sign-off in a
connection note**: keep the greeting, drop the sign-off.

**After they accept, wait 24 hours**, then one message that **gives before it takes**: an article, an
introduction, a useful observation.

**Sign-off, exactly this shape, no blank line between the lines:**
```
Best regards,
{{OWNER_NAME}}
{{ONE_CREDENTIAL_LINE}}
```
`{{OWNER_NAME}}` is `owner.name`; the credential line is optional, at most one, from `01_PROFILE/`. No
phone, no LinkedIn, no email in the signature. Connection notes carry no sign-off at all.

**CV on first contact:** the owner's choice, recorded in `OWNER-STYLE.md` (a PDF attachment, or a link,
or nothing until asked). Default: attach the PDF on a first email about a specific role, nothing on a
connection note.

**Source line, cold first email or InMail only.** When the recipient never gave the owner the address
(found on a profile, a company page, a directory; not a reply or a referral's forward), add one line
under the sign-off, in its own paragraph:
```
I found your address on [source]. If you would rather not hear from me, reply and I will delete it.
```
Fill `[source]` with where it came from (for example "your company's team page"). It does not count
toward the 120-word target: it is a privacy line, not drafting prose. Data-protection law in many places
(the EU GDPR among them) expects a cold contact to say where the address came from and how to opt out.
Warm threads, replies and referrals carry no line.

**Cold or warm is decided from facts, never self-declared.** Warm: the message is a live-thread reply,
an interview thank-you or a rejection thank-you; or the person was found through a mail thread; or the
address came from a signature already in the owner's inbox. Everything else on email or InMail is cold,
and the line is required. If the outreach harness is installed (`07_OPS/harness/`), its contract enforces
this, blocks the line on a warm message, and bounces a malformed one.

**Greeting.** Email and InMail: `Good day, [First name],` then a blank line, or `Good day,` alone when no
name is verified. LinkedIn notes and messages: `Hi [First name],` or `Good day, [First name],`, the
owner's choice, and `Hi,` or `Good day,` alone when no name is verified. Never Dear, never a guessed name.

**Follow-ups.** Default: nothing chases a silence. Two thank-yous stay: within 24 hours of an interview,
and to a named person who signed a rejection. If the owner wants follow-ups, they rule it in
`OWNER-STYLE.md` with the gap in days, and every follow-up is still a draft.

---

## POSTING. Often the highest-leverage thing an owner is not doing.

Every post turns cold requests into warm ones and costs no invite quota. If the owner has real reach
somewhere else, point it at the professional network.

Topics must be true, specific, the owner's own, and none of them self-deprecating. EXAMPLES of shapes
that work:

- **What a real filter looks like from inside the job search** (for example a language or licence
  requirement), told with the owner's own numbers ("on one day 26 roles screened, 22 dead on one
  requirement"). Few people write this and many live it.
- **A talk or a story the owner already told publicly**, and what happened when they did.
- **Building something from two people to seven** and what owning one side of it taught them.
- **What a big result actually teaches about the method**, written as method rather than a trophy.

**No engagement bait. No "humbled to announce". One post a week beats five in a burst.**

> **BANNED AS POST TOPICS:** anything self-deprecating about a past venture ("closed it when the money
> ran out", "made 80 and sold 10"). **State what was built and stop.** The specifics belong in an
> interview, where they read as honesty.

---

## LOGGING

Append to `06_RESEARCH/outreach-targets.md`: who, tier (the order of operations above), channel, date,
what was said, outcome. **Never into `CLAUDE.md`.**

Weekly: invites sent, accepted, replied. **If acceptance drops below 30 per cent, stop and re-target
rather than pushing volume.**

---

## THINGS THAT WOULD DAMAGE THE OWNER

- Sending anything without their approval.
- Drafting from a name without reading the profile.
- **Guessing an email address.** Only one verified on the company's own site, an imprint or legal notice
  page, or a signature in the owner's inbox.
- Claiming anything on `14-banned.md`.
- **Contacting anyone the owner parked** until a date. Check `06_RESEARCH/outreach-targets.md` for
  "parked until" dates before every run; when the date passes, ask the owner, do not just resume.
- **Re-applying to a company that rejected the owner without a genuinely new reason.** A relationship
  note is fine. A second application is not (`07_OPS/duplicate_guard.py --role`).
- **Contacting anyone at a company in `04_RECORD/COMPANY-BANS.tsv`.**
- **Volume for its own sake.** Twenty good messages beat two hundred generic ones, and the generic ones
  throttle the account.

---

## HOW OUTREACH ADVICE GOES WRONG

An older version of this method lived in a skill and drifted unchecked. What it got wrong, in general
form, so nobody repeats it:

| It did | The truth |
|---|---|
| Offered a lapsed paid badge as a hook to use on strangers | **Banned the day it lapsed.** It had already reached real employers. |
| Suggested self-deprecating post topics about a past venture | **Never about yourself.** |
| Kept the target list in `~/Downloads/` | Outside the write boundary. Now `06_RESEARCH/`. |
