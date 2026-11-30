# DOSSIER. The input file for an interview prep pack

When an interview invitation arrives, COACH researches the company, the interviewer(s) and the job, and
writes one JSON file: `Ledge/05_OUTPUT/dossiers/<slug>/dossier.json`. Then
`python3 02_ENGINE/dossier.py <slug>` renders it as `dossier.html` and `dossier.pdf` beside it.
The pack is not done until both files exist and the checks at the end pass.

## The four rules

1. **Find the interviewer's job first.** A recruiter, a hiring manager, a founder and a future peer test
   different things. Everything else in the pack follows from who they are and how long the slot is.
   A 10 minute screen gets short factual answers; a 45 minute interview gets stories.
2. **Nothing about the owner that is not in `facts.json` with `verified: true`.** Every answer outline
   lists the fact ids it uses. A gap is named honestly, never covered.
3. **Every claim about the company or a person has a source** with the date it was read. If a person
   cannot be found, say `"found": false` and write what is known and where it came from. A confident
   guess is worse than "not found", because the owner will act on it.
4. **Keep the posting close to word for word.** Postings are taken down before interviews.

## Top level

```json
{
  "schema_version": 1,
  "slug": "example-gmbh-product-analyst",
  "built_on": "2026-11-27",
  "language": "en",
  "interview": {},
  "company": {},
  "role": {},
  "interviewers": [],
  "opening_answer": {},
  "evidence_cards": [],
  "likely_questions": [],
  "honest_gaps": [],
  "money": {},
  "questions_to_ask": [],
  "things_not_to_say": [],
  "logistics": {},
  "after": {},
  "sources": [],
  "checks": {}
}
```

## `interview`

| Key | What it is |
|---|---|
| `stage` | `screen`, `first`, `second`, `final`, `case`, `assessment_centre`, `one_way_video`, `technical` |
| `kind` | who leads it: `recruiter`, `hiring_manager`, `founder`, `peer`, `panel`, `unknown` |
| `format` | `phone`, `video`, `on_site`, `recorded_video` |
| `date`, `time`, `timezone`, `duration_minutes` | when, and how long. The duration sets how long each answer may be. |
| `language` | the language the interview is held in |
| `invitation` | where the invite came from: a short description and the message date, never the full mail |
| `what_is_tested` | one line from the table below |
| `lead_with` | one line from the table below |

| They are | What they are testing | Lead with |
|---|---|---|
| Recruiter or talent team | Can this person pass the checklist without problems | Motivation in one line, then logistics: permit, start date, hours, pay range |
| Hiring manager | Can this person do the work | The closest thing you have actually done, with evidence |
| Founder | Judgement, drive, coping with chaos | A call you made and defended, something you built |
| Future peer | Would I like working next to this person | Curiosity, warmth, questions about their real day |

## `company`

`name`, `website`, `hq`, `countries`, `size` (people), `founded`, `ownership` (listed, private, owned by a fund, public sector),
`business_model` (how it makes money, one or two lines), `products`, `customers`, `competitors`,
`key_numbers` (list of `{label, value, as_of, source}`: revenue, funding, growth, headcount; the numbers
the owner must not fumble), `recent_news` (list of `{date, headline, why_it_matters, source}`, last 12 months),
`values_or_culture` (in the company's own words, quoted), `careers_page`, `sources` (ids).

## `role`

| Key | What it is |
|---|---|
| `title`, `team`, `location`, `work_model` (on site, hybrid, remote), `posting_url`, `posting_saved` | the basics; `posting_saved` is the local copy of the posting |
| `posting_text` | the posting, close to word for word |
| `tasks` | list of `{text, evidence (fact ids), hardest}`. The day-to-day work. Mark the one task hardest for this owner with `hardest: true` and give it an honest answer in `likely_questions`. |
| `requirements` | list of `{text, must, match, evidence}`. `must` is true or false. `match` is `strong`, `partial` or `gap`. |
| `keywords` | the words from the posting the owner should use naturally |
| `pay_band` | `{published, min, max, currency, period, source}`; `published` false when none was given |

## `interviewers` (one item per person)

`name`, `title`, `function` (`recruiter`, `hiring_manager`, `founder`, `peer`, `executive`, `unknown`),
`found` (true or false), `profile_url`, `background` (short, from their own public profile),
`recent_public_posts` (list of `{date, topic, source}`), `what_they_test`, `lead_with`, `common_ground`
(only true things both share, from facts), `sources` (ids). Keep to work facts. No private life, no
family, no guesses about age or background.

## The owner's material

| Key | What it is |
|---|---|
| `opening_answer` | `{text, seconds, facts_used}`. The answer to "tell me about yourself": 60 seconds for a screen, up to 90 for a full interview. |
| `evidence_cards` | three at most: `{id, title, situation, action, result, facts_used, fits_tasks}`. Three is what can be remembered under pressure. |
| `likely_questions` | `{question, why_likely, answer_outline (3 to 5 short points), facts_used, card, seconds}`. Include the hardest task, the motivation question, a gap question and any test the stage implies. |
| `honest_gaps` | `{gap, name_it, instead, close_it}`: say it plainly, say what you can do instead, offer how you would close it soon. |
| `money` | `{country_average, posting_says, company_signal, floor, ask, ceiling, currency, period, sentence_to_say, deflection, cost_of_a_low_number, sources}`. `sentence_to_say` is the exact sentence, then stop talking. `deflection` is a polite way to ask for their range first. `floor` comes from `ledge.config.json` salary, never lower. A published band means ask near its top. |
| `questions_to_ask` | `{question, for_whom, why}`. Six for a full interview, two or three for a screen. Each one specific to this company, role and person. |
| `things_not_to_say` | `{phrase, why, say_instead}`: claims that would be untrue or risky in this interview, taken from `facts.banned` and the honest gaps. These phrases are quoted on purpose, so the banned-words check skips this list only. |

## `logistics` and `after`

`logistics`: `join_link_or_address`, `travel_minutes`, `arrive_by`, `bring` (list), `dress`, `tech_check`
(camera, microphone, quiet room, charger), `documents` (what to have open), `contact_for_problems`.

`after`: `thank_you_draft` (under 120 words, one specific thing from the conversation, no CV repeat,
no long dashes), `send_by` (within 24 hours), `follow_up_on` (date). **It is a draft. The owner sends it.**

## `sources`

List of `{id, title, url, accessed, kind}`. `kind` is `company_site`, `posting`, `filing`, `news`,
`profile`, `review_site`, `other`. Every `sources` field above points to ids in this list.

## `checks` (filled by dossier.py, never by hand)

`facts_verified` (every fact id exists and is verified), `sources_resolve` (every source id exists),
`no_long_dashes`, `banned_clear` (nothing from `facts.banned` outside `things_not_to_say`),
`answer_lengths_fit` (answers fit the duration), `html_written`, `pdf_written`. The pack goes to the
owner only when all are true. Never weaken a check to make it pass: read each failure and fix the text.

After the pack passes, COACH writes the voice mock interview prompt for the same interview in the same
run, and logs the interview in the application record. The dossier stays inside the Ledge folder.
