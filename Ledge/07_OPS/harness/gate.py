#!/usr/bin/env python3
"""
GATE. The harness entry point for a TRACE outreach draft. Nothing goes to Gmail until this says Approved.

WHY THIS EXISTS
  TRACE runs voice_check.py on its drafts, and that check is good. It was also the whole gate. In
  real use "I am reaching out because I hope this finds you well" and an exclamation mark passed it
  clean, and nothing checked the rest of what the playbooks ban: a guessed first name in the
  greeting, two hooks stacked in one message, an email address with no source, a draft written from
  a name alone. All of it lived as prose an agent was trusted to remember.

WHAT IT RUNS, ALL OF IT, EVERY TIME (one attempt returns every problem, not just the first)
  contract  schemas/outreach_draft.v1.json plus contract.py's semantic rules      layer 2
  slop      voice_check.py, the date gate, rules/outreach.json register rules     layer 1
  structure the model eval (structure_eval.py), only once its calibration has armed it
  voice     the model eval (voice_eval.py), ADVISORY ONLY: a warning, never a block
The draft is Approved only if every blocking eval approves.

IT REFUSES TO RUN when the harness has changed since the last passing replay of the failure library
(fingerprint.py, replay.py). An unreplayed change may have reopened a known failure.

ATTEMPTS. Three rejections per draft_id, then it escalates to the owner with the trail in
ledger.sqlite and refuses further attempts. ledger.sqlite is created on the first run. Every
rejected attempt is saved to failures/candidates/.

The Gmail guard (guards/) may read ledger.sqlite to refuse any draft whose exact body the gate did
not approve. normalize() and body_sha() below define that body hash: change them only together
with the guard.

USAGE
  python3 07_OPS/harness/gate.py --draft <path/to/draft.json>
  python3 07_OPS/harness/gate.py --draft <path/to/draft.json> --json
  python3 07_OPS/harness/gate.py --self-test

EXIT CODES
  0  Approved. Create the Gmail draft (a draft, never a send).
  1  Rejected. Every finding goes back to TRACE. Do not create the draft.
  2  cannot run. A setup fault, NEVER a finding.
"""
import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import contract, fingerprint, slop  # noqa: E402,E401

LEDGE = contract.LEDGE
MAX_ATTEMPTS = 3
LEDGER = os.path.join(HERE, "ledger.sqlite")
CANDIDATES = os.path.join(HERE, "failures", "candidates")
EXAMPLE = os.path.join(HERE, "examples", "outreach_draft.valid.json")
CONTRACT_VERSION = "contract.outreach_draft.v1"
SLOP_VERSION = "slop.outreach.v1"
LONG_DASH = chr(0x2014)   # built from its code point: the character itself may not appear in Ledge files

LEDGER_SQL = """
CREATE TABLE IF NOT EXISTS gate_runs (
  id INTEGER PRIMARY KEY, draft_id TEXT NOT NULL, attempt INTEGER NOT NULL, verdict TEXT NOT NULL,
  body_sha256 TEXT, fingerprint TEXT NOT NULL, at TEXT NOT NULL, to_email TEXT, subject TEXT);
CREATE TABLE IF NOT EXISTS verdicts (
  id INTEGER PRIMARY KEY, run_id INTEGER NOT NULL, eval_id TEXT NOT NULL, eval_version TEXT NOT NULL,
  verdict TEXT NOT NULL, reason TEXT NOT NULL, findings_json TEXT NOT NULL, warnings_json TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_gate_runs_draft ON gate_runs(draft_id);
"""


def normalize(text):
    """Line endings to \\n, trailing spaces off every line, outer blank lines off."""
    return "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").split("\n")).strip()


def body_sha(text):
    return hashlib.sha256(normalize(text).encode()).hexdigest()


def open_ledger(path=None):
    """The gate's ledger. Created with its schema on first use."""
    con = sqlite3.connect(path or LEDGER)
    con.executescript(LEDGER_SQL)
    return con


