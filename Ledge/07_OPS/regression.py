#!/usr/bin/env python3
"""
REGRESSION. Build every application entry and diff against the baseline.

The CV gates protect one CV. Nothing protected the others. In real use one full build found 18
crashes, 3 banned-term failures and 15 redundancy failures sitting in the entries, none of which a
single build would have surfaced.

Run this after ANY edit to an entry in 02_ENGINE/entries/, to facts.json or to build.py.

USAGE
  python3 07_OPS/regression.py                 build all, compare to baseline
  python3 07_OPS/regression.py --baseline      record the current state as OK
  python3 07_OPS/regression.py --only example-gmbh-data-analyst   one plan, by slug
  python3 07_OPS/regression.py --strict        exit 1 on any NEW failure
  python3 07_OPS/regression.py --self-test     prove the guards fail on bad input

EXIT CODES. 0 ran and found nothing new. 1 ran and found a regression.
2 COULD NOT RUN, which is a fault in this script's setup and never a finding against anyone's work.
Never read 2 as 0.

A fresh Ledge has no entries and no baseline, so this exits 2 until the first application is built
and you record a baseline with --baseline.
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

# One baseline, in one place. Override with LEDGE_BASELINE or --baseline-file.
BASELINE = os.environ.get("LEDGE_BASELINE") or str(ledgecfg.path("02_ENGINE", "baseline.json"))
FAIL_LINE = re.compile(r"^(?:\w+\s+)?FAIL\s+(.*)$")


def load_baseline(path):
    """Read the per-entry shape {"Company": ["PASS"|"FAIL", "detail"]} and the older
    {"passing": [...], "failing": {...}} shape, so neither silently reads as 'no baseline'."""
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    if "passing" in d or "failing" in d:
        return set(d.get("passing", [])), set(d.get("failing", {}))
    p = {k for k, v in d.items() if (v[0] if isinstance(v, list) else v) == "PASS"}
    f = {k for k, v in d.items() if (v[0] if isinstance(v, list) else v) != "PASS"}
    return p, f


def save_baseline(path, passing, failing):
    out = {k: ["PASS", ""] for k in passing}
    for k, msgs in failing.items():
        out[k] = ["FAIL", msgs[0] if msgs else "FAIL"]
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(dict(sorted(out.items())), fh, indent=1)


def entries(engine_dir):
    """(slugs, problems) from 02_ENGINE/entries/<slug>.json. Templates (name starting with _) and
    tailor_variants drafts (*.auto.json) are not applications. A plan whose "slug" field names a
    different file is a problem: build.py loads plans by file name. Raises SystemExit on a setup fault."""
    d = os.path.join(engine_dir, "entries")
    if not os.path.isdir(d):
        raise SystemExit("CANNOT RUN: no entries/ at %s. Setup fault, not a finding." % d)
    keys, problems = [], []
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".json") or fn.startswith("_") or fn.endswith(".auto.json"):
            continue
        slug = fn[:-5]
        try:
            with open(os.path.join(d, fn), encoding="utf-8") as fh:
                declared = json.load(fh).get("slug")
        except ValueError as exc:
            raise SystemExit("CANNOT RUN: %s is not valid JSON: %s" % (fn, exc))
        if declared not in (None, slug):
            problems.append("%s says slug %r" % (fn, declared))
        keys.append(slug)
    return keys, problems


def build(engine_dir, company, out_dir):
    env = dict(os.environ, CV_OUT=out_dir, LEDGE_HOME=str(ledgecfg.home()))
    try:
        r = subprocess.run([sys.executable, "build.py", company], cwd=engine_dir,
                           capture_output=True, text=True, env=env, timeout=120)
    except subprocess.TimeoutExpired:
        # A hang is that entry's failure, not a reason to abandon the sweep.
        return ["CRASH: build timed out after 120s"]
    out = r.stdout + r.stderr
    # build.py prints "FAIL  ..." and, for a named check group, "norms FAIL  ...".
    fails = [m.group(1).strip() for m in (FAIL_LINE.match(ln.strip()) for ln in out.splitlines()) if m]
    if r.returncode != 0 and not fails:
        last = [ln for ln in out.strip().splitlines() if ln.strip()]
        fails = ["CRASH: " + (last[-1][:120] if last else "no output")]
    return fails


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", default=str(ledgecfg.path("02_ENGINE")),
                    help="folder holding build.py. Defaults to this Ledge's 02_ENGINE, never the cwd.")
    ap.add_argument("--out", default=None, help="where test PDFs go. Defaults to a new temporary folder.")
    ap.add_argument("--baseline", action="store_true", help="record current state as the baseline")
    ap.add_argument("--only")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--baseline-file", default=BASELINE)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()

    if a.self_test:
        return self_test()
    baseline_path = a.baseline_file

    engine = os.path.abspath(a.engine)
    if not os.path.exists(os.path.join(engine, "build.py")):
        print(f"CANNOT RUN  no build.py in {engine}", file=sys.stderr)
        print("This is a fault in this script's setup, NOT a finding about any work.", file=sys.stderr)
        return 2

    try:
        keys, dupes = entries(engine)
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 2
    if dupes:
        print(f"FAIL  plan files whose slug field disagrees with their file name: {dupes}")
        if a.strict:
            return 1

    # An empty sweep that reports success has checked nothing. Setup fault, exit 2.
    if not keys and not a.only:
        print("CANNOT RUN  02_ENGINE/entries/ holds no entries, so there is nothing to compare and a green "
              "result would be meaningless.", file=sys.stderr)
        return 2

    todo = [a.only] if a.only else keys
    out_dir = a.out or tempfile.mkdtemp(prefix="ledge-regression-")
    os.makedirs(out_dir, exist_ok=True)

    results = {}
    for i, k in enumerate(todo, 1):
        results[k] = build(engine, k, out_dir)
        print(f"\r  building {i}/{len(todo)} ", end="", file=sys.stderr, flush=True)
    print("\r" + " " * 30 + "\r", end="", file=sys.stderr)

    passing = sorted(k for k, v in results.items() if not v)
    failing = {k: v for k, v in results.items() if v}

    # A BROKEN ENVIRONMENT IS NOT A HUNDRED BROKEN ENTRIES. If every entry crashed the same way
    # (missing font, missing fpdf2), that is one environment fault: say so once and exit 2.
    if len(todo) > 1 and not passing:
        sigs = {v[0].split(":")[0].strip() for v in failing.values() if v}
        if len(sigs) == 1 and next(iter(sigs)) == "CRASH":
            detail = next(iter(failing.values()))[0]
            print(f"CANNOT RUN  all {len(todo)} entries failed identically.", file=sys.stderr)
            print(f"  {detail}", file=sys.stderr)
            print("Every entry failing the same way is one environment fault, not a regression in the entries. "
                  "Check pip install -r 02_ENGINE/requirements.txt and the fonts in 02_ENGINE/fonts.",
                  file=sys.stderr)
            return 2

    if a.baseline:
        save_baseline(baseline_path, passing, failing)
        print(f"baseline recorded at {baseline_path}: {len(passing)} passing, {len(failing)} failing")
        return 0

    # No baseline is a setup fault, exit 2, never 0. Falling through to an empty baseline once made
    # --strict unable to ever return 1, so a run where every entry crashed exited 0.
    if not os.path.exists(baseline_path):
        print(f"CANNOT RUN  no baseline at {baseline_path}", file=sys.stderr)
        print("Nothing to compare against, so this run proves nothing and must not report success. Record one "
              "with --baseline once the current state is the state you want to defend.", file=sys.stderr)
        return 2
    try:
        base_pass, base_fail = load_baseline(baseline_path)
    except (ValueError, KeyError, IndexError, TypeError) as e:
        print(f"CANNOT RUN  baseline at {baseline_path} is unreadable: {e}", file=sys.stderr)
        return 2

    now_pass, now_fail = set(passing), set(failing)
    broke = sorted(now_fail & base_pass)
    fixed = sorted(now_pass & base_fail)
    still = sorted(now_fail & base_fail)
    newk = sorted(now_fail - base_fail - base_pass)

    kinds = collections.Counter()
    for v in failing.values():
        for f in v:
            kinds[re.sub(r" is \d+ words.*", " over the word ceiling", re.sub(r":.*", "", f))[:58]] += 1

    print(f"TOTAL {len(results)}   PASS {len(passing)}   FAIL {len(failing)}")
    print(f"baseline was  PASS {len(base_pass)}   FAIL {len(base_fail)}   ({baseline_path})")
    print()
    if broke:
        print(f"!! REGRESSIONS, {len(broke)} entries that used to build and now do not:")
        for k in broke:
            print(f"     {k}: {failing[k][0][:90]}")
        print()
    if fixed:
        print(f"++ FIXED, {len(fixed)}: {', '.join(fixed)}\n")
    if newk:
        print(f"?? NEW entries that fail on arrival, {len(newk)}: {', '.join(newk)}\n")
    if still:
        print(f"== known failures carried forward: {len(still)}\n")
    print("failure types:")
    for t, n in kinds.most_common():
        print(f"  {n:3d}  {t}")

    return 1 if (a.strict and (broke or dupes)) else 0


def self_test():
    """Make every guard fail on purpose before trusting it."""
    print("SELF-TEST: the guards that used to return 0 while checking nothing.\n")
    cases, ok = [], True
    with tempfile.TemporaryDirectory() as d:
        per_entry = os.path.join(d, "per_entry.json")
        legacy = os.path.join(d, "legacy.json")
        with open(per_entry, "w") as fh:
            json.dump({"A": ["PASS", ""], "B": ["FAIL", "too long"]}, fh)
        with open(legacy, "w") as fh:
            json.dump({"passing": ["A"], "failing": {"B": ["too long"]}}, fh)
        want = ({"A"}, {"B"})
        cases.append(("per-entry baseline shape loads", load_baseline(per_entry) == want))
        cases.append(("older baseline shape still loads", load_baseline(legacy) == want))
        rt = os.path.join(d, "rt.json")
        save_baseline(rt, ["A"], {"B": ["too long"]})
        cases.append(("saved baseline reads back identically", load_baseline(rt) == want))

        # A fake engine whose build.py always passes: the baseline guards must still refuse.
        eng = os.path.join(d, "engine")
        os.makedirs(os.path.join(eng, "entries"))
        with open(os.path.join(eng, "build.py"), "w") as fh:
            fh.write("print('PASS  built')\n")
        with open(os.path.join(eng, "entries", "a.json"), "w") as fh:
            json.dump({"company": "Example GmbH"}, fh)
        missing = os.path.join(d, "nope.json")
        cases.append(("missing baseline exits 2, not 0",
                      main_exit(["--engine", eng, "--baseline-file", missing, "--strict", "--out", d]) == 2))
        bad = os.path.join(d, "bad.json")
        with open(bad, "w") as fh:
            fh.write("{not json")
        cases.append(("corrupt baseline exits 2, not 0",
                      main_exit(["--engine", eng, "--baseline-file", bad, "--strict", "--out", d]) == 2))
        os.makedirs(os.path.join(d, "empty", "entries"))
        with open(os.path.join(d, "empty", "build.py"), "w") as fh:
            fh.write("print('PASS')\n")
        cases.append(("no entries exits 2, not 0",
                      main_exit(["--engine", os.path.join(d, "empty"), "--baseline-file", per_entry, "--out", d]) == 2))
        with open(os.path.join(eng, "build.py"), "w") as fh:
            fh.write("print('FAIL  banned terms present')\nraise SystemExit(1)\n")
        good_base = os.path.join(d, "good.json")
        save_baseline(good_base, ["a"], {})
        cases.append(("an entry that used to pass and now fails exits 1 under --strict",
                      main_exit(["--engine", eng, "--baseline-file", good_base, "--strict", "--out", d]) == 1))

    for name, good in cases:
        ok = ok and good
        print(f"  {'PASS' if good else 'FAIL'}  {name}")
    print("\n" + ("SELF-TEST PASSED. A run that cannot compare says so and exits 2." if ok else "SELF-TEST FAILED."))
    return 0 if ok else 1


def main_exit(argv):
    """Run main() with a given argv and return its exit code, for the self-test."""
    saved = sys.argv
    try:
        sys.argv = ["regression.py"] + argv
        return main()
    finally:
        sys.argv = saved


if __name__ == "__main__":
    sys.exit(main())
