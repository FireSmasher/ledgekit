#!/usr/bin/env python3
"""
PARKED. Applications stopped by a wall only the owner can lift.

WHY THIS EXISTS
  An account wall used to kill an application. Workday, SuccessFactors, Taleo, Avature and
  LinkedIn were listed as dead ends, and a fitting role posted two hours earlier was recorded as
  dead because its apply link went to a login. **A large share of big-employer postings sit behind
  an account wall.** Treating that as death quietly removes most of the largest employers from the
  search, and NOBODY WOULD EVER SEE IT HAPPEN, because a kill leaves no queue behind.

  So an application behind a wall is PARKED, not killed: the agent fills what it may, stops,
  writes one row here, and tells the owner what is needed. When the owner has done that part
  (created the account, solved the CAPTCHA, answered the question), the agent carries on.

WHAT COUNTS AS A WALL
  Creating an account. Typing or setting a password. Signing in. A CAPTCHA. An attestation that
  needs the owner's own judgement. A question no verified fact answers. Pressing Submit while
  submit_mode is "park" or the supervised ramp is not done (07_OPS/ledgecfg.py submit_allowed).
  The agent never types a password and never solves a CAPTCHA. Park only what genuinely needs
  the owner.

USAGE
  python3 07_OPS/parked.py                                     <- what is waiting on the owner
  python3 07_OPS/parked.py add "Example GmbH" "Junior Analyst" \\
          "https://..." "needs an account on careers.example.com"
  python3 07_OPS/parked.py done "Example GmbH" "submitted by the owner"
  python3 07_OPS/parked.py drop "Example GmbH" "posting closed"
  python3 07_OPS/parked.py done "Example GmbH" --role "Junior Analyst" "submitted"
      --role is REQUIRED when a company has more than one PARKED row; without it the command
      refuses and lists the roles. Exact role text (case and spacing do not matter).
  python3 07_OPS/parked.py --self-test

The file is 04_RECORD/PARKED.tsv: company, role, url, blocked_by, parked_on, status (tab separated).
`add` appends. `done` and `drop` change only the status of the one matching row and append the
note to its blocked_by; every other line, the comment header included, is kept as it was.

EXIT CODES
  0  nothing parked, or nothing parked longer than the stale window
  1  SOMETHING HAS BEEN WAITING TOO LONG. Many postings do not survive two weeks, so a parked
     application that nobody mentions again is a slower version of a kill.
  2  cannot run. A setup fault, NEVER a finding.
"""
import sys, os, io, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

FILE = str(ledgecfg.path("04_RECORD", "PARKED.tsv"))
STALE_DAYS = 7
HEADER = ("# PARKED. Applications stopped by a wall only the owner can lift. APPEND ONLY, never rewritten.\n"
          "# company\trole\turl\tblocked_by\tparked_on\tstatus\n")


def today():
    return datetime.date.today()


def _read_lines(path=None):
    path = path or FILE
    if not os.path.exists(path):
        return []
    with io.open(path, encoding="utf-8") as fh:
        return fh.read().splitlines()


