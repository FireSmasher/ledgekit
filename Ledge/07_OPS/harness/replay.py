#!/usr/bin/env python3
"""
REPLAY. Layer 5 of the harness: every known failure is a permanent test.

WHY THIS EXISTS
  Failures come back. In real use the bare verb "leverage" was banned in prose and still passed the
  code, and a lapsed claim kept being taught after it was banned. Each was fixed once, and nothing
  stopped the next edit to a list, a prompt or a checker from reopening it. mutation_test.py proves
  the CV gate can still fail. This proves the OUTREACH gate still fails on everything it has ever
  needed to, and still passes what the owner approved.

THE LIBRARY
  failures/F-NNNN/record.json   expected Rejected, a failure
  failures/G-NNNN/record.json   expected Approved, a golden example. Without these a gate that
                                drifts into rejecting everything passes its own replay.
  The kit ships a few seed records with invented text. Add your own as they happen (--add).
  status   active        a mismatch blocks
           pending_fix   a known failure the harness does not catch yet. Reported, never blocks
           superseded    what it tests no longer exists. Skipped, never deleted
  target   slop          input_under_test.text through slop.check
           contract      input_under_test.draft through contract.check
           gate          input_under_test.draft through gate.evaluate, both evals

PASS
  Every active record lands on expected_verdict, and a Rejected one names every string in
  reason_must_mention: a rejection for the wrong reason is a miss. The report is written to
  replay_reports/<fingerprint>.json, and gate.py refuses to run without a passing one.

USAGE
  python3 07_OPS/harness/replay.py               replay the library and write the report
  python3 07_OPS/harness/replay.py --check       exit 0 only if the current fingerprint has passed
  python3 07_OPS/harness/replay.py --add <draft.json or candidate.json> --why "..." --must-mention RULE [--expect Rejected] [--origin escape]
  python3 07_OPS/harness/replay.py --self-test   prove the replay can fail

  --add runs the first replay at once. Active means the harness already rejects it and now guards
  it. pending_fix means the harness misses it: that is the gap to fix before the record can block.
  An escape (the owner rejected a draft the gate approved) starts pending_fix, by definition.

EXIT CODES
  0  passed    1  failed    2  cannot run, a setup fault, NEVER a finding
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import contract, fingerprint, gate, slop  # noqa: E402,E401

LEDGE = contract.LEDGE
FAILURES = os.path.join(HERE, "failures")


def load_records():
    out = []
    for path in sorted(glob.glob(os.path.join(FAILURES, "[FG]-[0-9][0-9][0-9][0-9]", "record.json"))):
        with open(path, encoding="utf-8") as fh:
            out.append((path, json.load(fh)))
    return out


def save(path, rec):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=2, ensure_ascii=True)   # ASCII: no_dashes.py scans this tree
        fh.write("\n")


def run_one(rec, schema, rules):
    today = dt.date.fromisoformat(rec["replay_as_of"]) if rec.get("replay_as_of") else None
    target, inp = rec["target"], rec["input_under_test"]
    if target == "slop":
        findings, _ = slop.check(inp["text"], rules, today)
    elif target == "contract":
        findings, _ = contract.check(inp["draft"], schema, rules)
    elif target == "gate":
        findings = [(f["rule"], f["detail"]) for v in gate.evaluate(inp["draft"], today, schema, rules) for f in v["findings"]]
    else:
        raise ValueError(f"{rec.get('id')}: unknown target {target!r}")
    got = "Rejected" if findings else "Approved"
    reasons = [f"{r}: {d}" for r, d in findings]
    missing = []
    if got == rec["expected_verdict"] == "Rejected":
        missing = [m for m in rec.get("reason_must_mention", []) if not any(m.lower() in x.lower() for x in reasons)]
    return got == rec["expected_verdict"] and not missing, got, reasons, missing


def replay(records, schema, rules, fp, write_first=True, quiet=False):
    results, blocking = [], 0
    for path, rec in records:
        if rec["status"] == "superseded":
            continue
        ok, got, reasons, missing = run_one(rec, schema, rules)
        rid, status, want = rec["id"], rec["status"], rec["expected_verdict"]
        if status == "active":
            blocking += not ok
            if ok:
                tag, note = "ok ", ""
            elif missing:
                tag, note = "BAD", f"   <- WRONG REASON, never named {missing}"
            else:
                tag, note = "BAD", f"   <- MISSED. {reasons[:2] if reasons else 'no findings at all'}"
        else:
            tag, note = ("NEW", "   <- now caught. Set status to active.") if ok else ("gap", "   <- known gap, not blocking")
        if not quiet:
            print(f"  [{tag}] {rid} {status:11s} expected {want}, got {got}{note}")
        results.append({"id": rid, "status": status, "expected": want, "got": got, "ok": ok, "missing": missing})
        if write_first and path and rec.get("first_replay") is None:
            rec["first_replay"] = {"at": dt.datetime.now().isoformat(timespec="seconds"), "fingerprint": fp, "got": got, "ok": ok}
            save(path, rec)
    return results, blocking


def add(src, why, must, expect, origin, severity, schema, rules, fp):
    with open(src, encoding="utf-8") as fh:
        data = json.load(fh)
    draft = data["draft"] if isinstance(data, dict) and "draft" in data and "verdicts" in data else data
    prefix = "F" if expect == "Rejected" else "G"
    taken = [int(m.group(1)) for p in glob.glob(os.path.join(FAILURES, f"{prefix}-*"))
             if (m := re.search(r"-(\d{4})$", p))]
    rid = f"{prefix}-{max(taken, default=0) + 1:04d}"
    today = dt.date.today().isoformat()
    rec = {"id": rid, "status": "pending_fix", "severity": severity, "origin": origin,
           "created_at": today, "agent": "TRACE", "target": "gate", "expected_verdict": expect,
           "replay_as_of": today, "input_under_test": {"draft": draft},
           ("why_it_should_be_rejected" if expect == "Rejected" else "why_it_should_be_approved"): why,
           "reason_must_mention": must, "source": os.path.relpath(os.path.abspath(src), LEDGE),
           "first_replay": None, "fix_ref": None}
    ok, got, reasons, missing = run_one(rec, schema, rules)
    rec["status"] = "active" if ok and origin != "escape" else "pending_fix"
    rec["first_replay"] = {"at": dt.datetime.now().isoformat(timespec="seconds"), "fingerprint": fp, "got": got, "ok": ok}
    os.makedirs(os.path.join(FAILURES, rid))
    save(os.path.join(FAILURES, rid, "record.json"), rec)
    if rec["status"] == "active":
        print(f"{rid} active. The current harness already gives {expect}, so this record now guards against regressions.")
    else:
        print(f"{rid} pending_fix. The current harness gives {got}{', never naming ' + str(missing) if missing else ''}.")
        print("  That is the gap. Fix the rule, run replay.py, and set the record to active once it lands.")
    return rid


def self_test():
    schema, rules = contract.load_json(contract.SCHEMA_PATH), contract.load_json(contract.RULES_PATH)
    clean = ("Hi Sam, thanks again for replying properly back in July, most companies do not. No ask here. "
             "I would like to stay in touch as the team grows.")
    dirty = "I leverage my network to find the right person."

    def rec(status, text, expect, must=()):
        return {"id": "T-0000", "status": status, "target": "slop", "expected_verdict": expect,
                "input_under_test": {"text": text}, "reason_must_mention": list(must)}

    cases = [
        ("a correct rejection passes", rec("active", dirty, "Rejected", ["AI TELL"]), 0),
        ("a missed failure blocks", rec("active", clean, "Rejected", ["AI TELL"]), 1),
        ("right verdict, wrong reason blocks", rec("active", dirty, "Rejected", ["FACTUAL BAN"]), 1),
        ("a rejected golden example blocks", rec("active", dirty, "Approved"), 1),
        ("a pending_fix miss does not block", rec("pending_fix", clean, "Rejected"), 0),
    ]
    print("SELF TEST. The replay must be able to fail, or a green replay means nothing.\n")
    bad = 0
    for name, r, want_blocking in cases:
        _, blocking = replay([(None, r)], schema, rules, "selftest", write_first=False, quiet=True)
        good = blocking == want_blocking
        bad += not good
        print(f"  [{'ok ' if good else 'BAD'}] {name:38s} blocking {blocking}, expected {want_blocking}")
    fp = fingerprint.compute()
    sensitive = fingerprint.compute({"rules/outreach.json": b"{}"}) != fp
    stable = fingerprint.compute() == fp
    for name, good in (("fingerprint moves when a rule file changes", sensitive), ("fingerprint is stable", stable)):
        bad += not good
        print(f"  [{'ok ' if good else 'BAD'}] {name}")
    print()
    if bad:
        print(f"{bad} CASE(S) WRONG. Do not trust a replay report until this is green.")
        return 1
    print(f"All {len(cases) + 2} cases correct.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Replay the outreach failure library. Exit 0 passed, 1 failed, 2 cannot run.")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--add")
    ap.add_argument("--why")
    ap.add_argument("--must-mention", action="append", default=[])
    ap.add_argument("--expect", choices=["Rejected", "Approved"], default="Rejected")
    ap.add_argument("--origin", choices=["escape", "candidate", "false_reject", "probe", "historical", "sent_as_drafted"], default="candidate")
    ap.add_argument("--severity", choices=["critical", "major", "minor"], default="major")
    a = ap.parse_args(argv)

    try:
        if a.self_test:
            return self_test()
        schema, rules = contract.load_json(contract.SCHEMA_PATH), contract.load_json(contract.RULES_PATH)
        fp = fingerprint.compute()
        if a.check:
            ok = fingerprint.passing(fp)
            print(f"fingerprint {fp}: {'passed' if ok else 'NO PASSING REPLAY. Run python3 07_OPS/harness/replay.py'}")
            return 0 if ok else 1
        if a.add:
            if not a.why:
                print("--add needs --why: the exact reason this draft should get its expected verdict.")
                return 2
            add(a.add, a.why, a.must_mention, a.expect, a.origin, a.severity, schema, rules, fp)
            return 0
        records = load_records()
        if not records:
            print("CANNOT RUN: the failure library is empty. Setup fault, not a pass.")
            return 2
        print(f"REPLAY  {len(records)} records  fingerprint {fp}\n")
        results, blocking = replay(records, schema, rules, fp)
    except (slop.CannotRun, ValueError, OSError, KeyError) as exc:
        print(f"CANNOT RUN: {exc!r}. Setup fault, not a finding.")
        return 2

    passed = blocking == 0
    os.makedirs(fingerprint.REPORTS, exist_ok=True)
    report = {"fingerprint": fp, "at": dt.datetime.now().isoformat(timespec="seconds"), "passed": passed,
              "active": sum(r["status"] == "active" for r in results), "blocking_misses": blocking,
              "known_gaps": [r["id"] for r in results if r["status"] == "pending_fix" and not r["ok"]],
              "results": results}
    with open(fingerprint.report_path(fp), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=True)
        fh.write("\n")
    print()
    if passed:
        print(f"PASSED. {report['active']} active records hold. Known gaps: {report['known_gaps'] or 'none'}.")
        print(f"gate.py will run on fingerprint {fp}.")
        return 0
    print(f"FAILED. {blocking} active record(s) missed. gate.py stays shut until the harness is fixed.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
