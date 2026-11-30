# Human voice. The rules MIRROR enforces on every document.

This file is Ledge's own, so it can be corrected the moment something is learned. The machine-checkable
half of it is `02_ENGINE/voice_check.py`. **When you add a rule to one, add it to the other in the same
edit.** A rule written here and missing from the code passes clean; a rule in the code and missing here
surprises everyone.

A recruiter reads two hundred applications. The ones that read like a language model get skimmed and
dropped, not because a detector flagged them, but because a human recognised the shape.

**The owner's voice.** Start from `00_ME/OWNER-STYLE.md` section 6 and the owner's own past writing, if
they shared any. The default Ledge voice is reserved and direct: warmth comes from being useful, not
from enthusiasm. If a sentence would embarrass the owner to say out loud in a quiet room, cut it.

## HARD BANS. `voice_check.py` fails the build on these.

**Long dashes (the em dash). None. Anywhere.** Also no en dash used as punctuation. This is the oldest
standing rule and it is absolute (`style.no_em_dashes` in the config).

**Words and phrases:** delve · leverage (the bare verb as well as leveraging and leveraged) ·
utilise and utilize · realm · tapestry · myriad · plethora · testament to · a nuanced understanding ·
deep dive · unpack · robust · seamless · cutting edge · game changer · at the forefront ·
in today's fast paced world · in an era of · in the ever-evolving · it is worth noting ·
it is important to note · spearhead · foster · harness · elevate · unlock · empower · streamline ·
holistic · synergy · resonate · I am excited to · I am thrilled · I am passionate about ·
perfectly positioned · uniquely positioned · a proven track record · results driven ·
detail oriented · hit the ground running · think outside the box · wear many hats ·
I would love the opportunity · showcase, showcasing, showcased · underscore, underscoring,
underscored (the verb).

**Contractions on "I": none by default.** `I'm`, `I'd`, `I've`, `I'll` are banned; write "I am",
"I would", "I have", "I will" in full, live threads included. Measured on real writing, full forms are
one of the clearest differences between a person and an AI rewrite of the same content. Never add a
contraction to match a casual recipient. (If the owner rules otherwise in `OWNER-STYLE.md`, that ruling
wins and the code list is changed in the same edit.)

**Structures:** "not just X, but Y" (the loudest tell in modern AI prose) · the rule of three
everywhere · opening with a rhetorical question · ending a paragraph by restating its opening ·
"from X to Y" to imply range · starting a sentence with a participle to sound busy · emoji, and the
plain text emoticons that stand in for them (`:)`, `:-)`, `;p`).

**Only three of those seven are machine-checked:** "not just X but Y", the rule of three (a warning
above two) and emoji. **The rhetorical opener, the restated close, "from X to Y" and the participle
opener are yours to catch by eye.** MIRROR Pass 2 exists for this, and knowing which four the machine
cannot see is the whole reason that pass is not optional.

**Tier 2, legal in small numbers, fails above one per 200 words:** moreover, furthermore,
additionally, crucially, notably, ultimately, fundamentally, essentially, arguably, underpin,
pivotal, paramount, vast array, a wide range of, navigate, landscape.

**The word cluster, WARN only, never a fail:** boasts, intricate, testament, tapestry, meticulous,
landscape, fostering, garner, pivotal. None of these alone is banned; **two or more of them together in
one document is the tell.** The evidence is moderate (measured on academic abstracts, not email), so
treat it as a prompt to read the sentence again, not as proof.

## THE FIVE THINGS THAT ACTUALLY MAKE IT READ HUMAN

**1. Uneven sentence length.** AI writes at a steady fourteen to twenty words. People do not. Put a
four word sentence next to a thirty word one. `voice_check.py` warns below a 5.0 word standard
deviation. **Do not chop a sentence short to sound punchy, and do not avoid starting with "I".** Real
writers start with "I" more often than an AI rewrite does. Plain and a little long is a human voice,
not a flaw to edit out.

**2. One specific fact per claim, and make it odd.** Generic is the tell, not vocabulary.
EXAMPLE: "I improved operations" is AI. "I cleaned twelve months of sales records and found the top
twenty products were carrying the old stock" is a person. Numbers that are not round are more credible
than numbers that are: 17.42 beats "over 17". Every such fact comes from `01_PROFILE/facts.json` with
`verified: true`.

**3. Name one real limit precisely.** A letter that claims everything is a letter nobody believes.
EXAMPLE: "My Spanish is B1, so I would be working in English." There is a difference between a limit
and an apology, and only the limit goes in. The exact level comes from `01_PROFILE/11-languages.md`.

**4. Say the thing, then stop.** Most AI paragraphs can lose their first and last sentence and improve.

**5. Write like one person to one person.** If a sentence would work for any employer, it is doing no
work.

## EYE RULES. Not machine-checked. MIRROR Pass 2 and a human read catch these.

- **Open on the specific fact about the recipient, not on the owner.** A first sentence that only
  announces who is writing ("I am a final year student", "I am a nurse with five years...") fails.
  Lead with their post, their move, their reply, or the referrer. **Then**, within the first three
  sentences after the greeting, say who the owner is and why they are writing this person. A courtesy
  opener such as "I hope you are doing well" may sit between the two; self-introduction alone never
  opens the message.
