#!/usr/bin/env python3
"""
FINGERPRINT. One hash over everything that decides an outreach verdict.

gate.py refuses to run unless replay_reports/<fingerprint>.json exists and passed. So any change to
a rule, the schema, the gate code, voice_check.py, source_check.py or the owner's factual ban list
forces a replay of the failure library before the next draft is judged. Nobody has to remember.

facts.json is NOT hashed whole. It carries CV content that changes weekly, and forcing a replay
for a reworded bullet would train everyone to ignore the refusal. Only its "banned" block and the
sign-off name are hashed, because those are the parts the gate reads.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import ledgecfg  # noqa: E402

LEDGE = str(ledgecfg.home())
ENGINE = os.path.join(LEDGE, "02_ENGINE")
REPORTS = os.path.join(HERE, "replay_reports")
OWN = ["fingerprint.py", "contract.py", "slop.py", "gate.py", "replay.py",
       "schemas/outreach_draft.v1.json", "rules/outreach.json", "outreach_checks.py"]
ENGINE_FILES = ["voice_check.py", "source_check.py"]


def parts():
    """(name, bytes) for every input that can change a verdict. A missing engine file hashes as
    absent, so adding it later also forces a replay."""
    out = []
    for rel in OWN:
        with open(os.path.join(HERE, rel), "rb") as fh:
            out.append((rel, fh.read()))
    for rel in ENGINE_FILES:
        p = os.path.join(ENGINE, rel)
        data = b"ABSENT"
        if os.path.isfile(p):
            with open(p, "rb") as fh:
                data = fh.read()
        out.append(("02_ENGINE/" + rel, data))
    facts = ledgecfg.facts()
    out.append(("facts.banned", json.dumps(facts.get("banned") or {}, sort_keys=True).encode()))
    ident = facts.get("identity") or {}
    out.append(("facts.signoff_name", str(ident.get("cv_name") or ident.get("full_legal_name") or "").encode()))
    return out


def compute(overrides=None):
    overrides = overrides or {}
    h = hashlib.sha256()
    for name, data in parts():
        h.update(name.encode() + b"\0" + hashlib.sha256(overrides.get(name, data)).digest())
    return h.hexdigest()[:16]


def report_path(fp):
    return os.path.join(REPORTS, f"{fp}.json")


def passing(fp):
    try:
        with open(report_path(fp), encoding="utf-8") as fh:
            return json.load(fh).get("passed") is True
    except (OSError, ValueError):
        return False


if __name__ == "__main__":
    fp = compute()
    print(fp, "passed" if passing(fp) else "NO PASSING REPLAY")
