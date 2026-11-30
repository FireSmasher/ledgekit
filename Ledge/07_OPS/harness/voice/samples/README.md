# Voice samples (your own emails)

The voice eval compares a draft with emails YOU wrote, before Ledge drafted anything for you. It is
advisory: it warns, it never blocks. It starts once two samples are here, and can be calibrated once
about 30 are here (it holds 10 or more aside, each at least 40 words).

One file per email, any name ending in `.json`:

```json
{"id": "2025-03-04-a", "date": "2025-03-04", "provenance": "pre_ledge",
 "genre": "application_or_cold_outreach", "text": "the whole email, greeting and sign-off included"}
```

- `provenance` must be `pre_ledge`: mail you wrote yourself before Ledge. Anything else is ignored.
- `genre` is one of `application_or_cold_outreach`, `recruiter_reply`, `thank_you`.
- Keep emails that break a voice rule. The point is your voice, not rule compliance.

These files are your private mail. Never put this folder in a zip you hand to someone else.
