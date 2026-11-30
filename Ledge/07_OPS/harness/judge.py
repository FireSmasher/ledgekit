#!/usr/bin/env python3
"""
JUDGE. The one door every model eval in the harness goes through. Stdlib only.

ask(backend, system, prompt, schema) returns (answer dict, meta). meta has seconds and cost_usd.
A judge that does not answer, or answers outside the schema, raises JudgeError. It never approves.

BACKENDS (named in rules/judges.json)
  claude:<model>   headless `claude -p --model <model>` on the owner's own Claude plan
  ollama:<model>   a local Ollama at 127.0.0.1:11434 (no cost, slower, needs calibrating separately)
  mock             tests only: answers the first allowed value of every field. Never calibrate on it.
"""
import hashlib
import json
import re
import subprocess
import time
import urllib.error
import urllib.request

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
TIMEOUT = 300


class JudgeError(Exception):
    """The judge did not give a usable answer. Never read as a pass."""


def fingerprint(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(hashlib.sha256(p if isinstance(p, bytes) else str(p).encode()).digest())
    return h.hexdigest()[:16]


def _mock(schema):
    def fill(s):
        if "enum" in s:
            return s["enum"][0]
        t = s.get("type")
        if t == "object":
            return {k: fill(v) for k, v in s.get("properties", {}).items()}
        if t == "array":
            return []
        if t == "integer":
            return s.get("minimum", 0)
        return ""
    return fill(schema)


def _extract(text):
    text = text.strip()
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise JudgeError(f"no JSON object in the judge's answer: {text[:120]!r}")
    try:
        return json.loads(m.group(0))
    except ValueError as exc:
        raise JudgeError(f"the judge's answer is not valid JSON ({exc}): {text[:120]!r}") from None


def _claude(model, system, prompt, schema):
    full = (f"{system}\n\n{prompt}\n\nAnswer with ONE JSON object and nothing else. It must match this JSON "
            f"schema:\n{json.dumps(schema)}")
    try:
        p = subprocess.run(["claude", "-p", "--model", model, "--output-format", "json", full],
                           capture_output=True, text=True, timeout=TIMEOUT)
    except FileNotFoundError:
        raise JudgeError("the claude command is not installed or not on PATH") from None
    except subprocess.TimeoutExpired:
        raise JudgeError(f"claude -p did not answer in {TIMEOUT} seconds") from None
    if p.returncode != 0:
        raise JudgeError(f"claude -p exited {p.returncode}: {(p.stderr or p.stdout).strip()[-200:]}")
    try:
        outer = json.loads(p.stdout)
    except ValueError:
        raise JudgeError(f"claude -p printed no JSON: {p.stdout[:120]!r}") from None
    if outer.get("is_error"):
        raise JudgeError(f"claude -p reported an error: {str(outer.get('result'))[:200]}")
    return _extract(str(outer.get("result", ""))), outer.get("total_cost_usd")


def _ollama(model, system, prompt, schema):
    body = json.dumps({"model": model, "stream": False, "format": schema,
                       "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]})
    req = urllib.request.Request(OLLAMA_URL, data=body.encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            out = json.loads(r.read().decode())
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise JudgeError(f"Ollama at {OLLAMA_URL} did not answer: {exc}") from None
    return _extract(str((out.get("message") or {}).get("content", ""))), 0.0


def ask(backend, system, prompt, schema):
    start = time.time()
    if backend == "mock":
        answer, cost = _mock(schema), 0.0
    elif backend.startswith("claude:"):
        answer, cost = _claude(backend.split(":", 1)[1], system, prompt, schema)
    elif backend.startswith("ollama:"):
        answer, cost = _ollama(backend.split(":", 1)[1], system, prompt, schema)
    else:
        raise JudgeError(f"unknown judge backend {backend!r}: use claude:<model>, ollama:<model> or mock")
    if not isinstance(answer, dict):
        raise JudgeError("the judge's answer is not a JSON object")
    missing = [k for k in schema.get("required", []) if k not in answer]
    if missing:
        raise JudgeError(f"the judge's answer lacks {missing}")
    return answer, {"seconds": round(time.time() - start, 2), "cost_usd": cost}


def summarise(items):
    """items: dicts with expected and got (Approved, Rejected or ERROR)."""
    good = [i for i in items if i["expected"] == "Approved"]
    broken = [i for i in items if i["expected"] == "Rejected"]
    return {"approve_n": len(good), "approve_ok": sum(i["got"] == "Approved" for i in good),
            "reject_n": len(broken), "reject_ok": sum(i["got"] == "Rejected" for i in broken),
            "errors": sum(i["got"] == "ERROR" for i in items)}


def armed(summary, rate, min_each):
    """Armed only when BOTH sides clear the rate on at least min_each cases, with no errors."""
    if summary["errors"] or summary["approve_n"] < min_each or summary["reject_n"] < min_each:
        return False
    return (summary["approve_ok"] / summary["approve_n"] >= rate
            and summary["reject_ok"] / summary["reject_n"] >= rate)
