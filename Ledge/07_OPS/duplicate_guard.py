#!/usr/bin/env python3
"""duplicate_guard.py: one live application per company per 7 days, and no re-application to a role
that company already refused.

WHY IT EXISTS
  The rule "one live application per company per 7 days" was written in three files and nothing
  enforced it. Scheduled runs that each "checked the tracker" reached four applications at one company
  and three at another on a single day: the check was told to look, and given no file with
  per-company rows to read. The rule had no mechanism. This file is the mechanism, and it reads the
  one record, 04_RECORD/LEDGER.tsv.

  Later the same lesson came back from the other side: every kill that mattered on one day came
  from a PRIOR REJECTION, and this guard cleared all of them, correctly, because a rejection is not
  a live application. The same role title came back through a harvest ten days after the company
  said no. So --role also checks the company's past rejections.

What counts
  Live: OPEN, INTERVIEW, ACCEPTED. A company that is interviewing the owner (INTERVIEW) or whose offer
  the owner took (ACCEPTED) gets no new application at all, whatever the window says. An undated
  pair of live applications is NOT clean: it is unverifiable, and that is reported as a finding.

Usage
  python3 07_OPS/duplicate_guard.py                                  report, also written to 07_OPS/DUPLICATES.md
  python3 07_OPS/duplicate_guard.py --company "Example GmbH" --role "Junior Analyst"   ask before building
  python3 07_OPS/duplicate_guard.py --self-test

Exit codes: 0 clean, or the company is clear | 1 a duplicate exists, or the company is blocked |
2 cannot run (a setup fault, never a finding). A fresh ledger with no rows yet is clean.
"""
import argparse
import collections
import datetime
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgecfg  # noqa: E402

WINDOW_DAYS = 7
LIVE = ("OPEN", "INTERVIEW", "ACCEPTED")
NO_NEW = ("INTERVIEW", "ACCEPTED")
OUTCOMES = {"OPEN", "REJECTED", "INTERVIEW", "ACCEPTED", "VOID"}


def norm(c):
    t = unicodedata.normalize("NFKC", c or "").casefold().replace("&", " and ")
    return " ".join(t.split())


# Boilerplate in role titles, in the languages postings come in most. These words never tell two
# roles apart, so they are dropped before roles are compared.
_STOP = {"working", "student", "studentin", "werkstudent", "werkstudentin", "intern", "internship",
         "praktikum", "praktikant", "praktikantin", "stage", "stagiaire", "alternance", "becario",
         "practicas", "stagiair", "tirocinio", "trainee", "junior", "senior", "graduate",
         "the", "a", "an", "of", "and", "for", "in", "at", "to", "m", "w", "d", "f", "x", "h", "all",
         "genders", "mwd", "fmd", "mfd", "wmd", "gn", "divers", "job", "id", "role", "position", "remote",
         "full", "time", "part", "fulltime", "parttime"}


def role_tokens(r):
    """Words that identify a role, with boilerplate and requisition numbers removed."""
    t = re.sub(r"[\W_]+", " ", norm(r))
    return {w for w in t.split() if w not in _STOP and not w.isdigit() and len(w) > 1}


def same_role(a, b):
    """Is this the SAME role the company already refused? Jaccard over identifying words.

    Conservative in one direction only. A miss costs a re-application to a role already refused,
    which is embarrassing but survivable. A false match silently blocks a genuinely different role,
    and nobody would ever see that happen. So the threshold sits high, and a near miss is a warning.
    """
    ta, tb = role_tokens(a), role_tokens(b)
    if not ta or not tb:
        return False
    return len(ta & tb) / float(len(ta | tb)) >= 0.6


def parse(s):
    s = (s or "").strip()
    if not s or s.upper() == "UNKNOWN":
        return None
    try:
        return datetime.date.fromisoformat(s)
    except ValueError:
        return None


def load(path):
    """(rows, problems). A missing ledger is a problem; a ledger with no rows yet is not."""
    if not path.is_file():
        return None, [f"ledger not found at {path}. The kit ships it with a header; restore it."]
    rows, problems = [], []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            p = [x.strip() for x in line.rstrip("\n").split("\t")]
            if len(p) < 6:
                problems.append(f"line {n} has {len(p)} fields, expected at least 6")
                continue
            if p[3] not in OUTCOMES:
                problems.append(f"line {n} outcome {p[3]!r} is not one of {', '.join(sorted(OUTCOMES))}")
                continue
            rows.append(dict(company=p[0], role=p[1], applied=parse(p[2]), applied_raw=p[2], outcome=p[3]))
    return rows, problems


