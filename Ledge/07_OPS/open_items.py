#!/usr/bin/env python3
"""
OPEN ITEMS. Reads 07_OPS/OPEN.md and fails loudly when something has been open too long.

WHY THIS EXISTS
  **A system like this finds things faster than it fixes them.** Audits produce excellent prose
  and a backlog: dozens of findings written down and left, and one of them can be a wrong date
  in the very file every agent trusts. **Recording a finding feels like handling it. It is not.**

  **A FINDING IS FIXED, RULED ON, OR EXPLICITLY KILLED. THERE IS NO FOURTH STATE, AND
  "RECORDED" IS NOT ONE.** This script is the mechanism. A rule with no mechanism gets skipped.

THE FILE IT READS
  `07_OPS/OPEN.md`, one markdown table, one row per item:

      | ID | OWNER | DUE | STATUS | ITEM |

  ID is O- and a number (O-1, O-02). OWNER is a word in capitals (OWNER for the owner, or an
  agent name like WARDEN). DUE is YYYY-MM-DD, or - for a closed item.
  STATUS is one of:
    OPEN     nobody has done anything yet
    DOING    started, still moving
    BLOCKED  waiting on something named in the ITEM text
    DONE     fixed, with the evidence named in the ITEM text or in claims.jsonl
    RULED    the owner decided; the decision is in the ITEM text
    KILLED   deliberately not doing it, and the reason is in the ITEM text

  **KILLED is a first-class answer.** An item you will never do is closed by saying so, not by
  letting it rot at OPEN. An empty table on a fresh install is fine: nothing is open.

USAGE
  python3 07_OPS/open_items.py
  python3 07_OPS/open_items.py --self-test

EXIT CODES
  0  nothing overdue
  1  something is overdue or malformed. THAT IS THE FINDING.
  2  cannot run. A setup fault, NEVER a finding.
"""
import datetime
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

LIVE = {"OPEN", "DOING", "BLOCKED"}
CLOSED = {"DONE", "RULED", "KILLED"}
VALID = LIVE | CLOSED
ROW = re.compile(r"^\|\s*(O-\d+)\s*\|\s*([A-Z][A-Z0-9 _-]*?)\s*\|\s*(\d{4}-\d{2}-\d{2}|-)\s*\|"
                 r"\s*([A-Z]+)\s*\|\s*(.+?)\s*\|\s*$")


def parse(text):
    rows, bad, fenced = [], [], False
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced or not line.strip().startswith("| O-"):
            continue
        m = ROW.match(line.strip())
        if not m:
            bad.append((i, line.strip()[:80]))
            continue
        rows.append({"line": i, "id": m.group(1), "owner": m.group(2).strip(),
                     "due": m.group(3), "status": m.group(4), "item": m.group(5)})
    return rows, bad


def check(rows, bad, today):
    faults, seen = [], set()
    for r in rows:
        if r["status"] not in VALID:
            faults.append((r, "status %r is not one of %s" % (r["status"], "/".join(sorted(VALID)))))
        if r["id"] in seen:
            faults.append((r, "duplicate id %s" % r["id"]))
        seen.add(r["id"])
        if r["status"] in LIVE:
            if r["due"] == "-":
                faults.append((r, "is %s with NO DUE DATE. An item with no date is an item nobody is "
                                  "doing. Give it a date or KILL it." % r["status"]))
            else:
                try:
                    due = datetime.date.fromisoformat(r["due"])
                except ValueError:
                    faults.append((r, "due %r is not a real date" % r["due"]))
                    continue
                if due < today:
                    faults.append((r, "OVERDUE by %d day(s). Fix it, rule on it, or KILL it. Moving the "
                                      "date is allowed once, with the reason in the ITEM text." % (today - due).days))
    for i, line in bad:
        faults.append(({"line": i, "id": "?", "owner": "?", "due": "?", "status": "?", "item": line},
                       "MALFORMED ROW. A row this script cannot read is an item nobody is tracking."))
    return faults


