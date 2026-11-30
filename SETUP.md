# Setup

About 20 minutes. `START-HERE.html` has the same steps with copy buttons; this is the plain version.
Run every command in your own Terminal window unless a step says "in Claude Code". The installer
changes your Claude Code settings, which the guards rightly refuse to let an agent do.

## 1. What you need

Mac only for now (Windows comes later only if many people ask). You need a **paid** Claude plan, Pro
or Max: Claude Code does not run on the free plan. This is the v2 trial, so tell us on GitHub if a
step does not work.

| Thing | Check it works |
|---|---|
| A Mac (Apple chip or Intel) | |
| Claude Code, signed in with a Pro or Max plan | `claude --version` |
| Python 3.10 or newer | `python3 --version`. The Mac's own is 3.9, too old: install Python from python.org/downloads/macos, then double-click Install Certificates.command in the Python folder |
| git | `git --version`. Missing? `xcode-select --install` |
| Google Chrome with the Claude in Chrome extension, connected | in Claude Code: `/chrome` |
| The Gmail connector, on the account you apply from | on claude.ai: Settings, Connectors, Gmail. Then in Claude Code: `/mcp` lists it |

The CV engine's three Python packages (fpdf2, pdfplumber, pypdfium2) are offered by the installer.

## 2. Get the kit, then install

Get the kit from GitHub into `~/Documents/Tools/LedgeKit`:

```
mkdir -p ~/Documents/Tools && git clone https://github.com/FireSmasher/ledgekit.git ~/Documents/Tools/LedgeKit
```

No git? On https://github.com/FireSmasher/ledgekit press **Code**, then **Download ZIP**, double-click
the zip in Downloads if it is not a folder yet, then
`mkdir -p ~/Documents/Tools && mv -n ~/Downloads/ledgekit-main ~/Documents/Tools/LedgeKit`.

The easy way from here: `cd ~/Documents/Tools/LedgeKit && claude "set me up"` and paste the setup
prompt from the guide. Claude runs the installer for you. The plain way is this:

```
cd ~/Documents/Tools/LedgeKit
bash install/install.sh
```

It asks before each change and is safe to run again. It:

1. checks Python and Claude Code,
2. puts your Ledge folder at `~/Documents/Agents/Ledge` (choose another place with
   `LEDGE_HOME=/other/place bash install/install.sh`), never overwriting your files,
3. offers to install the three Python packages,
4. copies the skills to `~/.claude/skills` and the guards to `~/.local/share/ledgekit`,
5. asks, then adds the guards to `~/.claude/settings.json`, with a dated backup first. **Say yes.**
   Without the guards the hard gates are only advice,
6. loads no scheduled task (they all start off),
7. runs the self-test and opens `START-HERE.html`.

## 3. Gmail, read only

Ledge reads your mail: replies, interview invites and job alert emails. It writes drafts. It never
sends, replies or forwards; `guards/gmail_guard.py` blocks every send.

1. On claude.ai: Settings, Connectors, Gmail. Connect the account you apply from.
2. In Claude Code, type `/mcp`. Gmail must be in the list.

## 4. Job alerts into that Gmail

Ledge reads job alert emails and turns every role in them into a lead. That is how it covers LinkedIn
without scraping it: LinkedIn blocks bots and scraping can get an account restricted. Use the job
titles and cities from your answers in each alert.

- **LinkedIn:** linkedin.com/jobs, search a title and a city, turn on **Set alert**, choose Daily and
  Email. One alert per title and city.
- **StepStone (Germany, Austria, Belgium):** search, then **Save search** or **Job alert**, Daily.
- **Indeed:** search on your country's Indeed, then **Get new jobs for this search by email**.
- **Arbeitsagentur Jobsuche (Germany):** arbeitsagentur.de/jobsuche, search, sign in, then save the
  search as a **Suchauftrag** with email.
- **Companies you want most:** on their careers page, sign up for job alerts where offered, and add
  the page to Ledge: `python3 07_OPS/ats_sweep.py add <careers-page-url> --name "Company"`.

## 5. Your answers

1. Fill in the form in `START-HERE.html` and press **Save my answers**. You get `ledge-answers.json`.
2. Put it in `~/Documents/Agents/Ledge/03_SOURCES/`, with copies of your documents (CV, passport,
   permits, degrees, transcripts, contracts, reference letters, certificates), named plainly, for
   example `passport.pdf`.

## 6. Onboarding

```
cd ~/Documents/Agents/Ledge && claude
```

In Claude Code, say **"You are Ledge"**. Onboarding imports your answers, asks only about gaps and
proof, then builds one real application with you watching. See `ONBOARDING.md`.

## 7. Switch on what should run by itself (optional)

Nothing runs on a timer until you say so. One command switches a task on and loads it:

```
cd ~/Documents/Tools/LedgeKit
bash install/install.sh --task-on daily-hunt
```

Use `--task-off` to stop one. `python3 install/tasks.py list` shows them all: apply-batch, daily-hunt,
evening-inbox-brief, nightly-checks, monday-deep-pass, monthly-contradiction-pass, posting-watch,
atlas-weekly-norms. Logs: `~/Library/Logs/ledgekit/<task>/`. The Mac must be awake for a task to run.

## 8. Check that it works

```
cd ~/Documents/Tools/LedgeKit
bash install/selftest.sh                 # everything, ends with "0 failed"
python3 -B guards/test_redteam.py        # every invented dangerous call blocked
cd ~/Documents/Agents/Ledge
python3 07_OPS/hands.py may-submit       # says NO until your supervised ramp is done
```

## 9. Kill switch

```
touch ~/Documents/Agents/Ledge/STOP
```

While that file exists, every scheduled task ends before it starts, every Submit is refused and every
Ledge tool call except reading is refused. No agent may move it. To start again, move the file out of
the folder yourself (in Finder).

## 10. Uninstall

```
cd ~/Documents/Tools/LedgeKit && bash install/uninstall.sh
```

It unloads the scheduled tasks, asks before taking the guards out of `~/.claude/settings.json`
(backup first) and before moving the skills aside. It never deletes anything and never touches your
Ledge folder. Disconnect Gmail on claude.ai if you no longer want it connected.
