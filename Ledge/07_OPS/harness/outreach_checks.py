#!/usr/bin/env python3
"""
OUTREACH CHECKS. The workflow layer for one TRACE outreach job. Every check measures something
itself. None of them trusts what TRACE says about its own work.

  preflight   the harness fingerprint has a passing replay (replay.py); nothing runs without one
  draft       company_not_banned (runs 07_OPS/company_ban_check.py), person_card_exists (the file
              under 06_RESEARCH/people/ names the person and carries a link), specific_fact_grounded
              (this script fetches the source page itself and finds the quote on it), gate_approved
              (runs gate.py itself)
  on-record   the Gmail draft holds a body the gate approved (ledger.sqlite has an Approved run for
              this exact body). LinkedIn texts pass "linkedin" as the id: they are handed to the
              owner in chat, never sent by an agent.
  outcome     MEASURED from the text the owner actually sent (saved from Gmail Sent to a file):
              sent_as_drafted needs similarity 0.95 or more; sent_rewritten needs less, and writes an
              escape record to the failure library with what the owner cut and wrote instead, plus
              the pair to voice/pairs/; deleted needs the owner's reason and writes an escape record.

USAGE
  H=07_OPS/harness/outreach_checks.py
  python3 $H preflight
  python3 $H draft --draft 06_RESEARCH/outreach-drafts/OD-20261127-001.json --person-card "06_RESEARCH/people/Example GmbH - Mara Example.md"
  python3 $H on-record --draft <draft.json> --gmail-draft-id <id or linkedin>
  python3 $H outcome --draft <draft.json> sent_as_drafted|sent_rewritten --sent-text-file <file>
  python3 $H outcome --draft <draft.json> deleted --why "the owner's reason"

EXIT CODES  0 every check passed   1 a check failed (fix exactly that and run again)   2 setup fault

The agent never sends. A Gmail draft is created only after `draft` exits 0, and the Gmail guard in
guards/ refuses any send to anyone but the owner.
"""
import argparse
import datetime as dt
import difflib
import html
import ipaddress
import json
import os
import re
import socket
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import contract, fingerprint, gate, replay  # noqa: E402,E401

LEDGE = contract.LEDGE
PEOPLE = os.path.join(LEDGE, "06_RESEARCH", "people")
CANDIDATES = os.path.join(HERE, "failures", "candidates")
PAIRS = os.path.join(HERE, "voice", "pairs")
SAME = 0.95
FETCH_TIMEOUT = 30
MAX_PAGE = 3_000_000


class SetupFault(Exception):
    pass


def _abs(path):
    return path if os.path.isabs(path) else os.path.join(LEDGE, path)


def _load(path):
    with open(_abs(path), encoding="utf-8") as fh:
        return json.load(fh)


# ------------------------------------------------------------------ preflight
def check_preflight():
    try:
        fp = fingerprint.compute()
    except Exception as exc:  # noqa: BLE001, any failure here is a setup fault
        raise SetupFault(f"could not fingerprint the harness: {exc}")
    if not fingerprint.passing(fp):
        raise SetupFault(f"harness fingerprint {fp} has no passing replay. Run python3 07_OPS/harness/replay.py")
    return True, f"fingerprint {fp} has a passing replay"


# ---------------------------------------------------------------------- draft
def check_company_not_banned(d):
    script = os.path.join(LEDGE, "07_OPS", "company_ban_check.py")
    if not os.path.isfile(script):
        raise SetupFault("07_OPS/company_ban_check.py is missing, so the ban list cannot be checked")
    p = subprocess.run([sys.executable, script, "--company", d["company"]], capture_output=True, text=True,
                       timeout=60, env=dict(os.environ, LEDGE_HOME=LEDGE))
    if p.returncode == 2:
        raise SetupFault(f"company_ban_check.py could not run: {(p.stdout + p.stderr).strip()[-200:]}")
    last = (p.stdout.strip().splitlines() or ["no output"])[-1]
    return p.returncode == 0, last[:200]


