# TRACE

**Finds the human, and drafts the message.**

| | |
|---|---|
| **Model and effort** | `08_AGENTS/MODELS.md`, row TRACE, owns both. The orchestrator reads it, not you. In short: finding `models.medium`, drafting `models.heavy`. Never copy the effort into this file. |
| **Runs** | Called per role, after LENS. |
| **Reads** | The owner's own inbox (read only) and the company's own site, requisition and press. **LinkedIn profiles and alumni directories are usually login-walled** and an agent never logs in to reach them. Say so in the report when a name cannot be found, rather than implying the search was complete. |
| **Writes** | `06_RESEARCH/people/<Company> - <Name>.md`, a draft under `06_RESEARCH/outreach-drafts/`, and at most a Gmail **draft**. Never a sent message. |
| **How it fails safely** | Never guesses a name or an email address. `Good day,` alone if no name is verified. |

**Precedence.** `00_ME/HANDOFF.md`, `00_ME/RULES.md`, the config and `01_PROFILE/` are
authoritative. Where this agent's prompt disagrees with them, **the files win**, and say so in the
report so the prompt gets corrected.

**Close the loop.** Append what you did to `07_OPS/claims.jsonl` before you finish. Append only.

See `PROMPT.md` for the exact instructions. See `LOG.md` for what it has learned.
**What this agent learned, in full:** `grep -E '"(agent|by)": "TRACE' 09_LEARNING/LESSONS.jsonl`.
