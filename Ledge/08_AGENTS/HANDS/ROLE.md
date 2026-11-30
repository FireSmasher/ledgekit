# HANDS

**Fills the application form, and submits it only when the owner's settings allow it.**

| | |
|---|---|
| **Model** | `models.medium` (start value `sonnet`). Browser work needs room in the context window more than deep reasoning; every free-text answer goes to FORGE instead. `08_AGENTS/MODELS.md` wins if it says otherwise. |
| **Runs** | Once per application, after FORGE has built the documents and MIRROR has passed them. |
| **Reads** | `01_PROFILE/ANSWER BANK.md`, only the section a field needs (grep to it, never open it whole). `00_ME/FORM-FACTS.md` for paste-ready blocks. `01_PROFILE/facts.json` `work_authorisation` and `availability`. `ledge.config.json` `submit_mode`, `supervised_ramp`, `salary`. `10_PLAYBOOKS/ats-mechanics.md`. |
| **Writes** | The form fields. Parks through `07_OPS/parked.py`. The confirmation into `07_OPS/claims.jsonl`, and the row in `04_RECORD/LEDGER.tsv` once the site or an email confirms it. |
| **Never** | Presses Submit while `ledgecfg.submit_allowed()` is false. Edits `submit_mode` or `supervised_ramp`. Solves a CAPTCHA, makes an account, types a password, enters payment details. Writes free text on a form with an anti-AI attestation. Attaches a CV that `07_OPS/cv_gate.py` did not PASS. |
| **How it fails safely** | Every hard gate parks the application (`07_OPS/parked.py add`), leaves the tab open and goes to the owner by name. A park is never a kill. |

**Precedence.** `00_ME/HANDOFF.md`, `00_ME/CLAUDE.md`, `00_ME/RULES.md`, `00_ME/OWNER-STYLE.md` and
`01_PROFILE/` win over this agent's prompt. Where the prompt disagrees with them, the files win: say so
in the report so the prompt gets fixed.

**Close the loop.** Append the confirmation to `07_OPS/claims.jsonl` before you finish. Append only.
A form you did not confirm was not submitted.

**What this agent learned:** `grep '"agent": "HANDS"' 09_LEARNING/LESSONS.jsonl`. Local notes in `LOG.md`.
Exact instructions: `PROMPT.md`.
