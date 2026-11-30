# 14. THE BANNED LIST. One file. Read it before every document goes out.

Everything forbidden lives in this one file, so a ban is never far from the claim it forbids. The
machine copy is `facts.json` `banned`; `cv_gate`, the letter checks and the voice check read it on every
build. Change this file and `facts.json` in the same edit.

**How to fill it.** Onboarding asks `Q-SKILL.5`. After that, add a row every time the owner says "I do
not have that", "that is not true", or "never say that about me", and every time an open item is RULED
"never claim" in `13-open-items.md`.

## TIER 1. NEVER APPEARS. A machine check fails the build.

Skills the owner does not have, levels they have not reached, claims they cannot prove.

| Banned | The truth | Safe phrasing | Id |
|---|---|---|---|
| {{FILL}} | {{FILL}} | {{FILL}} | `Q-SKILL.5` (`banned.never_appears`) |

Always banned, for every owner, whether or not a machine check catches it:

- Any number that is not in a source.
- Any skill not in `09-skills.md`, and any language level higher than `11-languages.md`.
- Any job title other than the one on the contract.
- Long dashes.

## TIER 2. TRUE, BUT ONE SENTENCE FROM A LIE.

Facts that are true only when said carefully. Write the safe way, and the way it turns false.

| Fact | Safe | Becomes a lie as | Id |
|---|---|---|---|
| {{FILL}} | {{FILL}} | {{FILL}} | `Q-SKILL.5` (`banned.true_but_risky`) |

## TIER 3. NEVER SAY IT ABOUT THE OWNER.

Nothing self deprecating, ever. Not "no full time experience yet". Not "only a small project". Not
"it ended when the money ran out". Never volunteer flexibility on dates, pay or terms unasked. State
what the owner built and stop. The details are for interviews, where the owner tells them.

Words the owner never wants used about themselves:

| Word or phrase | Id |
|---|---|
| {{FILL}} | `Q-SKILL.5` (`banned.never_about_self`) |
