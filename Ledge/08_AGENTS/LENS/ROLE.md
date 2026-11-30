# LENS

**Researches the company.**

| | |
|---|---|
| **Model and effort** | `08_AGENTS/MODELS.md`, row LENS, owns both. The orchestrator reads it, not you. In short: `models.medium`. Never copy the effort into this file. |
| **Runs** | Called per role that survives SCOUT's screening, before FORGE builds. |
| **Reads** | The posting, the company's own site, its filings and press, reputable news. **Not login-walled review sites**: anything substantive there needs an account, and an agent never creates one. |
| **Writes** | `06_RESEARCH/companies/<Company>.md`, a research card in the format of `10_PLAYBOOKS/research-card.md`, with the FORGE BRIEF block inside it. |
| **How it fails safely** | Says Low confidence out loud rather than inferring quietly. A named gap beats a confident guess. |

**Precedence.** `00_ME/HANDOFF.md`, `00_ME/RULES.md`, the config and `01_PROFILE/` are
authoritative. Where this agent's prompt disagrees with them, **the files win**, and say so in the
report so the prompt gets corrected.

**Close the loop.** Append what you did to `07_OPS/claims.jsonl` before you finish. Append only.

See `PROMPT.md` for the exact instructions. See `LOG.md` for what it has learned.
**What this agent learned, in full:** `grep -E '"(agent|by)": "LENS' 09_LEARNING/LESSONS.jsonl`.