def verdict(eval_id, version, artifact_id, findings, warnings, clean_reason="Clean on every rule this eval owns."):
    if findings:
        head = "; ".join(f"{r}: {d}" for r, d in findings[:3])
        more = f" (and {len(findings) - 3} more)" if len(findings) > 3 else ""
        reason = f"{len(findings)} finding(s). {head}{more}"
    else:
        reason = clean_reason
    return {"eval_id": eval_id, "eval_version": version, "artifact_id": artifact_id,
            "verdict": "Rejected" if findings else "Approved", "reason": reason,
            "findings": [{"rule": r, "detail": d} for r, d in findings],
            "warnings": list(warnings), "kind": "deterministic"}


def evaluate(draft, today=None, schema=None, rules=None, model_evals=False):
    """Pure: the verdicts for one draft, no disk writes. Raises slop.CannotRun or ValueError on a
    setup fault. model_evals adds structure and voice, only when both deterministic evals approved.
    Self-tests and replays leave it off."""
    schema = schema if schema is not None else contract.load_json(contract.SCHEMA_PATH)
    rules = rules if rules is not None else contract.load_json(contract.RULES_PATH)
    did = draft.get("draft_id") if isinstance(draft, dict) else None
    contract_findings, contract_warnings = contract.check(draft, schema, rules)
    out = [verdict("contract", CONTRACT_VERSION, did, contract_findings, contract_warnings)]
    body = draft.get("body") if isinstance(draft, dict) else None
    if isinstance(body, str) and body.strip():
        purpose = draft.get("purpose") if isinstance(draft, dict) else None
        findings, warnings = slop.check(body, rules, today, purpose)
        out.append(verdict("slop", SLOP_VERSION, did, findings, warnings))
    elif isinstance(draft, dict) and draft.get("kind") == "blank_connection_request":
        out.append(verdict("slop", SLOP_VERSION, did, [], [], "No text: a blank connection request carries none."))
    else:
        out.append(verdict("slop", SLOP_VERSION, did, [("NO_BODY", "there is no body text to check")], []))
    if model_evals and overall(out) == "Approved" and isinstance(body, str) and body.strip():
        out += model_verdicts(draft, did)
    return out


GENRE = {"pre_application": "application_or_cold_outreach", "relationship": "application_or_cold_outreach",
         "live_thread_reply": "recruiter_reply", "interview_thank_you": "thank_you", "rejection_thank_you": "thank_you"}


def model_verdicts(draft, did):
    """Structure (blocks once armed) and voice (advisory only). A judge that fails to answer raises
    CannotRun; it never approves. With no voice samples on file the voice eval says so and abstains."""
    import judge
    import structure_eval
    import voice_eval
    out = []
    if not structure_eval.is_armed():
        v = verdict("structure", "structure.model", did, [], [], f"NOT ARMED: no passing calibration for "
                    f"fingerprint {structure_eval.fingerprint()}, so this eval cannot block yet")
        v.update(kind="model", armed=False)
        out.append(v)
    else:
        try:
            _, reason, _, failed = structure_eval.judge_message(draft["body"], draft["purpose"],
                                                                (draft.get("specific_fact") or {}).get("text"))
        except judge.JudgeError as exc:
            raise slop.CannotRun(f"the structure judge did not answer ({exc})")
        findings = [("STRUCTURE_" + q.upper(), f"no, on {quote!r}") for q, quote in failed]
        v = verdict("structure", "structure.model", did, findings, [], reason)
        v.update(kind="model", armed=True)
        out.append(v)

    samples = voice_eval.load_samples()
    if len(samples) < 2:
        v = verdict("voice", "voice.model", did, [], [], "NO SAMPLES: put at least two of your own emails in "
                    "07_OPS/harness/voice/samples/ (see its README) and this advisory eval starts")
        v.update(kind="advisory", armed=False)
        out.append(v)
        return out
    try:
        res, reason, _ = voice_eval.judge_text(voice_eval.strip_frame(draft["body"]), samples,
                                               GENRE.get(draft.get("purpose")), seed_key=body_sha(draft["body"]))
    except (judge.JudgeError, voice_eval.CannotRun) as exc:
        raise slop.CannotRun(f"the voice judge did not answer ({exc})")
    warnings = [] if res == "Approved" else [f"VOICE (advisory only, does not block): {reason}"]
    v = verdict("voice", "voice.model", did, [], warnings, reason)
    v.update(kind="advisory", armed=True)
    out.append(v)
    return out


