# What is new in LedgeKit v2

New to LedgeKit? You can skip this page: start with "How to start" in `README.md`. This page is for people
who ran v1, and lists what changed.

v2 is about one thing: getting from the kit to your first tailored CV fast, without losing any of
the checks that make the CV good. v2 is also the first version on GitHub, and the trial with its first
real users.

## What changed

1. **START-HERE.html.** One page that opens by itself. It lists what to install (each with a copy
   button and a check), the one install command, and a form for every answer Ledge needs: who you
   are, your goals, tracks, countries, right to work, pay, education, jobs, projects, ventures,
   certificates, skills, languages and your style. It autosaves in your browser and saves everything
   as `ledge-answers.json`. Nothing on the page goes to the internet.
2. **Onboarding reads your answers file.** Put `ledge-answers.json` in `Ledge/03_SOURCES/` with your
   documents. Onboarding imports it, then asks only about gaps, vague answers (one follow-up each) and
   missing proof. About 15 minutes of chat instead of about an hour and a half.
3. **One install command** that works from bash or zsh: `bash install/install.sh`.
4. **No paid add-ons.** Jev (the paid second opinion) and Laya (the local model) are gone. Every rule
   that mattered from them now lives in the fixed guards, in a new `guards/floor_guard.py`, and a red
   team of 58 invented dangerous calls (`guards/test_redteam.py`) proves the fixed guards alone block
   every one.
5. **No Hammerspoon.** Files go into forms with the Claude in Chrome `file_upload` tool. The CV gate and
   `07_OPS/hands.py check-upload` make sure each upload is a fresh single copy, because Chrome refuses a
   file with more than one hard link.
6. **No Homebrew, no extra PDF tools.** Page images and the text a parser sees now come from
   `Ledge/02_ENGINE/pdfview.py`, using the CV engine's own Python packages.
7. **Scheduled tasks start off.** Switch one on, and load it, with one command:
   `bash install/install.sh --task-on daily-hunt`.
8. **Free for personal, non-commercial use** (PolyForm Noncommercial 1.0.0; a business use needs a
   commercial licence from Saulog Enterprises). The `.gitignore` keeps your own answers, documents and record out of
   any copy of this repo.

Kept exactly as it was: the full master profile with a proof rule for every CV claim, tailoring from
verified facts only, country norms, every CV gate, the five-reviewer HR panel and its fix loop, the
board sweep (free public job APIs, no paid scraper), posting watch, inbox reading and drafts, park
mode, the supervised ramp and the STOP kill switch.

## If you had v1: remove Jev and Laya

Only for people who installed v1 (it came as a zip). New users: nothing here applies to you.
If your v1 kit sits at `~/Documents/Tools/LedgeKit`, move it aside first
(`mv -n ~/Documents/Tools/LedgeKit ~/Documents/Tools/LedgeKit-v1`), then get v2 from GitHub as
`README.md` says. Your Ledge folder (`~/Documents/Agents/Ledge`) stays as it is.

Run these in your own Terminal. They move things aside, they delete nothing.

```
launchctl bootout gui/$(id -u)/ai.ledgekit.jevlite-learn
launchctl bootout gui/$(id -u)/ai.ledgekit.laya
mkdir -p ~/ledgekit-v1-removed
mv ~/Library/LaunchAgents/ai.ledgekit.jevlite-learn.plist ~/Library/LaunchAgents/ai.ledgekit.laya*.plist ~/ledgekit-v1-removed/
mv ~/.local/share/jevlite ~/.local/share/laya-venv ~/ledgekit-v1-removed/
claude mcp remove --scope user jevlite
```

Then:

1. **Revoke your TypeSafe key** on TypeSafe's site, and cancel the plan if it renews, so you are not
   charged again.
2. Open Keychain Access, search `ledgekit-jev-typesafe`, and move that item to the Trash.
3. Run `bash install/install.sh` from the v2 folder (`~/Documents/Tools/LedgeKit`). It adds the new floor guard. Then open
   `~/.claude/settings.json` and take out the three entries whose command names `jevlite`
   (a dated backup sits next to the file).
4. In `00_ME/ledge.config.json`, the `jev` block and `models.local_first_pass` are no longer read. You
   may leave them or take them out by hand.

Delete `~/ledgekit-v1-removed` yourself once everything works.