SELF_TEST = [
    ("a live item, not yet due", "| O-01 | OWNER | 2099-01-01 | OPEN | do the thing |", False),
    ("a live item, overdue", "| O-02 | OWNER | 2020-01-01 | OPEN | do the thing |", True),
    ("BLOCKED is live, so it can be overdue", "| O-03 | WARDEN | 2020-01-01 | BLOCKED | waiting |", True),
    ("DONE in the past is fine", "| O-04 | WARDEN | 2020-01-01 | DONE | did the thing |", False),
    ("KILLED in the past is fine", "| O-05 | OWNER | 2020-01-01 | KILLED | not doing it, because |", False),
    ("RULED in the past is fine", "| O-06 | OWNER | 2020-01-01 | RULED | decided X |", False),
    ("a live item with no due date", "| O-07 | OWNER | - | OPEN | someday maybe |", True),
    ("a closed item needs no due date", "| O-08 | OWNER | - | KILLED | never doing it |", False),
    ("an invented status", "| O-09 | OWNER | 2099-01-01 | RECORDED | the word that caused this |", True),
    ("a malformed row", "| O-10 | missing most of it", True),
    ("an impossible date", "| O-11 | OWNER | 2027-02-30 | OPEN | x |", True),
    ("a row inside a code block is not read", "```\n| O-12 | OWNER | 2020-01-01 | OPEN | example |\n```", False),
]


def self_test():
    print("SELF TEST. A checker that cannot fail has not earned trust.\n")
    print("The negative cases matter as much: closed rows in the past must NOT fire, or every")
    print("closed item screams forever and the check gets ignored inside a week.\n")
    today = datetime.date(2026, 8, 28)
    bad = 0
    for label, line, should_fault in SELF_TEST:
        got = bool(check(*parse(line), today))
        ok = got == should_fault
        bad += not ok
        print("  [%s] %-42s expected %-5s got %s" % ("ok " if ok else "BAD", label,
              "FAULT" if should_fault else "pass", "FAULT" if got else "pass"))
    print()
    if bad:
        print("%d CASE(S) WRONG. Do not trust this checker until it is fixed." % bad)
        return 1
    print("All %d correct." % len(SELF_TEST))
    return 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    try:
        path = ledgecfg.path("07_OPS", "OPEN.md")
    except ValueError as exc:
        print("CANNOT RUN: %s" % exc)
        return 2
    if not path.is_file():
        print("CANNOT RUN: no 07_OPS/OPEN.md. Setup fault, not a finding.")
        return 2
    rows, bad = parse(io.open(path, encoding="utf-8").read())
    faults = check(rows, bad, datetime.date.today())
    live = [r for r in rows if r["status"] in LIVE]
    closed = [r for r in rows if r["status"] in CLOSED]
    print("%d item(s): %d live, %d closed (%d done, %d ruled, %d killed).\n"
          % (len(rows), len(live), len(closed), sum(r["status"] == "DONE" for r in closed),
             sum(r["status"] == "RULED" for r in closed), sum(r["status"] == "KILLED" for r in closed)))
    if faults:
        print("%d OVERDUE OR MALFORMED:\n" % len(faults))
        for r, why in faults:
            print("  OPEN.md:%s  %s  [%s, owner %s, due %s]" % (r["line"], r["id"], r["status"], r["owner"], r["due"]))
            print("     %s\n     WHY: %s\n" % (r["item"][:110], why))
        print("**A FINDING IS FIXED, RULED ON, OR KILLED. 'Recorded' is not a state.**")
        return 1
    if live:
        print("Nothing overdue. Live items, soonest first:\n")
        for r in sorted(live, key=lambda r: r["due"]):
            print("  %s  %-7s  %-7s  %s  %s" % (r["due"], r["owner"], r["status"], r["id"], r["item"][:78]))
    else:
        print("Nothing live. Every item is closed, or none has been opened yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