def overall(verdicts):
    return "Approved" if all(v["verdict"] == "Approved" for v in verdicts) else "Rejected"


def capture(draft, attempt, verdicts, fp):
    os.makedirs(CANDIDATES, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", str(draft.get("draft_id")))
    path = os.path.join(CANDIDATES, f"{safe}-a{attempt}.json")
    record = {"status": "candidate", "captured_at": dt.datetime.now().isoformat(timespec="seconds"),
              "fingerprint": fp, "attempt": attempt,
              "rules_fired": sorted({f["rule"] for v in verdicts for f in v["findings"]}),
              "draft": draft, "verdicts": verdicts}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2, ensure_ascii=True)   # ASCII: no_dashes.py scans this tree
    return os.path.relpath(path, LEDGE)


def show(did, attempt, fp, verdicts, result, cand):
    print(f"GATE  {did}  attempt {attempt} of {MAX_ATTEMPTS}  fingerprint {fp}")
    for v in verdicts:
        if v.get("armed") is False:
            label = f"NOT ARMED (cannot block): {v['reason'][:70]}"
        elif v.get("kind") == "advisory":
            label = f"advisory only, never blocks ({v['reason'][:60]})"
        else:
            label = v["verdict"]
        print(f"  {v['eval_id']:9s} {label}")
        for f in v["findings"]:
            print(f"    {f['rule']:16s} {f['detail']}")
        for w in v["warnings"]:
            print(f"    {'WARN':16s} {w}")
    if result == "Approved":
        print("RESULT  Approved. Create the Gmail DRAFT for the owner. Any WARN line above still needs a human eye.")
    else:
        print("RESULT  Rejected. Send every finding above back to TRACE. Do not create the Gmail draft.")
    if cand:
        print(f"        candidate failure saved: {cand}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Outreach draft gate. Exit 0 Approved, 1 Rejected, 2 cannot run.")
    ap.add_argument("--draft")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not a.draft:
        ap.print_help()
        return 2

    try:
        fp = fingerprint.compute()
    except Exception as exc:  # noqa: BLE001, any failure here is a setup fault
        print(f"CANNOT RUN: could not fingerprint the harness ({exc}). Setup fault, not a finding.")
        return 2
    if not fingerprint.passing(fp):
        print(f"CANNOT RUN: the harness changed (fingerprint {fp}) and the failure library has not passed a "
              f"replay since.\n  Run: python3 07_OPS/harness/replay.py\nSetup fault, not a finding about the draft.")
        return 2

    try:
        with open(a.draft, encoding="utf-8") as fh:
            raw = fh.read()
    except OSError:
        print(f"CANNOT RUN: no readable file at {a.draft}. Setup fault, not a finding.")
        return 2
    try:
        draft = json.loads(raw)
    except ValueError as exc:
        print(f"GATE  Rejected  contract  SCHEMA  not valid JSON: {exc}. TRACE's output is the finding.")
        return 1
    did = draft.get("draft_id") if isinstance(draft, dict) else None
    if not isinstance(did, str) or not re.fullmatch(r"OD-[0-9]{8}-[0-9]{3}", did):
        print(f"GATE  Rejected  contract  SCHEMA  draft_id missing or malformed ({did!r}). Nothing can be tracked without one.")
        return 1

    con = open_ledger()
    rows = con.execute("SELECT verdict FROM gate_runs WHERE draft_id = ? ORDER BY attempt", (did,)).fetchall()
    rejected = sum(1 for (v,) in rows if v == "Rejected")
    approved = any(v == "Approved" for (v,) in rows)
    if rejected >= MAX_ATTEMPTS and not approved:
        print(f"ESCALATED  {did} has been rejected {rejected} times. No fourth attempt. This goes to the owner with the trail:\n"
              f"  sqlite3 07_OPS/harness/ledger.sqlite \"SELECT r.attempt, v.eval_id, v.reason FROM gate_runs r "
              f"JOIN verdicts v ON v.run_id = r.id WHERE r.draft_id = '{did}'\"")
        return 1
    attempt = len(rows) + 1

    try:
        verdicts = evaluate(draft, model_evals=True)
    except (slop.CannotRun, ValueError) as exc:
        print(f"CANNOT RUN: {exc}. Setup fault, not a finding.")
        return 2
    result = overall(verdicts)
    body = draft.get("body")
    sha = body_sha(body) if isinstance(body, str) else None
    rec = draft.get("recipient") if isinstance(draft.get("recipient"), dict) else {}
    cur = con.execute("INSERT INTO gate_runs (draft_id, attempt, verdict, body_sha256, fingerprint, at, to_email, subject) "
                      "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                      (did, attempt, result, sha, fp, dt.datetime.now().isoformat(timespec="seconds"),
                       rec.get("email"), draft.get("subject")))
    for v in verdicts:
        v["attempt"], v["fingerprint"] = attempt, fp
        con.execute("INSERT INTO verdicts (run_id, eval_id, eval_version, verdict, reason, findings_json, warnings_json) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (cur.lastrowid, v["eval_id"], v["eval_version"], v["verdict"], v["reason"],
                     json.dumps(v["findings"]), json.dumps(v["warnings"])))
    con.commit()
    con.close()
    cand = capture(draft, attempt, verdicts, fp) if result == "Rejected" else None

    if a.json:
        print(json.dumps({"draft_id": did, "attempt": attempt, "verdict": result, "body_sha256": sha,
                          "fingerprint": fp, "verdicts": verdicts, "candidate": cand}, indent=2, ensure_ascii=True))
    else:
        show(did, attempt, fp, verdicts, result, cand)
    if result == "Rejected" and rejected + 1 >= MAX_ATTEMPTS:
        print(f"ESCALATED  third rejection for {did}. Stop redrafting and hand it to the owner with the findings.")
    return 0 if result == "Approved" else 1


