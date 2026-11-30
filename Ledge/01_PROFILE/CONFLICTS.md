# CONFLICTS. Where two sources disagree, and what needs the owner

**What goes here.** Any time two places say different things about the owner (two files, a file and a
document, the profile and LinkedIn, `facts.json` and a `.md` file), an agent writes it here. Some it
can fix alone; the rest wait for the owner.

**What an agent may fix alone.** Only a mechanical mismatch where one side is plainly a copy of the
other and the source document settles it (for example FORM-FACTS lagging behind the Answer Bank).
**What it never decides alone.** Any fact about the owner where the sources genuinely disagree: a date,
a title, a grade, a level, a permit status. Those go to NEEDS THE OWNER.

**How to write a NEEDS THE OWNER item.** Name every source and what each one says, count how many say
which, give the options, say which one you would pick and why, and say what is blocked until it is
ruled. Then nothing that uses that fact ships until the owner rules.

**Why this file exists.** Wording checks miss real contradictions: two files can say opposite things
in different words and share no text, so a check that matches words passes them both. An agent that
notices two sources disagree must log it here, not trust that a checker will.

`{{LOG}}` marks a slot an agent writes when it finds a conflict; no onboarding question fills it.

An item closes FIXED, RULED or KILLED, the same as `13-open-items.md`. Recording it is not closing it.

---

## FIXED

| # | Date | The problem (both sources, what each said) | What was done | Source that settled it |
|---|---|---|---|---|
| {{LOG}} | {{LOG}} | {{LOG}} | {{LOG}} | {{LOG}} |

## NEEDS THE OWNER

### {{LOG}} (number and short title)

- **Sources and what each says:** {{LOG}}
- **Options:** {{LOG}}
- **Recommendation and why:** {{LOG}}
- **Blocked until ruled:** {{LOG}}
- **Ruling (owner, date):** {{LOG}}

## ARCHIVED, NOT DELETED

Sections moved out of the profile go to `_archive/` with a line here saying what moved, why, and where
the live version now lives. Nothing is deleted.

- {{LOG}}
