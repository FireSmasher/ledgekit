Built by Saulog Enterprises.

# LedgeKit: a helper that applies for jobs with you

LedgeKit turns Claude, an AI assistant, into your own job search helper that runs on your Mac.

## What it does for you

- **Finds jobs** that match what you want, in the countries and cities you pick.
- **Skips jobs that do not fit you,** and tells you why each one was skipped.
- **Writes a fresh CV and cover letter for every job,** using only facts you can prove with a document.
  If you cannot prove something, it stays off your CV.
- **Checks every CV five times.** Claude plays five different readers, like a recruiter and the
  hiring manager. Each gives a score, and a low score means the CV gets fixed and checked again.
- **Fills in the application form** on the company's own website, then stops before the Submit button.
  You press Submit yourself until you decide it may do that alone.
- **Reads the replies in your Gmail** and writes draft answers. It never sends them. You do.
- **Helps you get ready for interviews** with notes on the company and the people you will meet.

## See it work

**The 64 second ad** (sound on, subtitles built in). Press play, or skip to **0:14** to see what Ledge is:

https://github.com/user-attachments/assets/f351eac4-a324-4305-9abc-4ca75597ae1f

Want it sharper? [Full 1080p version](media/ledgekit-ad.mp4).

Everyone, every company and every hiring story in the ad is made up for the demo. Full credits and
licences: [media/CREDITS.md](media/CREDITS.md).

## What you need

- [ ] **A Mac.** Windows does not work yet.
- [ ] **A paid Claude plan, Pro or Max.** LedgeKit runs inside Claude Code, Claude's tool for your
      computer, and Claude Code does not work on the free plan.
- [ ] **Google Chrome** with the **Claude in Chrome** extension (a small add-on for the browser).
      This is how it fills in forms.
- [ ] **A Gmail account.** LedgeKit reads it and writes drafts. It never sends mail to anyone but you.
- [ ] **Python 3.10 or newer.** Python is a free program that LedgeKit uses to make your CVs.
      Many Macs have an older one. The guide shows you how to check and how to get the new one.

**What it costs:** LedgeKit itself is free for personal use. The only cost is your Claude plan.

## How to start

The full guide, with a button to copy every line, is here:
**https://firesmasher.github.io/ledgekit/**

1. **Get Claude Code.** Open Terminal (press Command and Space, type Terminal, press Return).
   The guide gives you the one line to paste.
2. **Get LedgeKit.** Paste this line into Terminal and press Return:

   ```
   mkdir -p ~/Documents/Tools && git clone https://github.com/FireSmasher/ledgekit.git ~/Documents/Tools/LedgeKit
   ```

   If your Mac asks to install "command line developer tools", press Install, wait, and paste the
   line again.

   **Rather not use that line?** Scroll to the top of this page, press the green **Code** button,
   then **Download ZIP**. Open the zip file in your Downloads folder. You get a folder called
   `ledgekit-main`. Then paste this line into Terminal to move it to the right place:

   ```
   mkdir -p ~/Documents/Tools && mv -n ~/Downloads/ledgekit-main ~/Documents/Tools/LedgeKit
   ```

3. **Check Python** (the guide shows how), then start LedgeKit:

   ```
   cd ~/Documents/Tools/LedgeKit && claude "set me up"
   ```

4. **Follow the guide.** It opens in your browser. Copy the setup message from its first page, paste
   it into Claude, and answer its questions. Setup takes about 20 minutes, and then about 15 minutes
   of chat to tell it about you.

## Is it safe?

LedgeKit has fixed safety rules. They are small programs, not just instructions, so the AI cannot
talk its way around them.

- **It never emails anyone but you.** Anything it writes to another person stays a draft for you
  to send.
- **It never presses Submit on its own** until you switch that on yourself, after you have watched
  it do a number of applications with you.
- **It never asks for your passwords or bank details,** never creates accounts for you, and never
  solves "I am not a robot" tests. It stops and leaves those for you.
- **Your files stay on your Mac,** in one folder. Claude reads them to do the work, and it never
  deletes anything.
- **There is an off switch.** One line in Terminal stops everything at once. The guide shows it.

**Good to know:** these safety rules work for all of Claude Code on your Mac, not only for LedgeKit.
For example, once they are on, Claude Code will not email anyone but you, in any folder.
You can take them out again with the uninstall step in the guide.

## This is a trial

You are one of the first real people to use LedgeKit, so expect a rough edge or two.

**Found a problem?** Open an issue: on this GitHub page, click the **Issues** tab, then **New issue**,
and write what went wrong.

## Licence and details

Free for personal, non-commercial use, by Saulog Enterprises. Using it in a business needs a
licence: see [LICENSE](LICENSE).

Want to know how it works inside (the steps, the helpers, the safety rules, the folders)?
Read [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md).
