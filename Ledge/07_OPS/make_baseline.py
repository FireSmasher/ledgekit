#!/usr/bin/env python3
"""
MAKE BASELINE. Writes the EMPTY nightly baseline, 07_OPS/checks.baseline.json, for a new Ledge.

The kit ships no baseline on purpose: the numbers in one owner's baseline describe that owner's
files, and a copied baseline would bless a state your Ledge never had. An empty baseline makes the
first `python3 07_OPS/checks.py` report every check as NEW, which is the truth.

Then:
  1. python3 07_OPS/checks.py                     read every result, fix what is wrong
  2. python3 07_OPS/checks.py --update-baseline   bless the state you want to defend
  3. open 07_OPS/checks.baseline.json and read it before you trust it

It never overwrites an existing baseline. To start again, move the old file aside first.

USAGE   python3 07_OPS/make_baseline.py
EXIT    0 written   1 a baseline already exists, nothing written   2 setup fault
"""
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402


def main():
    try:
        target = ledgecfg.path("07_OPS", "checks.baseline.json")
    except ValueError as exc:
        print("CANNOT RUN: %s. Setup fault, not a finding." % exc)
        return 2
    if not target.parent.is_dir():
        print("CANNOT RUN: %s is not a folder. Setup fault, not a finding." % target.parent)
        return 2
    if target.exists():
        print("A baseline already exists at %s. Nothing written." % target)
        print("Bless a new state with: python3 07_OPS/checks.py --update-baseline")
        return 1
    body = {"generated": datetime.datetime.now().isoformat(timespec="seconds"),
            "note": "EMPTY on purpose. Every check reports NEW until you read its result and bless it with "
                    "python3 07_OPS/checks.py --update-baseline.",
            "checks": []}
    with open(target, "x", encoding="utf-8") as f:   # "x": refuses to write over a file that appeared meanwhile
        f.write(json.dumps(body, indent=2) + "\n")
    print("Written: %s (empty)." % target)
    print("Next: python3 07_OPS/checks.py, read every line, then python3 07_OPS/checks.py --update-baseline")
    return 0


if __name__ == "__main__":
    sys.exit(main())
