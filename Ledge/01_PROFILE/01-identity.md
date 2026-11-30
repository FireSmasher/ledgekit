# 1. IDENTITY

**What goes here.** Who the owner is on paper: legal name, the name used on a CV, contact details,
address, links, photo, relocation. Diversity answers do NOT go here; they live in `ANSWER BANK.md`
under Personal and identity questions and are never printed on a CV.

**How to verify.** The legal name, date of birth and nationality must match a passport or national ID
held in `03_SOURCES/`. Everything else is the owner's own statement, dated. Copy the name letter for
letter from the document, including accents and middle names.

**Sourcing.** Each row names its proof in the Source column. Keep `facts.json` `identity` in step in
the same edit.

| Field | Value | Status | Source | Id |
|---|---|---|---|---|
| Full legal name, as on the passport | {{FILL}} | | | `Q-ID.1` |
| First name | {{FILL}} | | | `Q-ID.2` |
| Last name | {{FILL}} | | | `Q-ID.2` |
| Name on a CV | {{FILL}} | | | `Q-ID.3` |
| Preferred name (what people call the owner) | {{FILL}} | | | `Q-ID.4` |
| Pronouns (optional) | {{FILL}} | | | `Q-ID.5` |
| Own email (the only address Ledge may send to) | {{FILL}} | | | `Q-ID.6` |
| Phone, with country code | {{FILL}} | | | `Q-ID.8` |
| LinkedIn URL | {{FILL}} | | | `Q-ID.9` |
| GitHub, portfolio or website | {{FILL}} | | | `Q-ID.10` |
| Street | {{FILL}} | | | `Q-ID.11` |
| Postcode | {{FILL}} | | | `Q-ID.11` |
| City | {{FILL}} | | | `Q-ID.11` |
| Region | {{FILL}} | | | `Q-ID.11` |
| Country, and two letter code | {{FILL}} | | | `Q-ID.11`, `Q-COUNTRY.1` |
| Date of birth (printed only where the posting's country norms expect it) | {{FILL}} | | | `Q-ID.12` |
| Place of birth | {{FILL}} | | | `Q-ID.13` |
| Nationality or nationalities | {{FILL}} | | | `Q-ID.14` |
| Headshot file in `photo/`, or none | {{FILL}} | | | `Q-ID.15` |
| Driving licence and class | {{FILL}} | | | `Q-ID.16` |
| Willing to relocate, and where | {{FILL}} | | | `Q-ID.17` |
| Signature image, for countries that expect a signed CV | {{FILL}} | | | `Q-ID.20` |
| Town used when dating a signed CV | {{FILL}} | | | `Q-ID.20` |

## Rules

- One name everywhere. If the owner has a nickname, it goes in Preferred name only, never on a CV
  unless the owner says so in Name on a CV.
- Which links are clickable on a CV is set in `facts.json` `links[].show_on_cv`. Default: email and
  LinkedIn only.
- A photo and a date of birth follow `02_ENGINE/country_norms/<CC>.json` for the posting's country.
  Where the norms say none, none is sent, even if a form offers the field.
- If the owner moves, change Address here, in `facts.json` and in `00_ME/FORM-FACTS.md` in one edit.
