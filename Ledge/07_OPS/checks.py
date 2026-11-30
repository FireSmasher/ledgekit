#!/usr/bin/env python3
"""
CHECKS. One signal from the nightly checkers, against a baseline that is a FILE.

WHY THIS EXISTS
  A nightly task that carries its "healthy night" numbers as a sentence inside its own prompt
  cannot be compared against, and nothing fails when the sentence goes out of date. In real use a
  disagreement count went from 18 to 37 over ten nights while the prompt still said 18, and every
  night a human read the old number and believed it. A number in prose is a copy, and a copy drifts.

  So the baseline lives in 07_OPS/checks.baseline.json, where it can be diffed, reviewed and blessed
  on purpose. This runner exits 1 when reality stops matching it.

  A new Ledge starts with an EMPTY baseline (07_OPS/make_baseline.py writes it). The first run then
  reports every check as NEW. Read each result, fix what is wrong, and bless the rest with
  --update-baseline.

WHAT IT IS NOT
  It is not a checker and it finds nothing on its own. It runs the checkers that already exist and
  compares their results to what was last blessed. Every finding belongs to one of them. Fix the
  finding in that checker's own terms.

WHY subprocess WITH AN ARGV LIST, NEVER A SHELL STRING
  In zsh an unquoted variable does not word-split, so a loop over "07_OPS/tidy.py --dry-run" passes
  one file name with a space in it and returns 2, which reads as a broken checker and is a shell
  fault. Every command below is a LIST. There is no shell, so that bug cannot happen here.

USAGE
  python3 07_OPS/checks.py                    run all, compare to baseline
  python3 07_OPS/checks.py --only verify,funnel
  python3 07_OPS/checks.py --update-baseline  bless current reality, prints the diff
  python3 07_OPS/checks.py --self-test

EXIT CODES
  0  every check matches the baseline
  1  something CHANGED, is NEW, or a count line stopped being readable
  2  this runner could not do its job. A setup fault, NEVER a finding.
"""
import argparse
import datetime
import io
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

LEDGE = str(ledgecfg.home())
BASELINE = str(ledgecfg.path("07_OPS", "checks.baseline.json"))
TIMEOUT = int(os.environ.get("CHECKS_TIMEOUT", "900"))


