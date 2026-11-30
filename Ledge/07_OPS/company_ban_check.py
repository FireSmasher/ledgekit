#!/usr/bin/env python3
"""company_ban_check.py: a company the owner ruled out stays ruled out, under every brand and role.

WHY IT EXISTS
  A daily hunt once built a full application for a company six days after the owner had ruled the
  whole company out in their own words, over a DIFFERENT posting there. The ruling sat in journal
  prose and in one VOID row of the ledger, nowhere any screening step read before building. The
  duplicate guard could not catch it either: VOID is not a live outcome, and "Examplecorp" and
  "Examplecorp Social" are different strings to an exact match. A company-level ruling needs a
  company-level, brand-agnostic check, separate from the per-application ledger. This is it. It reads
  04_RECORD/COMPANY-BANS.tsv (company, ruled_on, quote, source; lines starting # are comments).
  Only the owner adds a row there.

MATCHING
  Loose in the direction that protects the owner: a candidate is BANNED when the banned company's
  first word is a whole word anywhere in the candidate's name, compared after Unicode case folding
  (so "Examplecorp" bans "Examplecorp Social", "EXAMPLECORP GmbH" and "Examplecorp" itself, and an
  accented name such as "Müller" stays one word). If a short first word over-matches, narrow the
  banned row's stored name (append a new row); never loosen this check.

REVERSAL
  Rows are read top to bottom. A row whose quote starts with "REVERSED:" lifts the ban on that exact
  company name (same words after case folding); a later plain row bans it again. Only the owner writes
  either kind. EXAMPLE: Examplecorp<TAB>2026-02-01<TAB>REVERSED: fine to apply again<TAB>chat 1 Feb

Usage
  python3 07_OPS/company_ban_check.py --company "Examplecorp Social"
  python3 07_OPS/company_ban_check.py            list the bans on file
  python3 07_OPS/company_ban_check.py --self-test

Exit codes: 0 not banned (or the list printed) | 1 banned, build nothing for this company |
2 cannot run (a setup fault, never a finding). It never writes a file.
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgecfg  # noqa: E402


def norm(c):
    t = unicodedata.normalize("NFKC", c or "").casefold().replace("&", " and ")
    return re.sub(r"[\W_]+", " ", t).split()


def load(path):
    """(rows, problems). rows is None when the file is missing."""
    if not path.is_file():
        return None, [f"bans file not found at {path}. The kit ships it with a header; restore it."]
    rows, problems = [], []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            p = [x.strip() for x in line.rstrip("\n").split("\t")]
            if len(p) != 4:
                problems.append(f"line {n} has {len(p)} fields, expected 4 (company, ruled_on, quote, source)")
                continue
            rows.append(dict(company=p[0], ruled_on=p[1], quote=p[2], source=p[3]))
    return rows, problems


def standing(rows):
    """The bans still in force after reversal rows, in file order."""
    live = {}
    for r in rows:
        key = tuple(norm(r["company"]))
        if r["quote"].casefold().startswith("reversed:"):
            live.pop(key, None)
        else:
            live[key] = r
    return list(live.values())


def banned(candidate, rows):
    """The matching ban row still in force, or None."""
    cand = set(norm(candidate))
    for r in standing(rows):
        words = norm(r["company"])
        if words and words[0] in cand:
            return r
    return None


SELF_TEST = [
    ("exact match", "Examplecorp", "Examplecorp", True),
    ("brand suffix", "Examplecorp Social", "Examplecorp", True),
    ("brand suffix, case and spacing", "  EXAMPLECORP   GmbH ", "Examplecorp", True),
    ("an accented name stays one word", "Müller Example AG", "Müller", True),
    ("an accented name does not ban its first letter", "M Example AG", "Müller", False),
    ("unrelated company", "Exampledrive Inc", "Examplecorp", False),
    ("substring, not a whole word", "Examplecorp0 Systems", "Examplecorp", False),
    ("empty candidate", "", "Examplecorp", False),
]
REVERSAL_TEST = [
    ("a reversal lifts the ban", [("Examplecorp", "no"), ("Examplecorp", "REVERSED: fine again")], False),
    ("a ban after the reversal bans again",
     [("Examplecorp", "no"), ("EXAMPLECORP", "REVERSED: fine again"), ("Examplecorp", "never")], True),
    ("a reversal for another company lifts nothing", [("Examplecorp", "no"), ("Otherco", "REVERSED: ok")], True),
]

def self_test():
    print("SELF TEST. A checker that cannot fail has not earned trust.\n")
    bad = 0
    for label, cand, ban, want in SELF_TEST:
        got = banned(cand, [dict(company=ban, ruled_on="2000-01-01", quote="", source="")]) is not None
        bad += got != want
        print("  [%s] %-44s expected %-5s got %s" % ("ok " if got == want else "BAD", label,
                                                    "BAN" if want else "clear", "BAN" if got else "clear"))
    for label, pairs, want in REVERSAL_TEST:
        rows = [dict(company=c, ruled_on="2000-01-01", quote=q, source="") for c, q in pairs]
        got = banned("Examplecorp", rows) is not None
        bad += got != want
        print("  [%s] %-44s expected %-5s got %s" % ("ok " if got == want else "BAD", label,
                                                    "BAN" if want else "clear", "BAN" if got else "clear"))
    print()
    if bad:
        print(f"{bad} CASE(S) WRONG. Do not trust this checker until it is fixed.")
        return 1
    print(f"All {len(SELF_TEST) + len(REVERSAL_TEST)} correct.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Is this company on the owner's ban list?")
    ap.add_argument("--company")
    ap.add_argument("--self-test", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 2
    if a.self_test:
        return self_test()
    try:
        rows, problems = load(ledgecfg.path("04_RECORD", "COMPANY-BANS.tsv"))
    except (OSError, ValueError) as e:
        print(f"CANNOT RUN: {e}")
        return 2
    if rows is None or problems:
        print("CANNOT RUN: " + "; ".join(problems) + ". A setup fault, not a finding.")
        return 2
    if not a.company:
        rows = standing(rows)
        print(f"{len(rows)} company ban(s) in force:")
        for r in rows:
            print(f"  {r['company']} (ruled {r['ruled_on']}): {r['quote']}")
        return 0
    hit = banned(a.company, rows)
    if hit:
        print(f"BANNED. \"{a.company}\" matches the standing ban on \"{hit['company']}\", ruled "
              f"{hit['ruled_on']}: {hit['quote']}")
        print(f"Source: {hit['source']}")
        print("DO NOT BUILD ANYTHING FOR THIS COMPANY. Only the owner reverses a ban, by appending a row")
        print('whose quote starts "REVERSED:". Never edit or remove the original row.')
        return 1
    print(f"CLEAR. \"{a.company}\" matches none of the {len(standing(rows))} company ban(s) in force.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