- **One main ask.** A call request states its length ("a ten-minute call"). Detail goes in a link or an
  attachment, never in extra paragraphs.
- **The subject line names the referrer, the shared tie (a school, a former employer), or the concrete
  reason for writing.**
- **An interview thank-you names at least one specific thing from the conversation.** **A rejection
  thank-you has gratitude and an open door, never a request to reconsider, and never feedback asked
  for as if owed.**
- **In a live thread, do not hold a colder register than the other person's**, except the greeting,
  the sign-off and the full-form rule, which never change.
- **Do not add deference because the recipient is senior.** More titles, hedges or apologies than the
  same message to a peer would carry is the tell.
- **Tone beats grammar polish.** A native reader forgives a grammar slip and judges a stiff, stock
  phrase harshly ("please be advised", "kindly", "I am writing to express my interest"). Never "fix"
  tone by making it curt: courtesy stays.
- **Who gets a first name, who gets a surname:** `10_PLAYBOOKS/outreach.md`, REGISTER.

## NEVER SAY IT ABOUT YOURSELF

Nothing self-deprecating on paper. EXAMPLE lines that must never appear: "no full-time experience",
"only 80 units sold", "closed it when the money ran out", "with no negotiation needed". Never volunteer
flexibility on dates, pay or terms unasked. State what the owner built and stop. The specifics belong
in interviews, where they read as honesty. On paper they read as an apology. The owner's own list is
`01_PROFILE/14-banned.md` (`banned.never_about_self` in `facts.json`).

## SIGNATURE HABITS. Every time.

**Greeting:** `Good day, [First name],` then a blank line. Not Hi, not Hello, not Dear (the owner may
rule a different greeting in `OWNER-STYLE.md`; then that one is used everywhere). Surname for large
corporates and cold approaches in formal cultures. **`Good day,` alone when no name is verified. Never
guess a name.**

**Sign-off, exactly this shape, no blank line between the lines:**
```
Best regards,
{{OWNER_NAME}}
{{ONE_CREDENTIAL_LINE}}
```
`{{OWNER_NAME}}` is `owner.name` from the config. The credential line is optional, at most one, taken
from `01_PROFILE/` (EXAMPLE: `MSc Data Science, Example University`, or `Senior Nurse, Example
Hospital`). No phone, no LinkedIn, no email in the signature. Connection notes carry no sign-off at all.

**Subject lines** are short noun phrases naming the specific thing. "Thank you for the direct link in
July" beats "Following up".

**Email around 120 words, a target, not a wall.** It flags a longer draft for a second look; it never
blocks one. Answer the questions asked, in the order asked, first.

**A thank-you sentence is allowed anywhere, including last.** What still gets flagged: a paragraph of
two or more sentences whose only content is thanks. "I hope you are doing well", "reaching out" and
ending on thanks are all allowed: no study backed a ban, and real people use all three. "Excited" and
"not only X but also Y" stay banned.

**At most one exclamation mark, never two marks in a row.** `!!`, `??`, `?!` and `!?` are never
allowed. At most one question mark per email: default the ask to a softened statement ("Please let me
know if...", "I would be grateful if..."); one "would you" question is allowed as the ask. **The
question-mark ceiling is a limit on punctuation, never licence to pack two requests into one sentence.
There is still only ONE small ask.** "Let me know if the role is still open" is one ask; "let me know if
the role is open, and whether this is the right address, and who to send it to" is three asks wearing
one question mark. If a recipient is unverified, pick the single most useful question and drop the
rest, or ask none at all. No ALL CAPS, no "super excited".

**The ask, and its closers.** "Could you" is allowed. Flagged, not blocked: a bare command with no
please, let or would ("send it", "tell me", "just tell me what you need"), and the closers "if you need
anything else" / "anything else". A bare "I want to" is flagged; "I would like to" and "happy to" are
allowed. Do not open a message by explaining how the owner found the person ("I came across your
profile...") unless the sentence names a person or a shared tie.

**Never turn a yes into a maybe.** Yes first, qualifier second, framed as their choice.

## THE CHECK, IN ORDER

1. `python3 02_ENGINE/voice_check.py "<path>"`. Exit 1 goes back to FORGE. **Exit 2 means the checker
   could not run, which is a setup fault and not a finding.**
2. Read the first sentence alone. If it is throat clearing, delete it.
3. Sentence length variance.
4. **The specificity test.** Could this sentence appear in a letter to a different company, unchanged?
5. Read it aloud.
6. Only then, and only on documents a human reads, an AI detector, if the owner wants one.

**Detectors are unreliable and flag non-native English writers worst.** A document that passes 1 to 5
and still scores high goes out anyway. Never paraphrase to beat a score; that produces stilted writing,
which is the thing that actually loses interviews. Log every detector run to
`09_LEARNING/LESSONS.jsonl`. If three months of logs show it never changed a decision, retire the step.

## WRITING IN ANOTHER LANGUAGE

These rules are written for English. If the owner writes applications in another language
(`style` and `languages` in the config and profile say which), the same five principles hold, but the
banned-word list does not carry over word for word. Before the first document in a new language, ask
the owner for two or three of their own messages in it, and add that language's stock phrases here
and to `voice_check.py` in the same edit. Never write a document in a language above the owner's
verified level (see `10_PLAYBOOKS/screening.md`, step 2b).
