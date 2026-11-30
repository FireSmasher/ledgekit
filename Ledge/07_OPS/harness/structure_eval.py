#!/usr/bin/env python3
"""
STRUCTURE EVAL. Layer 1, the model half: does the message do its job?

Four yes or no questions, never a score. A judge asked for a score is generous; a judge asked one
narrow question has to commit, and has to quote the words that decided it. Three runs, majority per
question. Any question answered "no" by the majority rejects the draft.

  specific             something in it could not be sent unchanged to someone else in the same role
  one_small_ask        at most one request, answerable in a sentence
  substantive_opening  the first sentence after the greeting is not a pleasantry or throat-clearing
  ending_adds          the last sentence does something, not a restatement or a gratitude loop
                       (skipped for thank-you messages, where thanks is the job)

ARMED OR NOT
  Blocks nothing until --calibrate passes 90 per cent on both sides of calibration/structure.v1.json
  (messages that do the job, and messages that each break one question; all invented). Report:
  replay_reports/structure-<fingerprint>.json, fingerprint over this file, the calibration set and
  the backend in rules/judges.json. Add your own real cases to the set to make the bar yours; that
  changes the fingerprint, so calibrate again.

USAGE
  python3 07_OPS/harness/structure_eval.py --draft <draft.json>
  python3 07_OPS/harness/structure_eval.py --calibrate [--backend claude:sonnet]
  python3 07_OPS/harness/structure_eval.py --status
EXIT CODES  0 Approved or armed, 1 Rejected or not armed, 2 cannot run
"""
import argparse
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import judge  # noqa: E402

CAL = os.path.join(HERE, "calibration", "structure.v1.json")
REPORTS = os.path.join(HERE, "replay_reports")
JUDGES = os.path.join(HERE, "rules", "judges.json")
RUNS = 3
MIN_EACH_SIDE = 8
QUESTIONS = [
    {"id": "specific", "q": "Does the message contain at least one detail about the recipient, their work or their "
                            "company that could not be sent unchanged to someone else in the same role?"},
    {"id": "one_small_ask", "q": "Does the message contain at most one request, and could the reader answer it in a "
                                 "single sentence without doing work first? Reviewing documents, making an "
                                 "introduction or referral, or walking through a process is work, so such a request "
                                 "is not small. One question offering alternatives counts as one request. A message "
                                 "with no request at all counts as yes."},
    {"id": "substantive_opening", "q": "After any greeting, does the first sentence carry something specific: a "
                                       "fact about the reader, their work or an earlier exchange, or the point of "
                                       "the message? A thank-you for a specific act counts as specific. Answer no "
                                       "only when it is a generic pleasantry, a hope that the reader is well, or an "
                                       "announcement that the writer is writing or reaching out with nothing specific "
                                       "in it."},
    {"id": "ending_adds", "q": "Does the last sentence before any sign-off do something, such as make the request, "
                               "add a fact, close plainly, thank the reader once, or look forward to something, "
                               "rather than restate earlier points or pad the message with a repeated or drawn-out "
                               "show of interest or gratitude? A single thank-you sentence or a single look-forward "
                               "sentence always counts as doing something, even a plain one such as 'Thank you for "
                               "your time'. Answer no only when the ending restates something already said, or piles "
                               "up more than one sentence of thanks or enthusiasm.",
     "skip_purposes": ["interview_thank_you", "rejection_thank_you"]},
]
SYSTEM = ("You check whether a short outreach message does its job. Answer each yes or no question strictly about "
          "the message shown, and quote the words that decided each answer. Answer only through the schema.")


def schema():
    return {"type": "object", "additionalProperties": False, "required": [q["id"] for q in QUESTIONS],
            "properties": {q["id"]: {"type": "object", "additionalProperties": False, "required": ["answer", "quote"],
                                     "properties": {"answer": {"type": "string", "enum": ["yes", "no"]},
                                                    "quote": {"type": "string"}}} for q in QUESTIONS}}


def backend():
    with open(JUDGES, encoding="utf-8") as fh:
        return json.load(fh)["structure"]


def fingerprint(backend_name=None):
    parts = []
    for path in (os.path.abspath(__file__), CAL):
        with open(path, "rb") as fh:
            parts.append(fh.read())
    return judge.fingerprint(*parts, backend_name or backend())


def report_path(fp):
    return os.path.join(REPORTS, f"structure-{fp}.json")


def is_armed():
    try:
        with open(report_path(fingerprint()), encoding="utf-8") as fh:
            return json.load(fh).get("armed") is True
    except (OSError, ValueError, KeyError):
        return False


