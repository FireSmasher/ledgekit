#!/usr/bin/env python3
"""
close_loop.py, one entry point that closes the loop at the end of every run.

WHY THIS EXISTS
  Closing a run by hand is six small steps, and small manual steps get skipped. A run that ends
  without touching claims.jsonl lets the nightly check report a clean day on which documents were
  built and applications went out. This script does every step, in order, and says which failed.

  It composes the other scripts and does NOT reimplement them:
    tracker.py   writes LEDGER.tsv rows, with every gate
    funnel.py    THE authority on every count and rate
    verify.py    proves the claims against the actual files
  **It never computes a headline number.** If this script and the funnel could disagree, the
  design would be wrong.

THE GATES IT RUNS FIRST (a failed gate writes nothing)
  dash gate     no em dash or en dash in anything the run is about to write. A rule enforced on
                the CV and trusted on the log is not enforced: the hand-written text is where the
                dashes always turned up.
  profile gate  a run that declares cv_built, letter_built, applied or staged must also declare
                which profile files it read: {"type": "profile_read", "company": "01_PROFILE",
                "path": "01-identity.md, 05-experience.md"}. A run once described a company's
                business wrongly in a research brief because the profile was never opened. A
                reminder in a prompt drifts; this is a gate.

USAGE
  python3 07_OPS/close_loop.py --manifest run.json            # the whole loop
  python3 07_OPS/close_loop.py --manifest run.json --dry-run  # show, change nothing
  python3 07_OPS/close_loop.py --self-test                    # prove the gates fail on bad input

MANIFEST SHAPE (every key except "run" is optional)
  {
    "run": "forge",
    "claims": [{"type": "cv_built", "company": "Example GmbH", "path": "05_OUTPUT/..."}],
    "ledger": [{"company": "Example GmbH", "role": "Junior Analyst", "applied": "2027-01-15",
                "board": "Indeed", "track": "A", "letter": "tailored", "contact": "NO"}],
    "ledger_updates": [{"company": "...", "role": "...", "outcome": "REJECTED", "last_event": "2027-02-01"}],
    "log": "### 2027-01-15 09:10  Example GmbH, Junior Analyst  SUBMITTED\\n- ...",
    "handoff_state": "markdown that REPLACES everything under the '# STATE' heading of 00_ME/HANDOFF.md"
  }
  `ts` and `run` are added to each claim automatically.

EXIT CODES
  0  loop closed   1  a step failed (it says which)   2  cannot run, a setup fault
"""
import argparse
import contextlib
import datetime
import io
import json
import os
import subprocess
import sys
import tempfile

OPS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OPS)
import ledgecfg  # noqa: E402
import tracker  # noqa: E402

STATE_MARKER = "\n# STATE\n"
CONTENT_TYPES = {"cv_built", "letter_built", "applied", "staged"}
DASHES = {chr(0x2014): "em dash", chr(0x2013): "en dash", chr(0x2012): "figure dash", chr(0x2015): "horizontal bar"}


class Step:
    def __init__(s, name):
        s.name, s.ok, s.detail = name, None, ""

    def done(s, ok, detail=""):
        s.ok, s.detail = ok, detail
        return s


def paths():
    return {"claims": str(ledgecfg.path("07_OPS", "claims.jsonl")),
            "log": str(ledgecfg.path("04_RECORD", "Application Log.md")),
            "handoff": str(ledgecfg.path("00_ME", "HANDOFF.md")),
            "ledger": str(ledgecfg.path("04_RECORD", "LEDGER.tsv"))}


def preconditions(P):
    return [k for k in ("log", "handoff", "ledger") if not os.path.isfile(P[k])]


