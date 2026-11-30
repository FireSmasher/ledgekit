#!/usr/bin/env python3
"""
LEDGER CHECK. Does the record still hold its one-record shape?

WHY THIS EXISTS
  Two records that both claim to be the truth drift apart. An earlier setup kept state tables
  (LIVE, REJECTED, PENDING, STAGED) in the Application Log by hand, beside the ledger. Nothing
  forced them to agree, and one check found 37 disagreements at once. The fix was not a better
  reconciler, it was ONE RECORD: `04_RECORD/LEDGER.tsv` holds one row per submitted application,
  and `04_RECORD/Application Log.md` is a journal with no state table, ever. This script checks
  that the rule still holds.

WHAT IT CHECKS
  1. **No state table is back in the Log.** No heading like `## LIVE`, `## REJECTED`, `## PENDING`,
     `## STAGED`, `## APPLIED`, `## CVs BUILT` or `## DECISION OUTSTANDING` outside a code block.
     Its return means someone started a second record again.
  2. **Every ledger row has journal evidence.** Every company in LEDGER.tsv appears somewhere in
     the Log (or its rotated archive), so a ledger row is never the only place an application
     exists. A plain presence check: a parser over free prose would be quietly wrong.
  3. **No duplicate company and role.** Two rows for the same company and the same role is the
     ledger disagreeing with itself.
  4. **Every track id is a track in the config.** A row pointing at a track that does not exist
     cannot be counted by track. Skipped while running on the example config.

  An empty ledger on a fresh install is a valid ledger: 0 rows, 0 disagreements.

WHAT IT DOES NOT DO
  It never rewrites the ledger. Rows are added by `07_OPS/tracker.py` in the same run that
  records the confirmation. It does not judge whether the Log's evidence is good, only whether
  it exists.

USAGE
  python3 07_OPS/ledger_check.py
  python3 07_OPS/ledger_check.py --self-test

EXIT CODES
  0  the rule holds
  1  it does not. Every disagreement is printed with the side it came from.
  2  cannot run. A setup fault, NEVER a finding.
"""
import argparse
import collections
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

RETIRED = re.compile(r"^##\s+(LIVE|REJECTED|PENDING|STAGED|APPLIED|CVs BUILT|DECISION OUTSTANDING)\b", re.I)


def norm(c):
    return " ".join((c or "").lower().replace("&", "and").replace("*", "").split())