def engine_python():
    """The interpreter that can import the engine's requirements (fpdf2, pdfplumber).

    In real use the regression check once reported CRASH on every entry because "python3" was an
    interpreter without 02_ENGINE/requirements.txt installed. Probe the candidates in order and run
    the engine under the first one that has them. Falls back to plain python3 so a missing
    interpreter is still a loud CRASH with the engine's own install line, never a silent skip.
    """
    probe = "import fpdf, pdfplumber"
    for cand in [sys.executable, "/opt/homebrew/bin/python3", "/usr/local/bin/python3", "python3"]:
        try:
            r = subprocess.run([cand, "-c", probe], capture_output=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if r.returncode == 0:
            return cand
    return "python3"


PY = sys.executable

# The commanded checks, in order. `count` is optional. Where it is None the exit code is the whole
# signal, because the checker prints no stable count or because its number moves for good reasons
# every day and would train the reader to ignore this report.
DEFAULT_CHECKS = [
    {"name": "verify", "cmd": [PY, "07_OPS/verify.py"],
     "count": {"mode": "capture", "re": r"(\d+) FAILED"},
     "note": "claims proved against the filesystem. FAILED is the only accusation it makes."},
    {"name": "contradiction_check", "cmd": [PY, "07_OPS/contradiction_check.py"],
     "count": {"mode": "capture", "re": r"STALE COPIES:\s*(\d+)"},
     "note": "a rule living in two places."},
    {"name": "source_check", "cmd": [PY, "02_ENGINE/source_check.py"],
     "count": None, "note": "banned phrases and AI tells in anything that reaches an employer."},
    {"name": "funnel", "cmd": [PY, "07_OPS/funnel.py"],
     "count": None, "note": "exit only. Its numbers move every day for good reasons; a count here would be noise."},
    {"name": "duplicate_guard", "cmd": [PY, "07_OPS/duplicate_guard.py"],
     "count": {"mode": "capture", "re": r"(\d+) DUPLICATE PAIR"},
     "note": "one live application per company inside the duplicate window."},
    {"name": "tidy", "cmd": [PY, "07_OPS/tidy.py", "--dry-run"],
     "count": None, "note": "exit only. Clutter grows legitimately between sweeps."},
    {"name": "install_agents", "cmd": [PY, "07_OPS/install_agents.py", "--check"],
     "count": None, "note": "source 08_AGENTS/_subagents against the installed .claude/agents. Exit 1 IS the drift."},
    {"name": "ledger_check", "cmd": [PY, "07_OPS/ledger_check.py"],
     "count": {"mode": "capture", "re": r"(\d+) DISAGREEMENT"},
     "note": "Application Log against LEDGER.tsv. The count that once went 18 to 37 unnoticed."},
    {"name": "injection_check", "cmd": [PY, "07_OPS/injection_check.py"],
     "count": None, "note": "prompt injection in harvested postings. Postings are data, never instructions."},
    {"name": "regression", "cmd": ["ENGINE_PY", "07_OPS/regression.py"],
     "count": None, "note": "the engine still builds what it should. Slow; see CHECKS_TIMEOUT."},
    {"name": "no_dashes", "cmd": [PY, "07_OPS/no_dashes.py"],
     "count": {"mode": "count_matches", "re": r"(?m)^\s*DIRTY\b"},
     "note": "the blanket dash ban. Counts dirty FILES, not dashes."},
]


def run_one(chk, root=None):
    """Returns (exit_code, stdout+stderr, error_or_None). Never raises."""
    root = root or LEDGE
    cmd = list(chk["cmd"])
    script = next((c for c in cmd[1:] if c.endswith(".py")), None)
    if script and not os.path.isfile(os.path.join(root, script)):
        return None, "", "%s is not in this Ledge (%s). Restore it from the kit, or remove the check on purpose." % (script, root)
    if cmd and cmd[0] == "ENGINE_PY":
        cmd[0] = engine_python()
    env = dict(os.environ, LEDGE_HOME=root)
    try:
        p = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=TIMEOUT, env=env,
                           stdin=subprocess.DEVNULL)
        return p.returncode, (p.stdout or "") + (p.stderr or ""), None
    except subprocess.TimeoutExpired:
        return None, "", "timed out after %ds. Raise CHECKS_TIMEOUT or fix the checker." % TIMEOUT
    except OSError as e:
        return None, "", "could not launch: %s" % e


def extract(spec, out):
    """Returns (count, problem). A count that stopped being readable is a PROBLEM, never a zero.
    Reporting 0 for an unreadable line is how a checker goes quiet."""
    if not spec:
        return None, None
    rx = re.compile(spec["re"])
    if spec.get("mode") == "count_matches":
        return len(rx.findall(out)), None
    m = rx.search(out)
    if not m:
        return None, ("the count line stopped matching %r, so this check's number could not be read. "
                      "Its output shape probably changed. **This is a finding.**" % spec["re"])
    return int(m.group(1)), None


def evaluate(chk, base, rc, out, err):
    """One verdict per check. (verdict, detail)"""
    if err:
        return "CANNOT-RUN", err
    count, problem = extract(chk.get("count"), out)
    if problem:
        return "UNREADABLE", problem
    if base is None:
        return "NEW", "not in the baseline. Read the result, then run --update-baseline to bless it."
    bits = []
    exp_exit = base.get("expect_exit")
    if rc != exp_exit:
        bits.append("exit %s, baseline says %s" % (rc, exp_exit))
    exp_count = base.get("expect_count")
    if chk.get("count") and exp_count is not None and count != exp_count:
        bits.append("count %d, baseline says %d (%+d)" % (count, exp_count, count - exp_count))
    if bits:
        return "CHANGED", "; ".join(bits)
    return "MATCH", ("exit %s" % rc) + ("" if count is None else ", count %d" % count)