def check(rows):
    """(duplicates, undatable). Both are findings."""
    by = collections.defaultdict(list)
    for r in rows:
        by[norm(r["company"])].append(r)
    dupes, undatable = [], []
    for _, rs in sorted(by.items()):
        live = [r for r in rs if r["outcome"] in LIVE]
        if len(live) < 2:
            continue
        dated = [r for r in live if r["applied"]]
        undated = [r for r in live if not r["applied"]]
        if undated:
            undatable.append((rs[0]["company"], live))
        for i in range(len(dated)):
            for j in range(i + 1, len(dated)):
                gap = abs((dated[i]["applied"] - dated[j]["applied"]).days)
                if gap <= WINDOW_DAYS:
                    dupes.append((rs[0]["company"], dated[i], dated[j], gap))
    return dupes, undatable


def report(dupes, undatable, rows):
    L = ["# DUPLICATE GUARD", "",
         f"One live application per company per {WINDOW_DAYS} days (00_ME/RULES.md).",
         f"Computed from 04_RECORD/LEDGER.tsv, {len(rows)} submitted application(s).", ""]
    if dupes:
        L += [f"## {len(dupes)} DUPLICATE PAIR(S)", "", "| Company | Role A | Role B | Days apart |",
              "|---|---|---|---:|"]
        for co, a, b, gap in dupes:
            L.append(f"| {co} | {a['role'][:40]} ({a['applied_raw']}) | {b['role'][:40]} ({b['applied_raw']}) | {gap} |")
        L += ["", "Two live applications at one employer read as scattershot.", ""]
    if undatable:
        L += [f"## {len(undatable)} COMPANY(IES) WITH SEVERAL LIVE APPLICATIONS AND NO USABLE DATE", "",
              "This is NOT clean. It is unverifiable. Fix the dates in the ledger, then run again.", ""]
        for co, live in undatable:
            L.append(f"- {co}, {len(live)} live: " + "; ".join(f"{r['role'][:34]} ({r['applied_raw']})" for r in live))
        L.append("")
    if not dupes and not undatable:
        L += ["## Clean (0 DUPLICATE PAIRS)", "",
              f"No company has two live applications inside {WINDOW_DAYS} days, and every company with more "
              "than one live application has dates that could be compared.", ""]
    return "\n".join(L) + "\n"


def ask(rows, company, role, today):
    """Print the answer for one company. Returns the exit code."""
    key = norm(company)
    mine = [r for r in rows if norm(r["company"]) == key]
    live = [r for r in mine if r["outcome"] in LIVE]
    busy = [r for r in live if r["outcome"] in NO_NEW]
    if busy:
        print(f"BLOCKED. {company} is interviewing the owner or made an offer the owner took. No new "
              "application while that row is live:")
        for r in busy:
            print(f"  {r['role']}, applied {r['applied_raw']}, {r['outcome']}")
        return 1
    recent = [r for r in live if r["applied"] and (today - r["applied"]).days <= WINDOW_DAYS]
    if recent:
        print(f"BLOCKED. {company} has {len(recent)} live application(s) inside {WINDOW_DAYS} days:")
        for r in recent:
            print(f"  {r['role']}, applied {r['applied_raw']}")
        return 1
    undated = [r for r in live if not r["applied"]]
    if undated:
        print(f"CANNOT CLEAR. {company} has {len(undated)} live application(s) with no usable date, so the "
              f"{WINDOW_DAYS}-day window cannot be computed:")
        for r in undated:
            print(f"  {r['role']}, applied {r['applied_raw']}")
        print("This is not permission. Fix the dates in the ledger, then ask again.")
        return 1
    rejected = [r for r in mine if r["outcome"] == "REJECTED"]
    if role:
        hit = [r for r in rejected if same_role(role, r["role"])]
        if hit:
            print(f"BLOCKED. {company} already rejected the owner from what looks like THIS ROLE:")
            for r in hit:
                print(f"  {r['role']}, {r['outcome']} {r['applied_raw']}")
            print("Not a duplicate: a rejection. If it is truly a different role, the owner decides, not the agent.")
            return 1
    if rejected:
        print(f"CLEAR TO APPLY, BUT READ THIS FIRST. {company} has rejected the owner {len(rejected)} time(s):")
        for r in sorted(rejected, key=lambda x: x["applied_raw"]):
            print(f"  {r['role']}, {r['outcome']} {r['applied_raw']}")
        if role:
            print(f"\n{role!r} matched none of them, so this is not a block. Whether to apply again is the owner's call.")
        else:
            print("\nNO ROLE WAS GIVEN, so nothing was compared. That is not a pass. Run again with --role.")
        return 0
    print(f"CLEAR. {company} has {len(live)} live application(s), none inside {WINDOW_DAYS} days, and no prior rejection.")
    return 0