def read_ledger(path):
    if not os.path.exists(path):
        return None, ["no ledger at %s" % path]
    rows, problems = [], []
    for n, line in enumerate(io.open(path, encoding="utf-8"), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        p = [x.strip() for x in line.rstrip("\n").split("\t")]
        if len(p) < 6:
            problems.append("ledger line %d has %d fields, expected at least 6" % (n, len(p)))
            continue
        rows.append(dict(company=p[0], role=p[1], applied=p[2], outcome=p[3],
                         track=p[7] if len(p) > 7 else "", line=n))
    return rows, problems


def read_log(path):
    if not os.path.exists(path):
        return None, ["no Application Log at %s" % path]
    text = io.open(path, encoding="utf-8").read()
    # 07_OPS/rotate.py moves old entries to 04_RECORD/_archive/Application Log-archive.md.
    # Every ledger row, back to the first, must still find its evidence there.
    d, name = os.path.split(path)
    stem, ext = os.path.splitext(name)
    archive = os.path.join(d, "_archive", f"{stem}-archive{ext}")
    if os.path.exists(archive):
        text += "\n" + io.open(archive, encoding="utf-8").read()
    return text, []


def check_no_retired_headings(text):
    findings, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced and RETIRED.match(line.strip()):
            findings.append(("STATE TABLE IS BACK IN THE LOG", line.strip(), "",
                             "the Log is a journal and holds no state table. Move this section to "
                             "_to_delete/ with a manifest; LEDGER.tsv is the record."))
    return findings


def check_journal_evidence(ledger, log_text):
    log_norm = norm(log_text)
    return [("LEDGER ROW WITH NO JOURNAL EVIDENCE", r["company"], r["role"],
             "line %d: this company appears nowhere in the Application Log, so the ledger is the only "
             "place this application exists. Find or write the journal entry." % r["line"])
            for r in ledger if norm(r["company"]) and norm(r["company"]) not in log_norm]


def check_no_duplicate_rows(ledger):
    seen = collections.defaultdict(list)
    for r in ledger:
        seen[(norm(r["company"]), norm(r["role"]))].append(r["line"])
    return [("DUPLICATE LEDGER ROW", co, role,
             "lines %s: the same company and role appear more than once. One row per submitted "
             "application." % ", ".join(str(n) for n in lines))
            for (co, role), lines in seen.items() if len(lines) > 1]


def check_tracks(ledger, track_ids):
    if track_ids is None:
        return []
    return [("UNKNOWN TRACK", r["company"], r["role"],
             "line %d: track %r is not a track id in 00_ME/ledge.config.json (%s)."
             % (r["line"], r["track"], ", ".join(sorted(track_ids)) or "none set"))
            for r in ledger if r["track"] and r["track"] not in track_ids]


def compare(ledger, log_text, track_ids=None):
    return (check_no_retired_headings(log_text) + check_journal_evidence(ledger, log_text)
            + check_no_duplicate_rows(ledger) + check_tracks(ledger, track_ids))


def _row(co, role, line, track=""):
    return {"company": co, "role": role, "applied": "2027-01-01", "outcome": "OPEN", "track": track, "line": line}


SELF_TEST = [
    ("a state-table heading is a finding", [], "\n## LIVE\n\nsomething\n", 1),
    ("the same heading inside a code block is not", [], "```\n## LIVE\n```\n", 0),
    ("a dated journal heading is not", [], "### 2027-01-15 Example GmbH, Analyst  REJECTED\n", 0),
    ("a row with journal evidence is silent", [_row("Example GmbH", "r1", 1)], "Example GmbH submitted.", 0),
    ("a row with no journal evidence is a finding", [_row("Quixotica", "r9", 2)], "Nobody like that.", 1),
    ("duplicate company and role is a finding",
     [_row("ACo", "r1", 1), _row("ACo", "r1", 2)], "ACo r1 here.", 1),
    ("same company, different role, is not",
     [_row("ACo", "r1", 1), _row("ACo", "r2", 2)], "ACo r1 and r2.", 0),
    ("an empty ledger is clean", [], "# Application Log\n", 0),
]


def self_test():
    print("SELF TEST. A reconciler that never disagrees has not earned trust.\n")
    bad = 0
    for name, ledger, log_text, want in SELF_TEST:
        got = len(compare(ledger, log_text))
        bad += got != want
        print("  [%s] %-46s expected %d, got %d" % ("ok " if got == want else "BAD", name, want, got))
    got = len(compare([_row("ACo", "r1", 1, "Z")], "ACo", {"A", "B"}))
    bad += got != 1
    print("  [%s] %-46s expected 1, got %d" % ("ok " if got == 1 else "BAD", "a track not in the config", got))
    print()
    if bad:
        print("%d CASE(S) WRONG. Do not trust this check." % bad)
        return 1
    print("All %d correct." % (len(SELF_TEST) + 1))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    try:
        ledger, lp = read_ledger(str(ledgecfg.path("04_RECORD", "LEDGER.tsv")))
        log_text, gp = read_log(str(ledgecfg.path("04_RECORD", "Application Log.md")))
        track_ids = None
        if ledgecfg.path("00_ME", "ledge.config.json").is_file():
            track_ids = {str(t.get("id")) for t in (ledgecfg.config().get("tracks") or []) if isinstance(t, dict)}
    except (OSError, ValueError) as exc:
        print("LEDGER CHECK, CANNOT RUN: %s" % exc)
        return 2
    problems = (lp or []) + (gp or [])
    if ledger is None or log_text is None:
        print("LEDGER CHECK, CANNOT RUN\n\n**A setup fault, NOT a finding. Nothing was compared.**\n")
        for p in problems:
            print("  - " + p)
        return 2

    findings = compare(ledger, log_text, track_ids)
    print("LEDGER CHECK")
    print("  ledger rows : %d" % len(ledger))
    print("  log size    : %d bytes" % len(log_text))
    if problems:
        print("\n  PARSING PROBLEMS, and a partial read is not a clean one:")
        for p in problems:
            print("    - " + p)
    if not findings:
        # "0 DISAGREEMENT(S)" on its own line even when clean, so a caller counting
        # "(\d+) DISAGREEMENT" never goes unreadable.
        print("\n0 DISAGREEMENT(S). AGREED: no state table, every row sourced, no duplicates, known tracks.")
        return 1 if problems else 0
    print("\n%d DISAGREEMENT(S). **Fix the file that is wrong. Do not edit this script.**\n" % len(findings))
    for kind, co, role, why in findings:
        print("  %s\n    %s, %s\n    %s\n" % (kind, co, role[:70], why))
    return 1


if __name__ == "__main__":
    sys.exit(main())
