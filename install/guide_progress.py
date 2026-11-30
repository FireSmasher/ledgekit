#!/usr/bin/env python3
"""Tick finished steps in the setup guide.

usage: python3 install/guide_progress.py 02 03 04

Writes guide-progress.html into the Ledge folder's 05_OUTPUT (or the temp folder before Ledge exists),
never into the kit: the same guide, with those steps ticked in its step list. Opening it also saves the ticks in the browser, so START-HERE.html shows them too.
Takes only step numbers 01 to 10. START-HERE.html itself is never changed.
"""
import json
import os
import pathlib
import re
import sys
import tempfile

KIT = pathlib.Path(__file__).resolve().parent.parent
SRC = KIT / "START-HERE.html"
LEDGE = pathlib.Path(os.environ.get("LEDGE_HOME") or pathlib.Path.home() / "Documents" / "Agents" / "Ledge")
OUT = (LEDGE / "05_OUTPUT" if (LEDGE / "05_OUTPUT").is_dir() else pathlib.Path(tempfile.gettempdir())) / "guide-progress.html"
MARK = "var PRESET_DONE = [];"


def main(args):
    steps = []
    for a in args:
        if not re.fullmatch(r"(0[1-9]|10)", a):
            sys.exit("guide_progress: step numbers only, 01 to 10 (got %r)" % a)
        if a not in steps:
            steps.append(a)
    page = SRC.read_text(encoding="utf-8")
    if page.count(MARK) != 1:
        sys.exit("guide_progress: START-HERE.html has no progress marker; is it the kit's own guide?")
    OUT.write_text(page.replace(MARK, "var PRESET_DONE = %s;" % json.dumps(sorted(steps))), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main(sys.argv[1:])