SELF_TEST = [
    ("two live, 1 day apart", [("ACo", "r1", "2026-08-15", "OPEN"), ("ACo", "r2", "2026-08-16", "OPEN")], 1, 0),
    ("two live, 30 days apart", [("ACo", "r1", "2026-07-01", "OPEN"), ("ACo", "r2", "2026-08-15", "OPEN")], 0, 0),
    ("one live, one rejected", [("ACo", "r1", "2026-08-15", "OPEN"), ("ACo", "r2", "2026-08-16", "REJECTED")], 0, 0),
    ("interview counts as live", [("ACo", "r1", "2026-08-15", "INTERVIEW"), ("ACo", "r2", "2026-08-16", "OPEN")], 1, 0),
    ("two live, both undated", [("ACo", "r1", "UNKNOWN", "OPEN"), ("ACo", "r2", "UNKNOWN", "OPEN")], 0, 1),
    ("one dated, one undated", [("ACo", "r1", "2026-08-15", "OPEN"), ("ACo", "r2", "", "OPEN")], 0, 1),
    ("name differs by & and case", [("A & Co", "r1", "2026-08-15", "OPEN"), ("a and co", "r2", "2026-08-16", "OPEN")], 1, 0),
    ("name differs by accent case", [("Éxample SA", "r1", "2026-08-15", "OPEN"),
                                     ("éxample sa", "r2", "2026-08-16", "OPEN")], 1, 0),
]
ROLES = [
    ("Finance & Accounting Working Student", "Finance and Accounting Working Student", True),
    ("FP&A Strategy Intern", "FP&A Strategy Intern", True),
    ("Working Student (f/m/d), Data Compliance Team", "Working Student f m d Data Compliance", True),
    ("Stagiaire Contrôle de Gestion (H/F)", "Stage Contrôle de gestion", True),
    ("Working Student, People Development", "Working Student People Ops & Payroll", False),
    ("Card Operations Working Student", "Regulatory Reporting Working Student", False),
    ("Werkstudent Business Development", "Werkstudent Produktmanagement", False),
]


def self_test():
    print("SELF TEST. A guard that has never fired has not earned trust.")
    print("The undated pair must NOT come back clean: silence that reads as compliance is how the rule died.\n")
    bad = 0
    for name, raw, want_d, want_u in SELF_TEST:
        rows = [dict(company=c, role=r, applied=parse(d), applied_raw=d, outcome=o) for c, r, d, o in raw]
        d, u = check(rows)
        ok = len(d) == want_d and len(u) == want_u
        bad += not ok
        print("  [%s] %-30s expected %d dupe / %d undatable, got %d / %d"
              % ("ok " if ok else "BAD", name, want_d, want_u, len(d), len(u)))
    print("\nROLE MATCHING against prior rejections. The must-not-match cases carry the weight.\n")
    for a_, b_, want in ROLES:
        got = same_role(a_, b_)
        bad += got != want
        print("  [%s] %-44s vs %-38s %s" % ("ok " if got == want else "BAD", a_[:44], b_[:38],
                                            "MATCH" if got else "different"))
    print()
    if bad:
        print(f"{bad} CASE(S) WRONG. Do not trust this guard.")
        return 1
    print(f"All {len(SELF_TEST) + len(ROLES)} correct.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="One live application per company per 7 days.")
    ap.add_argument("--ledger", help="a ledger file inside LEDGE_HOME (default 04_RECORD/LEDGER.tsv)")
    ap.add_argument("--company", help="ask before applying: is this company clear?")
    ap.add_argument("--role", default="", help="the role title, checked against prior rejections")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 2
    if a.self_test:
        return self_test()
    try:
        ledger = ledgecfg.path(a.ledger) if a.ledger else ledgecfg.path("04_RECORD", "LEDGER.tsv")
        rows, problems = load(ledger)
    except (OSError, ValueError) as e:
        rows, problems = None, [str(e)]
    if problems:
        print("# DUPLICATE GUARD, CANNOT RUN\n\nA fault in the setup or the ledger, NOT a finding. Nothing was checked.\n")
        for p in problems:
            print("- " + p)
        return 2
    if a.company:
        return ask(rows, a.company, a.role, datetime.date.today())
    dupes, undatable = check(rows)
    text = report(dupes, undatable, rows)
    try:
        ledgecfg.path("07_OPS", "DUPLICATES.md").write_text(text, encoding="utf-8")
    except OSError as e:
        print(f"CANNOT RUN: could not write 07_OPS/DUPLICATES.md: {e}")
        return 2
    if not a.quiet:
        print(text)
    return 1 if (dupes or undatable) else 0


if __name__ == "__main__":
    sys.exit(main())