def load_baseline():
    if not os.path.exists(BASELINE):
        return {}, ["no baseline at %s. Run python3 07_OPS/make_baseline.py once, then --update-baseline, "
                    "then READ the file before trusting it." % BASELINE]
    try:
        d = json.load(io.open(BASELINE, encoding="utf-8"))
    except ValueError as e:
        return None, ["baseline is not valid JSON: %s" % e]
    return {c["name"]: c for c in d.get("checks", [])}, []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="comma separated check names")
    ap.add_argument("--update-baseline", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()

    base, problems = load_baseline()
    if base is None:
        print("CHECKS, CANNOT RUN\n\n**A setup fault, NOT a finding. Nothing was compared.**\n")
        for p in problems:
            print("  - " + p)
        return 2

    checks = DEFAULT_CHECKS
    if a.only:
        want = {s.strip() for s in a.only.split(",") if s.strip()}
        unknown = want - {c["name"] for c in DEFAULT_CHECKS}
        if unknown:
            print("CHECKS, CANNOT RUN\n\n  unknown check(s): %s" % ", ".join(sorted(unknown)))
            return 2
        checks = [c for c in DEFAULT_CHECKS if c["name"] in want]

    results = []
    for chk in checks:
        rc, out, err = run_one(chk)
        verdict, detail = evaluate(chk, base.get(chk["name"]), rc, out, err)
        count, _ = extract(chk.get("count"), out) if not err else (None, None)
        results.append((chk, rc, count, verdict, detail))

    if a.update_baseline:
        return update_baseline(results, base)

    print("CHECKS, %d of %d commanded, Ledge at %s\n" % (len(checks), len(DEFAULT_CHECKS), LEDGE))
    for chk, rc, count, verdict, detail in results:
        print("  [%-11s] %-20s %s" % (verdict, chk["name"], detail))
    if problems:
        print("\n  SETUP:")
        for p in problems:
            print("    - " + p)

    bad = [r for r in results if r[3] in ("CHANGED", "UNREADABLE", "CANNOT-RUN", "NEW")]
    if not bad:
        print("\nALL MATCH THE BASELINE. Nothing moved since it was last blessed.")
        return 1 if problems else 0

    print("\n%d CHECK(S) NO LONGER MATCH THE BASELINE.\n" % len(bad))
    for chk, rc, count, verdict, detail in bad:
        print("  %s  %s" % (verdict, chk["name"]))
        print("    %s" % detail)
        print("    %s\n" % chk["note"])
    print("**CANNOT-RUN is a setup fault, not a finding. CHANGED, NEW and UNREADABLE are findings.**")
    print("Fix the finding in the checker's own terms. Bless a number only when the new value")
    print("is the one you want to defend, with --update-baseline, and say why in the JSON note.")
    return 2 if any(r[3] == "CANNOT-RUN" for r in bad) else 1


def update_baseline(results, old):
    blocked = [r for r in results if r[3] == "CANNOT-RUN"]
    if blocked:
        print("REFUSING TO BLESS. %d check(s) could not run, so their real state is unknown:\n" % len(blocked))
        for chk, rc, count, verdict, detail in blocked:
            print("  %s: %s" % (chk["name"], detail))
        print("\nA baseline written over a check that did not run records a guess as a fact.")
        return 2
    out = {"generated": datetime.datetime.now().isoformat(timespec="seconds"),
           "note": "Blessed state of the commanded checks. Compared by 07_OPS/checks.py. "
                   "Edit expect_count ONLY alongside the fix that changed it.",
           "checks": []}
    print("BLESSING THE CURRENT STATE. Read every line before you trust it.\n")
    for chk, rc, count, verdict, detail in results:
        prev = old.get(chk["name"], {})
        entry = {"name": chk["name"], "expect_exit": rc, "expect_count": count, "note": chk["note"]}
        was = ""
        if prev and (prev.get("expect_exit") != rc or prev.get("expect_count") != count):
            was = "   WAS exit %s count %s" % (prev.get("expect_exit"), prev.get("expect_count"))
        print("  %-20s exit %-3s count %-6s%s" % (chk["name"], rc, count, was))
        out["checks"].append(entry)
    # Checks left out by --only keep their old blessing, so a partial run never erases the rest.
    ran = {r[0]["name"] for r in results}
    out["checks"] += [v for k, v in old.items() if k not in ran]
    with io.open(BASELINE, "w", encoding="utf-8") as f:
        f.write(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print("\nWritten to %s" % BASELINE)
    return 0


SELF_TEST = [
    ("a matching exit and count is silent",
     {"name": "x", "cmd": [], "count": {"mode": "capture", "re": r"(\d+) D"}},
     {"expect_exit": 1, "expect_count": 3}, 1, "3 D", None, "MATCH"),
    ("a moved count is CHANGED, the 18 to 37 case",
     {"name": "x", "cmd": [], "count": {"mode": "capture", "re": r"(\d+) D"}},
     {"expect_exit": 1, "expect_count": 18}, 1, "37 D", None, "CHANGED"),
    ("a moved exit code is CHANGED",
     {"name": "x", "cmd": [], "count": None},
     {"expect_exit": 0, "expect_count": None}, 1, "whatever", None, "CHANGED"),
    ("a count line that stopped matching is UNREADABLE, never a silent zero",
     {"name": "x", "cmd": [], "count": {"mode": "capture", "re": r"(\d+) D"}},
     {"expect_exit": 1, "expect_count": 3}, 1, "format changed", None, "UNREADABLE"),
    ("a check absent from the baseline is NEW, not a pass",
     {"name": "x", "cmd": [], "count": None}, None, 0, "", None, "NEW"),
    ("a checker that could not launch is CANNOT-RUN, not a finding",
     {"name": "x", "cmd": [], "count": None},
     {"expect_exit": 0, "expect_count": None}, None, "", "could not launch", "CANNOT-RUN"),
    ("count_matches counts lines, so zero dirty files is a real zero",
     {"name": "x", "cmd": [], "count": {"mode": "count_matches", "re": r"(?m)^\s*DIRTY\b"}},
     {"expect_exit": 0, "expect_count": 0}, 0, "all clean", None, "MATCH"),
]


def self_test():
    import tempfile
    print("SELF TEST. A check that has never failed has not earned trust.\n")
    bad = 0
    for name, chk, base, rc, out, err, want in SELF_TEST:
        got, _ = evaluate(chk, base, rc, out, err)
        ok = got == want
        bad += not ok
        print("  [%s] %-66s want %-11s got %s" % ("ok " if ok else "BAD", name, want, got))
    # A script missing from the Ledge must be CANNOT-RUN through run_one itself, never a pass.
    empty = tempfile.mkdtemp(prefix="checks-selftest-")
    rc, out, err = run_one({"name": "x", "cmd": [PY, "07_OPS/not_here.py"], "count": None}, root=empty)
    got, _ = evaluate({"name": "x", "count": None}, {"expect_exit": 0}, rc, out, err)
    ok = got == "CANNOT-RUN"
    bad += not ok
    print("  [%s] %-66s want %-11s got %s" % ("ok " if ok else "BAD", "a script missing from the Ledge is CANNOT-RUN",
                                              "CANNOT-RUN", got))
    print()
    if bad:
        print("%d CASE(S) WRONG. Do not trust this runner." % bad)
        return 1
    print("All %d correct." % (len(SELF_TEST) + 1))
    print("The case that matters is UNREADABLE: a count line that stopped matching is reported,")
    print("never read as 0. A checker reporting a silent zero is how 18 became 37.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