def profile_gate(m):
    st = Step("profile read declared")
    claims = m.get("claims") or []
    if not any(c.get("type") in CONTENT_TYPES for c in claims):
        return st.done(True, "run declares no content, gate not needed")
    declared = [c for c in claims if c.get("type") == "profile_read"]
    if not declared:
        return st.done(False, "run declares cv_built/letter_built/applied/staged but no profile_read claim. "
                              "Add {\"type\":\"profile_read\",\"company\":\"01_PROFILE\",\"path\":\"the files you read\"}.")
    if any(not (c.get("path") or "").strip() for c in declared):
        return st.done(False, "profile_read names no files. Name the profile files actually read.")
    return st.done(True, "; ".join((c.get("path") or "")[:70] for c in declared))


def dash_gate(m):
    st = Step("no em or en dashes")
    found = []

    def scan(label, v):
        if isinstance(v, dict):
            for k, x in v.items():
                scan(f"{label}.{k}", x)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                scan(f"{label}[{i}]", x)
        elif isinstance(v, str):
            for ch, name in DASHES.items():
                if ch in v:
                    i = v.index(ch)
                    found.append(f"{label}: {name} near ...{v[max(0, i - 30):i + 30]}...")
    for key in ("log", "handoff_state", "claims", "ledger", "ledger_updates"):
        scan(key, m.get(key))
    if found:
        return st.done(False, "REFUSED. " + " | ".join(found[:3])
                       + (f" (+{len(found) - 3} more)" if len(found) > 3 else "") + " Use a comma, a colon or a full stop.")
    return st.done(True, "none in log, state, claims or ledger rows")