def parse(lines):
    rows = []
    for n, line in enumerate(lines, 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        p = [x.strip() for x in line.split("\t")]
        if len(p) != 6:
            print("CANNOT RUN: line %d of PARKED.tsv has %d fields, expected 6. "
                  "Setup fault, not a finding." % (n, len(p)))
            sys.exit(2)
        rows.append(dict(company=p[0], role=p[1], url=p[2], blocked_by=p[3],
                         parked_on=p[4], status=p[5], line=n))
    return rows


def load(path=None):
    return parse(_read_lines(path))


def rewrite(lines, changed, path=None):
    """Replace only the changed data lines; every other line stays byte for byte. Atomic."""
    path = path or FILE
    out = list(lines)
    for r in changed:
        out[r["line"] - 1] = "\t".join([r["company"], r["role"], r["url"],
                                        r["blocked_by"], r["parked_on"], r["status"]])
    tmp = path + ".tmp"
    with io.open(tmp, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    os.replace(tmp, path)


def norm(c):
    return " ".join((c or "").lower().replace("&", "and").split())


def cmd_add(argv):
    if len(argv) < 4:
        print('CANNOT RUN: add needs "<company>" "<role>" "<url>" "<what is needed>"')
        return 2
    company, role, url, blocked = argv[0], argv[1], argv[2], argv[3]
    if any(c in "".join(argv[:4]) for c in "\t\n\r"):
        print("CANNOT RUN: a tab or line break in an argument would corrupt the file.")
        return 2
    if not all(x.strip() for x in (company, role, blocked)):
        print("CANNOT RUN: company, role and what is needed must not be empty.")
        return 2
    rows = load()
    for r in rows:
        if norm(r["company"]) == norm(company) and norm(r["role"]) == norm(role) and r["status"] == "PARKED":
            print("ALREADY PARKED since %s: %s, %s" % (r["parked_on"], r["company"], r["role"]))
            return 0
    if not os.path.exists(FILE):
        with io.open(FILE, "w", encoding="utf-8") as fh:
            fh.write(HEADER)
    with io.open(FILE, "a", encoding="utf-8") as fh:
        fh.write("\t".join([company, role, url, blocked, today().isoformat(), "PARKED"]) + "\n")
    print("PARKED: %s, %s" % (company, role))
    print("  blocked by : %s" % blocked)
    print("  url        : %s" % url)
    print("\nLEAVE THE TAB OPEN. This is unfinished work, not a kill.")
    print("Tell the owner exactly what is needed. When the owner has done it and says go, fill the "
          "rest, then run parked.py done.")
    return 0


def _close_rows(rows, company, role, note, status):
    """The pure part of done/drop. Returns (rows_changed, message, exit_code). Mutates matching rows.

    With --role, exactly that role; without --role, only when the company has ONE parked row,
    otherwise REFUSE and list the roles. One `drop` once stamped DROPPED onto three rows of one
    company. Refusing is exit 2 and changes nothing.
    """
    parked = [r for r in rows if norm(r["company"]) == norm(company) and r["status"] == "PARKED"]
    if not parked:
        return [], "Nothing parked for %r. Nothing changed." % company, 0
    if role is not None:
        hit = [r for r in parked if norm(r["role"]) == norm(role)]
        if not hit:
            return [], ("Nothing parked for %r with role %r. Parked roles there: %s. Nothing changed."
                        % (company, role, "; ".join(r["role"] for r in parked))), 2
    elif len(parked) > 1:
        return [], ("REFUSED: %d PARKED rows for %r: %s. Name the role: "
                    "parked.py %s \"%s\" --role \"<role>\" [note]. Nothing changed."
                    % (len(parked), company, "; ".join(r["role"] for r in parked),
                       "done" if status == "DONE" else "drop", company)), 2
    else:
        hit = parked
    for r in hit:
        r["status"] = status
        if note:
            r["blocked_by"] = r["blocked_by"] + " | " + status + " " + today().isoformat() + ": " + note
    return hit, "%s %d row(s) for %s, %s." % (status, len(hit), company, hit[0]["role"]), 0


def _close(argv, status, verb):
    if not argv:
        print("CANNOT RUN: %s needs a company name." % verb)
        return 2
    argv = list(argv)
    role = None
    if "--role" in argv:
        i = argv.index("--role")
        if i + 1 >= len(argv):
            print("CANNOT RUN: --role needs the role text after it.")
            return 2
        role = argv[i + 1]
        del argv[i:i + 2]
    company = argv[0]
    note = argv[1] if len(argv) > 1 else ""
    if any(c in note for c in "\t\n\r"):
        print("CANNOT RUN: a tab or line break in the note would corrupt the file.")
        return 2
    lines = _read_lines()
    rows = parse(lines)
    hit, msg, code = _close_rows(rows, company, role, note, status)
    if hit:
        rewrite(lines, hit)
    print(msg)
    return code


def latest_per_company_role(rows):
    latest = {}
    for r in rows:
        k = (norm(r["company"]), norm(r["role"]))
        if k not in latest or r["line"] > latest[k]["line"]:
            latest[k] = r
    return list(latest.values())


def cmd_list():
    rows = load()
    current = latest_per_company_role(rows)
    parked = [r for r in current if r["status"] == "PARKED"]
    if not rows:
        print("PARKED: nothing has ever been parked.")
        print("That is only good news if no run has hit an account wall. If one has and this file "
              "is empty, the wall killed an application instead of parking it.")
        return 0
    if not parked:
        print("PARKED: nothing waiting. %d row(s) closed." % len(rows))
        return 0
    stale = []
    print("%d APPLICATION(S) WAITING ON THE OWNER. None of them is dead.\n" % len(parked))
    for r in sorted(parked, key=lambda x: x["parked_on"]):
        try:
            age = (today() - datetime.date.fromisoformat(r["parked_on"])).days
        except ValueError:
            age = None
        mark = ""
        if age is not None and age > STALE_DAYS:
            stale.append(r); mark = "   <- %d DAYS. Many postings do not survive two weeks." % age
        print("  %s, %s" % (r["company"], r["role"]))
        print("     needs   : %s" % r["blocked_by"])
        print("     parked  : %s%s" % (r["parked_on"], mark))
        print("     url     : %s" % r["url"])
        print()
    if stale:
        print("%d HAVE BEEN WAITING LONGER THAN %d DAYS. Raise them with the owner or drop them on "
              "purpose. A parked application nobody mentions again is a slower kill." % (len(stale), STALE_DAYS))
        return 1
    return 0


SELF_TEST_ROWS = [
    ("ACo", "r1", "u", "account", "2026-08-19", "PARKED"),
    ("BCo", "r2", "u", "captcha", "2026-07-01", "PARKED"),
    ("CCo", "r3", "u", "account", "2026-07-01", "DONE"),
    ("DCo", "r4", "u", "account", "2026-07-01", "PARKED"),
    ("DCo", "r4", "u", "account | KILLED 2026-08-28: appended by hand", "2026-08-28", "KILLED"),
]
TWO_ROLE_ROWS = [
    ("ECo", "Growth Intern", "u", "account", "2026-08-19", "PARKED"),
    ("ECo", "Junior Analyst", "u", "account", "2026-08-19", "PARKED"),
]


def self_test():
    print("SELF TEST. A queue that never complains is a queue nobody reads.\n")
    global today
    real = today
    today = lambda: datetime.date(2026, 8, 20)          # noqa: E731

    def mk(extra=()):
        lines = HEADER.splitlines() + ["\t".join(r) for r in SELF_TEST_ROWS + list(extra)]
        return lines, parse(lines)
    _, rows = mk()
    current = latest_per_company_role(rows)
    parked = [r for r in current if r["status"] == "PARKED"]
    stale = [r for r in parked if (today() - datetime.date.fromisoformat(r["parked_on"])).days > STALE_DAYS]
    checks = [("a DONE row is not counted as waiting", len(parked) == 2),
              ("a 1-day-old park is not stale", not any(r["company"] == "ACo" for r in stale)),
              ("a 50-day-old park IS stale and must exit 1", any(r["company"] == "BCo" for r in stale)),
              ("a later KILLED row supersedes an earlier PARKED row for the same company and role",
               not any(r["company"] == "DCo" for r in parked))]
    _, r1 = mk(TWO_ROLE_ROWS)
    hit1, _, code1 = _close_rows(r1, "ECo", None, "x", "DONE")
    _, r2 = mk(TWO_ROLE_ROWS)
    hit2, _, code2 = _close_rows(r2, "ECo", "growth intern", "x", "DONE")
    _, r3 = mk(TWO_ROLE_ROWS)
    hit3, _, code3 = _close_rows(r3, "ECo", "No Such Role", "", "DROPPED")
    _, r4 = mk(TWO_ROLE_ROWS)
    hit4, _, code4 = _close_rows(r4, "ACo", None, "", "DONE")
    checks += [
        ("two PARKED roles at one company, no --role: REFUSED, exit 2, nothing changed",
         code1 == 2 and not hit1 and all(r["status"] == "PARKED" for r in r1 if r["company"] == "ECo")),
        ("two PARKED roles, --role names one: only that row closes",
         code2 == 0 and len(hit2) == 1 and hit2[0]["role"] == "Growth Intern"
         and [r["status"] for r in r2 if r["company"] == "ECo"] == ["DONE", "PARKED"]),
        ("--role that matches nothing: exit 2, nothing changed",
         code3 == 2 and not hit3 and all(r["status"] == "PARKED" for r in r3 if r["company"] == "ECo")),
        ("one PARKED role, no --role: closes", code4 == 0 and len(hit4) == 1 and hit4[0]["status"] == "DONE"),
    ]
    import tempfile
    d = tempfile.mkdtemp(prefix="parked-selftest-")
    p = os.path.join(d, "PARKED.tsv")
    lines, rows = mk(TWO_ROLE_ROWS)
    lines = ["# a long owner header", "#   kept exactly"] + lines
    with io.open(p, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    lines = _read_lines(p)
    rows = parse(lines)
    hit, _, _ = _close_rows(rows, "ECo", "Junior Analyst", "submitted by the owner", "DONE")
    rewrite(lines, hit, p)
    after = _read_lines(p)
    checks += [
        ("a close keeps every comment line and every other row as it was",
         len(after) == len(lines) and after[:4] == lines[:4]
         and sum(a != b for a, b in zip(after, lines)) == 1),
        ("the closed row carries DONE and the note", after[-1].endswith("\tDONE")
         and "DONE 2026-08-20: submitted by the owner" in after[-1]),
    ]
    bad = 0
    for name, good in checks:
        bad += not good
        print("  [%s] %s" % ("ok " if good else "BAD", name))
    today = real
    print()
    if bad:
        print("%d CASE(S) WRONG. Do not trust this queue." % bad)
        return 1
    print("All %d correct. The case that matters is the third: a park that goes quiet must be LOUD."
          % len(checks))
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if not argv:
        return cmd_list()
    c = argv[0]
    if c == "add":
        return cmd_add(argv[1:])
    if c == "done":
        return _close(argv[1:], "DONE", "done")
    if c == "drop":
        return _close(argv[1:], "DROPPED", "drop")
    if c == "list":
        return cmd_list()
    print("CANNOT RUN: unknown command %r. Use add, done, drop, list or --self-test." % c)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