def judge_message(body, purpose, fact_text, runs=RUNS, backend_name=None):
    b = backend_name or backend()
    active = [q for q in QUESTIONS if purpose not in q.get("skip_purposes", [])]
    prompt = (f"Message:\n<<<\n{body}\n>>>\n\nPurpose of the message: {purpose}. The sender says the specific "
              f"detail it uses is: {fact_text or 'none stated'}.\n\nQuestions:\n"
              + "\n".join(f"{q['id']}: {q['q']}" for q in QUESTIONS))
    votes = {q["id"]: [] for q in active}
    details = []
    for k in range(runs):
        answer, meta = judge.ask(b, SYSTEM, prompt, schema())
        for q in active:
            a = answer.get(q["id"]) or {}
            votes[q["id"]].append((a.get("answer"), a.get("quote", "")))
        details.append({"run": k, "seconds": meta["seconds"], "cost_usd": meta["cost_usd"]})
    failed = []
    for qid, vs in votes.items():
        if sum(1 for ans, _ in vs if ans not in ("yes", "no")) * 2 > len(vs):
            raise judge.JudgeError(f"the judge did not answer {qid} yes or no in most runs")
        nos = [quote for ans, quote in vs if ans == "no"]
        if len(nos) * 2 > len(vs):
            failed.append((qid, nos[0][:120]))
    if failed:
        return "Rejected", "; ".join(f"{qid}: no, on {quote!r}" for qid, quote in failed), details, failed
    return "Approved", f"all {len(active)} questions answered yes by the majority", details, []


def calibrate(backend_name, runs=RUNS):
    if backend_name == "mock":
        print("CANNOT RUN: calibrating on the mock backend would arm an eval that judges nothing.")
        return 2
    with open(CAL, encoding="utf-8") as fh:
        cases = json.load(fh)["cases"]
    items = []
    for c in cases:
        try:
            got, reason, det, failed = judge_message(c["body"], c["purpose"], c.get("fact"), runs, backend_name)
            wrong_reason = c["expected"] == "Rejected" and got == "Rejected" and c.get("violates") not in [f[0] for f in failed]
        except judge.JudgeError as exc:
            got, reason, det, wrong_reason = "ERROR", str(exc), [], False
        ok = got == c["expected"] and not wrong_reason
        items.append({"id": c["id"], "expected": c["expected"], "got": got if not wrong_reason else "WRONG_REASON",
                      "violates": c.get("violates"), "reason": reason,
                      "cost_usd": round(sum(d.get("cost_usd") or 0 for d in det), 4)})
        print(f"  [{'ok ' if ok else 'BAD'}] {c['id']:6s} expected {c['expected']:8s} got {got}"
              f"{'  WRONG REASON, wanted ' + c['violates'] if wrong_reason else ''}", flush=True)
    # A rejection for the wrong reason counts as a miss on the reject side.
    summary = judge.summarise([dict(i, got=("Approved" if i["got"] == "WRONG_REASON" else i["got"])) for i in items])
    summary["wrong_reason"] = sum(i["got"] == "WRONG_REASON" for i in items)
    armed = judge.armed(summary, 0.9, MIN_EACH_SIDE)
    fp = fingerprint(backend_name)
    os.makedirs(REPORTS, exist_ok=True)
    with open(report_path(fp), "w", encoding="utf-8") as fh:
        json.dump({"eval": "structure", "fingerprint": fp, "backend": backend_name, "runs": runs,
                   "at": dt.datetime.now().isoformat(timespec="seconds"), "armed": armed, "summary": summary,
                   "cost_usd": round(sum(i["cost_usd"] for i in items), 3), "items": items}, fh, indent=2, ensure_ascii=True)
    print(f"\n{backend_name}: good messages approved {summary['approve_ok']}/{summary['approve_n']}, broken messages "
          f"rejected for the right reason {summary['reject_ok']}/{summary['reject_n']}, errors {summary['errors']}. "
          f"{'ARMED' if armed else 'NOT ARMED'} (fingerprint {fp}).")
    return 0 if armed else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft")
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--backend")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.calibrate:
            return calibrate(a.backend or backend())
        if a.status:
            print(f"structure eval, backend {backend()}, fingerprint {fingerprint()}: {'ARMED' if is_armed() else 'NOT ARMED'}")
            return 0 if is_armed() else 1
        if a.draft:
            with open(a.draft, encoding="utf-8") as fh:
                d = json.load(fh)
            verdict, reason, _, _ = judge_message(d["body"], d["purpose"], (d.get("specific_fact") or {}).get("text"),
                                                  backend_name=a.backend)
            print(f"structure {verdict}: {reason}{'' if is_armed() else '  (NOT ARMED: advisory only)'}")
            return 0 if verdict == "Approved" else 1
    except (judge.JudgeError, OSError, KeyError, ValueError) as exc:
        print(f"CANNOT RUN: {exc}. Setup fault, not a finding.")
        return 2
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