def append_claims(m, P, dry):
    st = Step("claims.jsonl")
    claims = m.get("claims") or []
    if not claims:
        return st.done(True, "none declared")
    now = m.get("ts") or datetime.datetime.now().replace(microsecond=0).isoformat()
    lines = []
    for c in claims:
        c = dict(c)
        c.setdefault("ts", now)
        c.setdefault("run", m.get("run", "unnamed-run"))
        if "type" not in c or "company" not in c:
            return st.done(False, f"malformed claim, needs type and company: {json.dumps(c)[:90]}")
        lines.append(json.dumps(c, ensure_ascii=False))
    if dry:
        return st.done(True, f"would append {len(lines)}")
    before = sum(1 for _ in open(P["claims"], encoding="utf-8")) if os.path.exists(P["claims"]) else 0
    with open(P["claims"], "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    after = sum(1 for _ in open(P["claims"], encoding="utf-8"))
    if after - before != len(lines):
        return st.done(False, f"expected +{len(lines)} lines, the file moved {after - before}")
    return st.done(True, f"appended {len(lines)}, file now {after} lines")


def write_ledger(m, dry):
    st = Step("LEDGER.tsv (tracker.py)")
    add, upd = m.get("ledger") or [], m.get("ledger_updates") or []
    if not add and not upd:
        return st.done(True, "none declared")
    try:
        ctx = tracker.context()
    except (OSError, ValueError) as exc:
        return st.done(False, f"tracker.py cannot run: {exc}")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = tracker.add(add, ctx, dry) if add else 0
        if rc == 0 and upd:
            rc = tracker.update(upd, ctx, dry)
    tail = [x.strip() for x in out.getvalue().splitlines() if x.strip()]
    return st.done(rc == 0, f"tracker.py exit {rc}" + (f" | {' | '.join(tail[-3:])[:200]}" if tail else ""))


def append_log(m, P, dry):
    st = Step("Application Log")
    text = m.get("log")
    if not text:
        return st.done(True, "none declared")
    if dry:
        return st.done(True, f"would append {len(text)} characters")
    before = os.path.getsize(P["log"])
    with open(P["log"], "a", encoding="utf-8") as f:
        f.write("\n" + text.rstrip() + "\n")
    grew = os.path.getsize(P["log"]) - before
    return st.done(grew > 0, f"appended {grew} bytes")


def overwrite_state(m, P, dry):
    """Replace the STATE section IN PLACE. Never append, never create a sibling file."""
    st = Step("HANDOFF STATE")
    state = m.get("handoff_state")
    if not state:
        return st.done(True, "not declared")
    old = open(P["handoff"], encoding="utf-8").read()
    if old.count(STATE_MARKER) != 1:
        return st.done(False, f"expected exactly one '# STATE' heading, found {old.count(STATE_MARKER)}")
    new = old[:old.index(STATE_MARKER)] + STATE_MARKER + "\n" + state.strip() + "\n"
    if new.count(STATE_MARKER) != 1:
        return st.done(False, "the new STATE text holds its own '# STATE' heading; refused")
    if dry:
        return st.done(True, f"would rewrite STATE ({len(state)} characters)")
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(P["handoff"]), prefix=".handoff-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(new)
    os.replace(tmp, P["handoff"])
    if open(P["handoff"], encoding="utf-8").read() != new:
        with open(P["handoff"], "w", encoding="utf-8") as f:
            f.write(old)
        return st.done(False, "the rewrite did not read back as written; the old HANDOFF was written back")
    return st.done(True, "STATE replaced in place, still exactly one")


def run_script(name, args, label, ok_codes):
    st = Step(label)
    try:
        p = subprocess.run([sys.executable, "-B", os.path.join(OPS, name)] + args,
                           capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return st.done(False, "timed out")
    tail = (p.stdout or p.stderr or "").strip().splitlines()
    return st.done(p.returncode in ok_codes, f"exit {p.returncode}" + (f" | {tail[-1][:90]}" if tail else ""))


def close(m, dry):
    P = paths()
    steps = [dash_gate(m), profile_gate(m)]
    if all(s.ok for s in steps):
        steps += [append_claims(m, P, dry), write_ledger(m, dry), append_log(m, P, dry), overwrite_state(m, P, dry)]
        if not dry:
            # funnel exit 1 means "computed, something needs attention": the loop still closed.
            steps.append(run_script("funnel.py", ["--quiet"], "funnel.py (the authority on counts)", (0, 1)))
            steps.append(run_script("verify.py", ["--quiet", "--since", "1"], "verify.py (claims came true)", (0,)))
    return steps


def self_test():
    print("SELF TEST: feeding bad input to each gate, then one good run end to end in a temp folder.\n")
    fails = []

    def expect(name, step, want_ok):
        good = bool(step.ok) == want_ok
        print(f"  [{'ok ' if good else 'BAD'}] {name:52s} {step.detail[:70]}")
        if not good:
            fails.append(name)

    old_home = os.environ.get("LEDGE_HOME")
    with tempfile.TemporaryDirectory() as h:
        os.environ["LEDGE_HOME"] = h
        try:
            for d in ("00_ME", "01_PROFILE", "04_RECORD", "05_OUTPUT", "07_OPS"):
                os.makedirs(os.path.join(h, d))
            files = {"00_ME/HANDOFF.md": "# HANDOFF\n\nboot\n\n# STATE\n\nold state\n",
                     "01_PROFILE/PROFILE.md": "# profile\n",
                     "04_RECORD/LEDGER.tsv": "# company\trole\n",
                     "04_RECORD/Application Log.md": "# Application Log\n",
                     "05_OUTPUT/cv.pdf": "x" * 9000,
                     "00_ME/ledge.config.json": json.dumps({"owner": {"own_email": "jane.doe@example.com"},
                                                            "submit_mode": "park", "tracks": [{"id": "A"}]})}
            for rel, text in files.items():
                io.open(os.path.join(h, rel), "w", encoding="utf-8").write(text)
            P = paths()
            expect("malformed claim refused", append_claims({"claims": [{"company": "NoType"}]}, P, True), False)
            expect("content run without profile_read refused",
                   profile_gate({"claims": [{"type": "cv_built", "company": "X", "path": "y.pdf"}]}), False)
            expect("content run with profile_read allowed",
                   profile_gate({"claims": [{"type": "cv_built", "company": "X", "path": "y.pdf"},
                                            {"type": "profile_read", "company": "01_PROFILE", "path": "05-experience.md"}]}), True)
            expect("em dash in the log refused", dash_gate({"log": "a line " + chr(0x2014) + " with a dash"}), False)
            expect("en dash in a ledger row refused", dash_gate({"ledger": [{"role": "a " + chr(0x2013) + " b"}]}), False)
            expect("clean text allowed", dash_gate({"log": "clean text, no dashes."}), True)
            io.open(os.path.join(h, "x.md"), "w", encoding="utf-8").write("a" + STATE_MARKER + "b" + STATE_MARKER)
            expect("two STATE headings refused",
                   overwrite_state({"handoff_state": "x"}, dict(P, handoff=os.path.join(h, "x.md")), True), False)
            miss = preconditions(dict(P, ledger=os.path.join(h, "none.tsv")))
            ok = miss == ["ledger"]
            print(f"  [{'ok ' if ok else 'BAD'}] {'a missing ledger is reported':52s} {miss}")
            if not ok:
                fails.append("missing ledger")
            today = datetime.date.today().isoformat()
            manifest = {"run": "selftest",
                        "claims": [{"type": "cv_built", "company": "Example GmbH", "path": "05_OUTPUT/cv.pdf"},
                                   {"type": "profile_read", "company": "01_PROFILE", "path": "05-experience.md"},
                                   {"type": "applied", "company": "Example GmbH", "role": "Junior Analyst"},
                                   {"type": "logged", "company": "Example GmbH"}],
                        "ledger": [{"company": "Example GmbH", "role": "Junior Analyst", "applied": today,
                                    "board": "Indeed", "track": "A", "letter": "tailored", "contact": "NO"}],
                        "log": f"### {today} 09:10  Example GmbH, Junior Analyst  SUBMITTED\n- what happened: test.",
                        "handoff_state": "new state"}
            with contextlib.redirect_stderr(io.StringIO()):
                steps = close(manifest, False)
            for s in steps:
                expect("end to end: " + s.name, s, True)
            handoff = io.open(P["handoff"], encoding="utf-8").read()
            ok = handoff.count(STATE_MARKER) == 1 and "new state" in handoff and "old state" not in handoff
            print(f"  [{'ok ' if ok else 'BAD'}] {'STATE replaced in place':52s}")
            if not ok:
                fails.append("STATE replace")
        finally:
            if old_home is None:
                os.environ.pop("LEDGE_HOME", None)
            else:
                os.environ["LEDGE_HOME"] = old_home
    print()
    if fails:
        print("SELF TEST FAILED. DO NOT TRUST THIS SCRIPT:")
        for f in fails:
            print("   -", f)
        return 1
    print("SELF TEST PASSED. Every gate failed on the input built to break it, and a good run closed.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    try:
        miss = preconditions(paths())
    except (OSError, ValueError) as exc:
        miss = [str(exc)]
    if miss:
        print("CANNOT RUN:", ", ".join(miss), "not found. A fault in the setup, NOT a finding about any run.")
        return 2
    if not a.manifest:
        print("Nothing to do: pass --manifest or --self-test.")
        return 0
    try:
        m = json.load(io.open(a.manifest, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"CANNOT RUN: the manifest cannot be read: {exc}")
        return 2
    if ledgecfg.stopped():
        print("NOTE: the STOP file is present. Recording still closes; nothing is submitted or scheduled.")
    print(f"# CLOSE LOOP, run '{m.get('run', 'unnamed')}'{'  (DRY RUN)' if a.dry_run else ''}\n")
    steps = close(m, a.dry_run)
    for s in steps:
        print(f"  {'OK  ' if s.ok else 'FAIL'}  {s.name:38s} {s.detail}")
    bad = [s.name for s in steps if not s.ok]
    print()
    if bad:
        print("LOOP NOT CLOSED. Fix the artefact, never the claim. Outstanding:", ", ".join(bad))
        return 1
    print("Loop closed." + (" (dry run, nothing written)" if a.dry_run else
                            " Every declared claim is backed by a file, a ledger row or a log entry."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
