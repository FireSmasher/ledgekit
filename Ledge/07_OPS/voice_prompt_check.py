#!/usr/bin/env python3
"""
VOICE PROMPT CHECK. Every upcoming interview brief must have its voice mock prompt.

WHY THIS EXISTS
  The rule: whenever an interview is coming up, COACH ships a paste-ready voice mock interview
  prompt next to the dossier (template: 10_PLAYBOOKS/voice-mock-prompt.md). In real use COACH once
  built the brief and no prompt, and the owner had to ask for one on the morning of the interview.
  A rule did not catch that, so this script does.

WHAT IT CHECKS
  Every brief dated today or later, in either place briefs are written:
    06_RESEARCH/companies/<Company> - interview brief <YYYY-MM-DD>.md
    05_OUTPUT/<Company> Interview Prep - <YYYY-MM-DD>.md
  must have, in the same folder:
    <Company> - voice mock prompt <YYYY-MM-DD>.txt
  and that prompt must contain the three parts (PART A, PART B, PART C) and no em dash.

EXIT 0 all present, 1 something missing (named on stdout), 2 setup fault.
Usage: python3 07_OPS/voice_prompt_check.py [--today YYYY-MM-DD] [--root DIR]
"""
import argparse
import datetime as dt
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

BRIEF_PATTERNS = [
    ("06_RESEARCH/companies", re.compile(r"^(?P<co>.+?) - interview brief (?P<d>\d{4}-\d{2}-\d{2})\.md$")),
    ("05_OUTPUT", re.compile(r"^(?P<co>.+?) Interview Prep - (?P<d>\d{4}-\d{2}-\d{2})\.md$")),
]
REQUIRED_PARTS = ["PART A", "PART B", "PART C"]
EM_DASH = chr(0x2014)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", help="override today's date, YYYY-MM-DD (for testing)")
    ap.add_argument("--root", default=None, help="the Ledge folder; defaults to LEDGE_HOME")
    a = ap.parse_args()
    root = Path(a.root) if a.root else ledgecfg.home()
    try:
        today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    except ValueError:
        print(f"SETUP FAULT: --today {a.today!r} is not YYYY-MM-DD")
        return 2

    found_dir = False
    problems, ok = [], []
    for rel, pat in BRIEF_PATTERNS:
        d = root / rel
        if not d.is_dir():
            continue
        found_dir = True
        for f in sorted(d.iterdir()):
            m = pat.match(f.name)
            if not m:
                continue
            try:
                date = dt.date.fromisoformat(m["d"])
            except ValueError:
                problems.append(f"BAD DATE  {f.relative_to(root)}")
                continue
            if date < today:
                continue
            want = d / f"{m['co']} - voice mock prompt {m['d']}.txt"
            if not want.exists():
                problems.append(f"MISSING  {want.relative_to(root)}  (brief: {f.relative_to(root)})")
                continue
            text = want.read_text(encoding="utf-8", errors="replace")
            missing = [p for p in REQUIRED_PARTS if p not in text]
            if missing:
                problems.append(f"INCOMPLETE  {want.relative_to(root)}  lacks {', '.join(missing)}")
            elif EM_DASH in text:
                problems.append(f"EM DASH  {want.relative_to(root)}")
            else:
                ok.append(str(want.relative_to(root)))

    if not found_dir:
        print(f"SETUP FAULT: no brief folders under {root}")
        return 2
    for o in ok:
        print(f"OK       {o}")
    for p in problems:
        print(p)
    if problems:
        print("FIX: COACH builds it from 10_PLAYBOOKS/voice-mock-prompt.md and hands it to the owner to paste.")
        return 1
    if not ok:
        print("No upcoming interview briefs. Nothing to check.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