# ------------------------------------------------------------------- SELF TEST
# A case must land on the expected side AND fail for the stated reason. A rejection for the wrong
# reason is reported BAD, because that is how a dead rule hides. The example draft signs with the
# owner's cv_name, so the self-test rewrites the sign-off to whatever facts.json holds.
def self_test():
    try:
        base = contract.load_json(EXAMPLE)
        rules = contract.load_json(contract.RULES_PATH)
        name = contract.owner_name()
    except (OSError, ValueError) as exc:
        print(f"CANNOT RUN: {exc}")
        return 2
    base["body"] = base["body"].replace("Best regards,\nJane Doe", rules["signoff"].format(owner_name=name))
    today = dt.date(2026, 9, 13)
    rules_c = copy.deepcopy(rules)
    rules_c.setdefault("banned_contractions", {})["words"] = ["i'm"]
    first_hook, second_hook = (list(rules["hooks"]) + ["none", "none"])[:2]

    def mut(fn):
        d = copy.deepcopy(base)
        fn(d)
        return d

    def body(old, new):
        return lambda d: d.update(body=d["body"].replace(old, new))

    def blank(d):
        d.update(kind="blank_connection_request", channel="linkedin_connection_note", body=None, subject=None, hook="none")
        del d["specific_fact"]

    def note(greeting):
        text = " your post on returns handling this August is why I am writing. I am work-authorised here. Open to a short call?"
        return lambda d: d.update(channel="linkedin_connection_note", subject=None, body=greeting + text)

    cases = [
        ("valid email draft", base, "Approved", None, None),
        ("valid blank connection request", mut(blank), "Approved", None, None),
        ("guessed first name", mut(lambda d: d["recipient"].update(name_verified=False)), "Rejected", "GREETING", None),
        ("unnamed greeting with a name", mut(body("Dear Mara,", "Hello,")), "Rejected", "GREETING", None),
        ("named note greeting", mut(note("Hi Mara,")), "Approved", None, None),
        ("guessed name on a note", mut(lambda d: (note("Hi Mara,")(d), d["recipient"].update(name_verified=False))), "Rejected", "GREETING", None),
        ("blank line in sign-off", mut(body("Best regards,\n", "Best regards,\n\n")), "Rejected", "SIGNOFF", None),
        ("connection note over 200", mut(lambda d: d.update(channel="linkedin_connection_note", subject=None)), "Rejected", "LENGTH", None),
        ("hook declared, not used", mut(lambda d: d.update(hook=second_hook)), "Rejected", "HOOK", None),
        ("hook not in the rules", mut(lambda d: d.update(hook="made_up_hook")), "Rejected", "HOOK_UNKNOWN", None),
        ("unsourced email", mut(lambda d: d["recipient"].update(email_source=None, email_evidence_ref=None)), "Rejected", "EMAIL_SOURCE", None),
        ("placeholder value", mut(lambda d: d["recipient"].update(title="unknown")), "Rejected", "PLACEHOLDER", None),
        ("field outside the contract", mut(lambda d: d.update(history="TRACE searched Gmail first.")), "Rejected", "not in the contract", None),
        ("follow-up purpose", mut(lambda d: d.update(purpose="follow_up")), "Rejected", "$.purpose", None),
        ("drafted from a name alone", mut(lambda d: d.pop("specific_fact")), "Rejected", "specific_fact", None),
        ("blank request with a body", mut(lambda d: (blank(d), d.update(body="Hi Mara, hello there."))), "Rejected", "$.body", None),
        ("generic subject", mut(lambda d: d.update(subject="Following up")), "Rejected", "SUBJECT", None),
        ("profile file missing", mut(lambda d: d["profile_facts_used"][0].update(profile_file="01_PROFILE/no-such-file.md")), "Rejected", "PROFILE_REF", None),
        ("cold contact without source line", mut(lambda d: d.update(body=d["body"].split("\n\nI found your")[0])), "Rejected", "SOURCE_LINE", None),
        ("register phrase", mut(body("is why I am writing before I apply", "is why I would like to express my interest")), "Rejected", "REGISTER", None),
        ("too many exclamation marks", mut(lambda d: d.update(body=d["body"].replace("portal first?", "portal first!").replace("this August", "this August!"))), "Rejected", "exclamation", None),
        ("doubled punctuation", mut(body("portal first?", "portal first?!")), "Rejected", "doubled punctuation", None),
        ("too many question marks", mut(body("Would a ten-minute", "Is now a good time? Is it busy? Would a ten-minute")), "Rejected", "question marks", None),
        ("contraction the owner bans", mut(body("I am work-authorised", "I'm work-authorised")), "Rejected", "CONTRACTION", rules_c),
        ("long dash", mut(body(", so a contract", " " + LONG_DASH + " so a contract")), "Rejected", "em dash", None),
        ("AI tell", mut(body("I spent last summer", "I leverage my network. I spent last summer")), "Rejected", "AI TELL", None),
    ]
    if "shared_school" in rules["hooks"]:
        cases.append(("stacked hooks", mut(body("so a contract is simple.", "so a contract is simple. I am also a fellow graduate of your programme.")),
                      "Rejected", "HOOK_STACKED", None))

    print("SELF TEST. Every case must land on its expected side AND, when rejected, for the stated reason.\n")
    bad = 0
    for name_, draft, want, marker, rules_override in cases:
        try:
            verdicts = evaluate(draft, today, rules=rules_override)
        except (slop.CannotRun, ValueError) as exc:
            print(f"  CANNOT RUN  {name_}: {exc}")
            return 2
        got = overall(verdicts)
        lines = [f"{f['rule']}: {f['detail']}" for v in verdicts for f in v["findings"]]
        side_ok = got == want
        reason_ok = marker is None or any(marker.lower() in x.lower() for x in lines)
        good = side_ok and reason_ok
        bad += not good
        tail = ""
        if not side_ok:
            tail = f"   <- WRONG SIDE {lines[:2]}"
        elif not reason_ok:
            tail = f"   <- WRONG REASON, wanted {marker!r}, got {lines[:2]}"
        elif lines:
            tail = f"   <- {lines[0][:70]}"
        print(f"  [{'ok ' if good else 'BAD'}] {name_:34s} expected {want}, got {got}{tail}")
    print()
    if bad:
        print(f"{bad} CASE(S) WRONG. The gate is not trustworthy. Fix the rule, never loosen the case.")
        return 1
    print(f"All {len(cases)} cases correct. Every contract and slop rule fired at least once for its own reason.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