def check_person_card_exists(d, card):
    real = os.path.realpath(_abs(card))
    if not real.startswith(os.path.realpath(PEOPLE) + os.sep):
        return False, f"{card} is not under 06_RESEARCH/people/"
    if not os.path.isfile(real):
        return False, f"{card} does not exist. TRACE writes the person to disk before drafting"
    with open(real, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    name = (d.get("recipient") or {}).get("name")
    if name and name.split()[0].lower() not in text.lower():
        return False, f"{card} does not mention {name}"
    if not re.search(r"https?://", text):
        return False, f"{card} carries no link to where the person was found"
    return True, f"{card}: {len(text)} characters, names {name or 'NOT FOUND'}, carries a link"


def _public_host(url):
    """Only http(s) to a public address. A source page on a private or local address is refused,
    because a posting or card could steer the fetch at the owner's own machine or network."""
    u = urllib.parse.urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        return False
    try:
        infos = socket.getaddrinfo(u.hostname, None)
    except OSError:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
            return False
    return True


def _norm(text):
    text = unicodedata.normalize("NFKC", html.unescape(text)).casefold()
    text = re.sub(r"[‘’]", "'", text)
    text = re.sub(r"[“”]", '"', text)
    return " ".join(re.sub(r"[^\w'\"%.,:;!?$-]+", " ", text).split())


class _PublicRedirectsOnly(urllib.request.HTTPRedirectHandler):
    """A redirect is checked like the first address, so a public page cannot bounce the fetch inward."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not _public_host(newurl):
            raise urllib.error.URLError("refused a redirect to a private or non-http address")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_PublicRedirectsOnly)


def fetch_text(url):
    if not _public_host(url):
        return None, "not a public http(s) address"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; LedgeKit fact check)"})
    try:
        with _OPENER.open(req, timeout=FETCH_TIMEOUT) as r:
            raw = r.read(MAX_PAGE).decode(r.headers.get_content_charset() or "utf-8", errors="replace")
    except (urllib.error.URLError, OSError, ValueError) as exc:
        return None, str(exc)
    raw = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    return re.sub(r"(?s)<[^>]+>", " ", raw), None


def check_specific_fact_grounded(d):
    if d.get("kind") == "blank_connection_request":
        return True, "a blank connection request states no fact"
    fact = d.get("specific_fact") or {}
    ref, quote = str(fact.get("source_ref", "")), str(fact.get("source_quote", ""))
    if ref.startswith("gmail:"):
        return True, ("NOT PROVEN, FLAG FOR THE OWNER: the source is a Gmail thread and this script cannot "
                      "read mail. The owner checks the quote against the thread before sending.")
    if not re.match(r"https?://", ref):
        return False, f"source_ref {ref!r} is neither a URL nor gmail:<threadId>"
    page, err = fetch_text(ref)
    if page is None:
        return False, f"the source could not be fetched ({err}). An unreachable source is a gap, never a clearance"
    found = _norm(quote) in _norm(page)
    return found, (f"quote found on {ref}" if found else f"the quote is not on {ref}. Quote the page word for word")


def check_gate_approved(draft_path):
    p = subprocess.run([sys.executable, os.path.join(HERE, "gate.py"), "--draft", _abs(draft_path), "--json"],
                       capture_output=True, text=True, timeout=1800, env=dict(os.environ, LEDGE_HOME=LEDGE))
    if p.returncode == 2:
        raise SetupFault(p.stdout.strip()[-300:])
    try:
        out, _ = json.JSONDecoder().raw_decode(p.stdout.lstrip())
    except ValueError:
        return False, p.stdout.strip()[-300:]
    fired = sorted({f["rule"] for v in out["verdicts"] for f in v["findings"]})
    return p.returncode == 0, f"gate {out['verdict']} on attempt {out['attempt']}, rules fired {fired or 'none'}"


# ------------------------------------------------------------------ on-record
def check_approved_body_on_record(d, gid):
    gid = str(gid or "").strip()
    if d["channel"].startswith("linkedin"):
        return gid == "linkedin", ("the LinkedIn text is handed to the owner in chat" if gid == "linkedin"
                                   else "a LinkedIn draft passes --gmail-draft-id linkedin")
    if not gid:
        return False, "no Gmail draft id"
    if not os.path.isfile(gate.LEDGER):
        return False, "ledger.sqlite does not exist yet: the gate has never approved anything"
    con = gate.open_ledger()
    row = con.execute("SELECT id FROM gate_runs WHERE draft_id = ? AND verdict = 'Approved' AND body_sha256 = ?",
                      (d["draft_id"], gate.body_sha(d["body"] or ""))).fetchone()
    con.close()
    return bool(row), (f"Approved gate run {row[0]} holds this exact body; Gmail draft {gid}" if row
                       else "no Approved gate run for this exact body")


# -------------------------------------------------------------------- outcome
def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", gate.normalize(text)) if len(s.strip()) > 3]


def _similarity(a, b):
    return difflib.SequenceMatcher(None, gate.normalize(a), gate.normalize(b)).ratio()


def _escape(d, why):
    os.makedirs(CANDIDATES, exist_ok=True)
    src = os.path.join(CANDIDATES, f"escape-{d['draft_id']}.json")
    with open(src, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=2, ensure_ascii=True)
    schema, rules = contract.load_json(contract.SCHEMA_PATH), contract.load_json(contract.RULES_PATH)
    return replay.add(src, why, [], "Rejected", "escape", "major", schema, rules, fingerprint.compute())


def outcome(d, kind, sent_file, why):
    if kind == "deleted":
        if len(str(why or "").strip()) < 10:
            return False, "a deleted draft needs the owner's reason: --why \"...\""
        return True, f"escape record {_escape(d, 'The owner deleted the approved draft. Their reason: ' + why.strip())}"
    if not sent_file or not os.path.isfile(sent_file):
        return False, "--sent-text-file is missing: save the sent message's text from Gmail Sent first"
    with open(sent_file, encoding="utf-8") as fh:
        sent = fh.read()
    r = _similarity(d["body"] or "", sent)
    if kind == "sent_as_drafted":
        if r < SAME:
            return False, f"similarity {r:.3f} is under {SAME}: the owner rewrote it, so the outcome is sent_rewritten"
        return True, f"similarity {r:.3f}"
    if r >= SAME:
        return False, f"similarity {r:.3f}: that is sent_as_drafted"
    before, after = _sentences(d["body"] or ""), _sentences(sent)
    cut = [s for s in before if s not in after]
    wrote = [s for s in after if s not in before]
    rid = _escape(d, f"The owner rewrote the approved draft before sending (similarity {r:.2f}). "
                     f"Cut: {cut[:4]}. Wrote instead: {wrote[:4]}.")
    os.makedirs(PAIRS, exist_ok=True)
    with open(os.path.join(PAIRS, f"{d['draft_id']}.json"), "w", encoding="utf-8") as fh:
        json.dump({"id": d["draft_id"], "date": dt.date.today().isoformat(), "draft_text": d["body"], "sent_text": sent},
                  fh, indent=2, ensure_ascii=True)
    with open(os.path.join(CANDIDATES, "rewrites.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"draft_id": d["draft_id"], "similarity": round(r, 3), "cut": cut, "wrote": wrote,
                             "escape_record": rid}, ensure_ascii=True) + "\n")
    return True, f"similarity {r:.3f}, escape record {rid}, {len(cut)} sentence(s) cut. The cut phrases are the next rules to add."


def report(results):
    for name, (ok, detail) in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name:26s} {detail}")
    bad = [n for n, (ok, _) in results if not ok]
    print("\nRESULT  " + ("every check passed" if not bad else f"{len(bad)} check(s) failed: {', '.join(bad)}"))
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Outreach workflow checks. Exit 0 pass, 1 fail, 2 setup fault.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight")
    p = sub.add_parser("draft")
    p.add_argument("--draft", required=True)
    p.add_argument("--person-card", required=True)
    p = sub.add_parser("on-record")
    p.add_argument("--draft", required=True)
    p.add_argument("--gmail-draft-id", required=True)
    p = sub.add_parser("outcome")
    p.add_argument("--draft", required=True)
    p.add_argument("kind", choices=["sent_as_drafted", "sent_rewritten", "deleted"])
    p.add_argument("--sent-text-file")
    p.add_argument("--why")
    a = ap.parse_args(argv)
    try:
        results = [("preflight", check_preflight())]
        if a.cmd == "preflight":
            return report(results)
        d = _load(a.draft)
        if a.cmd == "draft":
            results += [("company_not_banned", check_company_not_banned(d)),
                        ("person_card_exists", check_person_card_exists(d, a.person_card)),
                        ("specific_fact_grounded", check_specific_fact_grounded(d)),
                        ("gate_approved", check_gate_approved(a.draft))]
        elif a.cmd == "on-record":
            results.append(("approved_body_on_record", check_approved_body_on_record(d, a.gmail_draft_id)))
        else:
            results.append((a.kind, outcome(d, a.kind, a.sent_text_file, a.why)))
    except (SetupFault, OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        print(f"CANNOT RUN: {exc}. Setup fault, not a finding.")
        return 2
    return report(results)


if __name__ == "__main__":
    sys.exit(main())
