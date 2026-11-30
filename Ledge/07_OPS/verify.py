#!/usr/bin/env python3
"""
VERIFY, the claim ledger checker.
================================================================
Every agent run ends by appending claims to 07_OPS/claims.jsonl (07_OPS/close_loop.py does
it for you). This script proves or disproves each one against the actual files and writes
07_OPS/VERIFY.md.

The rule "a file you did not save did not happen" is easy to write and nobody enforces it
by reading. Without this script, a session can say it built five applications and logged
eight kills, and none of it reaches the record. This is the machine that catches that.

USAGE
  python3 07_OPS/verify.py                 # verify claims from the last 24 hours
  python3 07_OPS/verify.py --since 3       # last 3 days
  python3 07_OPS/verify.py --all
  python3 07_OPS/verify.py --lenient       # exit 0 even on FAILs (for reading by eye, never a schedule)
  python3 07_OPS/verify.py --self-test

CLAIM FORMAT, one JSON object per line:
  {"ts":"2027-01-16T09:12:00","run":"forge","type":"cv_built",
   "company":"Example GmbH","path":"05_OUTPUT/Jane Doe CV - Example GmbH.pdf"}

  type              what gets proved
  ----              ----------------
  cv_built          the PDF exists on disk and is not a stub (8 KB or more)
  letter_built      same, for a cover letter
  applied           the company (and the role, when named) has a row in 04_RECORD/LEDGER.tsv
  tracker_row       same as applied
  parked            the company has a row in 04_RECORD/PARKED.tsv
  logged            the company appears in 04_RECORD/Application Log.md (or its archive)
  staged            the company appears in 00_ME/HANDOFF.md
  committed, research_written, tool_fixed, file_written, artefact
                    the path exists inside Ledge and is not empty (a folder must hold something)
  change            the one named path exists; with `contains`, that exact string is in the file
  profile_read      01_PROFILE/PROFILE.md exists AND the claim names the files read (in `path`)
  blocked           a gate hit (CAPTCHA, account wall, site error): NOTE, never PASS or FAIL;
                    must say what blocked it in `what`
  note              an activity record, not a verifiable claim: NOTE
  void              retires an earlier claim (see apply_voids below)

  Claims written with "event" instead of "type" (HANDS and POST write these) are read as:
    submitted -> applied, ledger -> applied, parked -> parked, log -> logged, draft -> note.

VERDICTS
  PASS, FAIL, UNKNOWN (not provable from this disk), MALFORMED (a claim this checker cannot
  evaluate), SUPERSEDED (retired by a later void), NOTE. **FAIL is the only accusation.**

EXIT CODES
  0  every evaluated claim passed
  1  a FAIL, or nothing at all was evaluated (both are findings)
  2  CANNOT RUN. A setup fault in the checker, NEVER a finding about any agent.
================================================================
"""
import argparse
import datetime
import io
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

MIN_PDF_BYTES = 8000   # a real one-page CV is tens of KB; anything under this is a stub
EVENT_TYPES = {"submitted": "applied", "ledger": "applied", "parked": "parked",
               "log": "logged", "draft": "note"}
PATH_TYPES = ("cv_built", "letter_built", "committed", "research_written", "tool_fixed",
              "file_written", "artefact")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())


def _strip_claim_suffix(s):
    s = s.strip()
    m = re.match(r"^(.*\S)\s*\([^()]*\)\s*$", s)
    if m:
        s = m.group(1).strip()
    m = re.match(r"^(.*\S):\d+$", s)
    if m:
        s = m.group(1).strip()
    return s


def claim_paths(rel):
    """Split a claim's path field into candidate paths. Splits on " and " or a comma only when
    the next word looks like a path (has a "/" or a file extension), so plain prose stays one
    candidate. ONE ARTEFACT, ONE CLAIM: more than one candidate is MALFORMED."""
    s = rel.strip()
    m = re.match(r"^(.*\S)\s*\([^()]*\)\s*$", s)
    if m:
        s = m.group(1).strip()
    nxt = r"(?=\S*(?:/|\.\w{2,5}(?:\s|$)))"
    parts = re.split(r"\s+and\s+" + nxt + r"|,\s*" + nxt, s)
    return [_strip_claim_suffix(p) for p in parts if p.strip()]


def _looks_like_path(s):
    return bool(s) and not any(ch in s for ch in [",", chr(39), chr(34)])


def _read_with_archive(p):
    """Live file plus its rotated archive (07_OPS/rotate.py moves old entries to
    <dir>/_archive/<name>-archive.<ext>). A claim about an entry that has since rotated must
    still resolve."""
    d, name = os.path.split(p)
    stem, ext = os.path.splitext(name)
    text = ""
    for path in (p, os.path.join(d, "_archive", f"{stem}-archive{ext}")):
        try:
            with open(path, encoding="utf-8") as f:
                text += "\n" + f.read()
        except OSError:
            pass
    return text


def _tsv_rows(p):
    rows = []
    for line in _read_with_archive(p).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        rows.append([x.strip() for x in line.split("\t")])
    return rows


class Env:
    """Loads every source of truth once, so 200 claims cost one read each."""
    def __init__(self, ledge):
        self.ledge = ledge
        self.log = norm(_read_with_archive(os.path.join(ledge, "04_RECORD", "Application Log.md")))
        self.handoff = norm(_read_with_archive(os.path.join(ledge, "00_ME", "HANDOFF.md")))
        self.profile = os.path.join(ledge, "01_PROFILE", "PROFILE.md")
        self.ledger = [r for r in _tsv_rows(os.path.join(ledge, "04_RECORD", "LEDGER.tsv")) if len(r) >= 2]
        self.parked = [r for r in _tsv_rows(os.path.join(ledge, "04_RECORD", "PARKED.tsv")) if len(r) >= 2]
        self.companies = {norm(r[0]) for r in self.ledger + self.parked if len(norm(r[0])) >= 2}

    def in_rows(self, rows, company, role=""):
        c, r = norm(company), norm(role)
        return any(norm(x[0]) == c and (not r or norm(x[1]) == r) for x in rows)

    def resolve(self, rel):
        p = os.path.expanduser(rel)
        return p if os.path.isabs(p) else os.path.join(self.ledge, p)


def check(c, env):
    """Return (verdict, detail)."""
    t = c.get("type") or EVENT_TYPES.get(str(c.get("event", "")).strip().lower(), "")
    co = c.get("company", "")

    if t in PATH_TYPES:
        rel = (c.get("path") or "").strip()
        if not rel:
            return ("FAIL" if t != "artefact" else "MALFORMED"), "claim has no path"
        cands = claim_paths(rel)
        if len(cands) > 1:
            return "MALFORMED", ("claim lists several paths. ONE ARTEFACT, ONE CLAIM: file a separate "
                                 "claim per path. Not a finding against the run.")
        rel = cands[0]
        p = env.resolve(rel)
        if not os.path.exists(p):
            if not _looks_like_path(rel):
                return "UNKNOWN", f"{rel} is not a file path, so this checker cannot see it either way"
            return "FAIL", f"missing: {rel}"
        if os.path.isdir(p):
            n = len(os.listdir(p))
            return ("PASS", f"{rel}, folder with {n} entries") if n else ("FAIL", f"{rel} is an EMPTY folder")
        size = os.path.getsize(p)
        floor = MIN_PDF_BYTES if t in ("cv_built", "letter_built") else 1
        if size < floor:
            return "FAIL", f"only {size} bytes: {rel}"
        return "PASS", f"{size} bytes"

    if t in ("applied", "tracker_row"):
        if not co.strip():
            return "MALFORMED", "an applied claim must name the company"
        if env.in_rows(env.ledger, co, c.get("role", "")):
            return "PASS", "row in LEDGER.tsv"
        return "FAIL", "no LEDGER.tsv row for this company" + (" and role" if c.get("role") else "")

    if t == "parked":
        if not co.strip():
            return "MALFORMED", "a parked claim must name the company"
        return ("PASS", "row in PARKED.tsv") if env.in_rows(env.parked, co) else ("FAIL", "no PARKED.tsv row")

    if t == "profile_read":
        if not os.path.exists(env.profile):
            return "FAIL", "01_PROFILE/PROFILE.md not found. The profile index is missing."
        sections = (c.get("path") or "").strip()
        if not sections:
            return "FAIL", "names no profile files. Read the profile by file, never end to end."
        return "PASS", f"attested {sections}, profile present"

    if t == "change":
        rel = (c.get("path") or "").strip()
        if not rel:
            return "MALFORMED", "a change claim with no path proves nothing; name the file the edit landed in"
        cands = claim_paths(rel)
        if len(cands) > 1:
            return "MALFORMED", "claim lists several paths. ONE ARTEFACT, ONE CLAIM."
        p = env.resolve(cands[0])
        if not os.path.isfile(p):
            return "FAIL", f"missing: {cands[0]}"
        needle = c.get("contains")
        if not needle:
            return "PASS", "file exists; no `contains` string named, so the edit itself is unproved"
        try:
            body = io.open(p, encoding="utf-8", errors="replace").read()
        except OSError as e:
            return "UNKNOWN", f"could not read {cands[0]}: {e}"
        return ("PASS", "contains the named string") if needle in body else \
            ("FAIL", f"{cands[0]} exists but does not contain the named string")

    if t == "blocked":
        if not str(c.get("what", "")).strip():
            return "MALFORMED", "a blocked claim must say what blocked the run, in `what`"
        return "NOTE", "blocked record; the gate it names is the owner's or the site's"

    if t == "note":
        return "NOTE", "activity record, not a verifiable claim"

    if t in ("logged", "staged"):
        hay = env.log if t == "logged" else env.handoff
        where = "Application Log" if t == "logged" else "HANDOFF"
        nc = norm(co)
        if not nc:
            return "MALFORMED", f"a {t} claim must name the company"
        if nc in hay:
            return "PASS", where
        # The field is often a description ("Example GmbH thank-you draft"); try the longest
        # company the record knows that the field starts with.
        cands = [k for k in env.companies if nc.startswith(k)]
        if cands and max(cands, key=len) in hay:
            return "PASS", f"{where}, matched on the company '{max(cands, key=len)}'"
        p = str(c.get("path", ""))
        scheme = p.split(":")[0] if ":" in p else ""
        if scheme and "/" not in scheme and " " not in scheme and not p.startswith("/"):
            return "UNKNOWN", f"external artefact ({scheme}), not provable from disk"
        return "FAIL", f"not found in the {where}"

    return "MALFORMED", f"unrecognised claim type '{t}'"


def apply_voids(claims):
    """Mark claims retired by a later `void`, return the list without the voids.

    A void targets ONE claim. Preferred and exact:
      {"type":"void","company":"Example GmbH","voids":"staged","voids_ts":"2027-01-15T14:10:00"}
    Without `voids_ts` it retires claims of that company and type that are strictly OLDER than
    the void. A void never blankets the future, and never retires a right claim beside a wrong one.
    """
    def ts_of(c):
        try:
            t = datetime.datetime.fromisoformat(c.get("ts", ""))
            return t.replace(tzinfo=None)
        except (ValueError, TypeError):
            return None

    for v in [c for c in claims if c.get("type") == "void"]:
        vco, vtype, vts = norm(v.get("company")), v.get("voids", ""), ts_of(v)
        target_ts = (v.get("voids_ts") or "").strip()
        for c in claims:
            if c.get("type") == "void" or norm(c.get("company")) != vco or c.get("type") != vtype:
                continue
            if target_ts:
                if c.get("ts") == target_ts:
                    c["_void"] = True
                continue
            cts = ts_of(c)
            if vts is None or cts is None or cts < vts:
                c["_void"] = True
    return [c for c in claims if c.get("type") != "void"]


def load_claims(path, since_days):
    """Live claims.jsonl plus its rotated archive. Returns (claims, skipped_lines).
    Undated or badly dated claims are ALWAYS checked, never dropped."""
    cutoff = None if since_days is None else datetime.datetime.now() - datetime.timedelta(days=since_days)
    claims, skipped = [], 0
    for line in _read_with_archive(path).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            c = json.loads(line)
        except ValueError:
            skipped += 1
            continue
        if not isinstance(c, dict):
            skipped += 1
            continue
        if cutoff is not None:
            try:
                t = datetime.datetime.fromisoformat(c.get("ts") or c.get("date") or "").replace(tzinfo=None)
                if t < cutoff:
                    continue
            except (ValueError, TypeError):
                pass
        claims.append(c)
    return claims, skipped


def evaluate(claims, ledge):
    claims = apply_voids(claims)
    env = Env(ledge)
    return [(c, "SUPERSEDED", "retired by a later void claim") if c.get("_void") else (c, *check(c, env))
            for c in claims]


def report(results, window, skipped, missing_file):
    count = {v: sum(1 for _, x, _ in results if x == v)
             for v in ("PASS", "FAIL", "UNKNOWN", "MALFORMED", "SUPERSEDED", "NOTE")}
    n = len(results)
    evaluated = n - count["NOTE"]
    now = datetime.datetime.now().isoformat(timespec="seconds")
    L = ["# VERIFY, did the last run's claims come true?", "",
         f"Generated {now} by `07_OPS/verify.py`. Window: {window}.", "",
         f"**{count['PASS']} passed, {count['FAIL']} FAILED, {count['UNKNOWN']} unknown, "
         f"{count['MALFORMED']} malformed, {count['SUPERSEDED']} superseded**"
         + (f", {count['NOTE']} notes (activity records, not claims)" if count["NOTE"] else "")
         + f", out of {n} lines, of which **{evaluated} were evaluated**."
         + (f" {skipped} unreadable lines skipped." if skipped else ""), ""]

    def table(verdict, title, intro):
        rows = [(c, d) for c, v, d in results if v == verdict]
        if not rows:
            return []
        out = [f"## {title}", "", intro, "", "| Claim | Company or path | Detail | Run |", "|---|---|---|---|"]
        for c, d in rows:
            kind = c.get("type") or c.get("event") or "?"
            out.append(f"| `{kind}` | {c.get('company') or c.get('path', '')} | {d} | "
                       f"{c.get('run') or c.get('agent') or '?'} |")
        return out + [""]

    if count["FAIL"]:
        L += table("FAIL", "Failures", "Each of these is a run that reported success and did not deliver it.")
    elif evaluated == 0:
        L += ["## NOTHING WAS CHECKED", "",
              "**Nothing in this window was evaluated, so this report proves nothing. It is not a clean "
              "bill of health.** Either no agent ran, or an agent ran and did not close its loop by "
              "appending to `07_OPS/claims.jsonl`. **Both are findings.** Widen the window with "
              "`--since N` before concluding anything."
              + (" `07_OPS/claims.jsonl` does not exist yet: normal on a fresh install, until the first "
                 "run closes its loop." if missing_file else ""), ""]
    else:
        L += ["## No failures", "", "Every evaluated claim is backed by a file, a record row or a log entry.", ""]
    L += table("UNKNOWN", "Unknown", "Not proved and not disproved. Treat as unverified, never as passed.")
    L += table("MALFORMED", "Malformed claims", "**Not failures.** The claim was written in a shape this "
               "checker cannot evaluate. Fix how the claim is written next time.")
    L += table("SUPERSEDED", "Superseded", "Retired by a later `void` claim. The ledger is append-only.")
    L += ["---", "",
          "**How to read a FAIL.** The work was claimed and the artefact is not there. Fix the artefact, "
          "never the claim: a FAIL resolved by deleting the claim line makes this layer worthless."]
    return "\n".join(L) + "\n", count, evaluated


def self_test():
    print("SELF TEST. Each claim must land on its expected verdict.\n")
    with tempfile.TemporaryDirectory() as h:
        for d in ("00_ME", "01_PROFILE", "04_RECORD", "05_OUTPUT", "07_OPS"):
            os.makedirs(os.path.join(h, d))
        def put(rel, text):
            io.open(os.path.join(h, rel), "w", encoding="utf-8").write(text)
        put("01_PROFILE/PROFILE.md", "# profile\n")
        put("04_RECORD/LEDGER.tsv", "# header\nExample GmbH\tJunior Analyst\t2027-01-15\tOPEN\t2027-01-15\tNO\n")
        put("04_RECORD/PARKED.tsv", "# header\nSample Ltd\tAnalyst\thttps://x\tCAPTCHA\t2027-01-15\tOPEN\n")
        put("04_RECORD/Application Log.md", "## 2027-01-15\nExample GmbH applied.\n")
        put("00_ME/HANDOFF.md", "# STATE\nDemo Corp staged.\n")
        put("05_OUTPUT/cv.pdf", "x" * 9000)
        put("05_OUTPUT/stub.pdf", "x" * 10)
        put("07_OPS/note.md", "the needle is here\n")
        cases = [
            ({"type": "cv_built", "path": "05_OUTPUT/cv.pdf"}, "PASS"),
            ({"type": "cv_built", "path": "05_OUTPUT/stub.pdf"}, "FAIL"),
            ({"type": "cv_built", "path": "05_OUTPUT/none.pdf"}, "FAIL"),
            ({"type": "cv_built", "path": "05_OUTPUT/cv.pdf and 05_OUTPUT/stub.pdf"}, "MALFORMED"),
            ({"type": "applied", "company": "Example GmbH", "role": "Junior Analyst"}, "PASS"),
            ({"type": "applied", "company": "Example GmbH", "role": "Other Role"}, "FAIL"),
            ({"event": "submitted", "company": "example gmbh"}, "PASS"),
            ({"event": "parked", "company": "Sample Ltd"}, "PASS"),
            ({"event": "parked", "company": "Nobody Inc"}, "FAIL"),
            ({"event": "draft", "company": "Example GmbH"}, "NOTE"),
            ({"type": "logged", "company": "Example GmbH"}, "PASS"),
            ({"type": "logged", "company": "Example GmbH thank-you draft"}, "PASS"),
            ({"type": "logged", "company": "Demo Corp"}, "FAIL"),
            ({"type": "staged", "company": "Demo Corp"}, "PASS"),
            ({"type": "profile_read", "path": "01-identity.md, 05-experience.md"}, "PASS"),
            ({"type": "profile_read", "path": ""}, "FAIL"),
            ({"type": "change", "path": "07_OPS/note.md", "contains": "needle"}, "PASS"),
            ({"type": "change", "path": "07_OPS/note.md", "contains": "absent"}, "FAIL"),
            ({"type": "change"}, "MALFORMED"),
            ({"type": "blocked", "what": "CAPTCHA"}, "NOTE"),
            ({"type": "blocked"}, "MALFORMED"),
            ({"type": "invented"}, "MALFORMED"),
            ({"type": "file_written", "path": "a vault item, 'secret'"}, "UNKNOWN"),
            ({"type": "staged", "company": "Gone Co", "ts": "2027-01-01T10:00:00"}, "SUPERSEDED"),
            ({"type": "staged", "company": "Gone Co", "ts": "2027-01-03T10:00:00"}, "FAIL"),
        ]
        claims = [dict(c) for c, _ in cases] + [
            {"type": "void", "company": "Gone Co", "voids": "staged", "ts": "2027-01-02T10:00:00"}]
        results = evaluate(claims, h)
        bad = 0
        for (c, want), (_, got, detail) in zip(cases, results):
            ok = got == want
            bad += not ok
            print("  [%s] %-60s expected %-10s got %s" % ("ok " if ok else "BAD", json.dumps(c)[:60], want, got))
        text, count, evaluated = report([], "test", 0, True)
        ok = "NOTHING WAS CHECKED" in text and evaluated == 0
        bad += not ok
        print("  [%s] zero claims reads as NOTHING WAS CHECKED, never as clean" % ("ok " if ok else "BAD"))
    print()
    if bad:
        print("%d CASE(S) WRONG. Do not trust this checker." % bad)
        return 1
    print("All %d cases correct." % (len(cases) + 1))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--claims", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--since", type=float, default=1, help="days back")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--strict", action="store_true", help="kept for old callers; FAILs always exit 1")
    ap.add_argument("--lenient", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()

    try:
        ledge = str(ledgecfg.home())
        claims_path = a.claims or str(ledgecfg.path("07_OPS", "claims.jsonl"))
        out = a.out or str(ledgecfg.path("07_OPS", "VERIFY.md"))
    except (OSError, ValueError) as exc:
        print(f"VERIFY, CANNOT RUN: {exc}")
        return 2
    problems = []
    for rel in ("04_RECORD/LEDGER.tsv", "04_RECORD/Application Log.md", "00_ME/HANDOFF.md"):
        if not os.path.isfile(os.path.join(ledge, rel)):
            problems.append(f"{rel} not found")
    for d in ("04_RECORD", "05_OUTPUT", "07_OPS"):
        if not os.path.isdir(os.path.join(ledge, d)):
            problems.append(f"expected folder missing: {d}/")
    if problems:
        msg = ("# VERIFY, CANNOT RUN\n\n"
               f"Generated {datetime.datetime.now().isoformat(timespec='seconds')}. LEDGE_HOME is `{ledge}`.\n\n"
               "**This is a fault in the checker's own setup, NOT a finding about any agent.**\n\n"
               + "\n".join(f"- {p}" for p in problems)
               + "\n\nNo claim was checked. Fix the paths (LEDGE_HOME, then ledge_home in the config), then re-run.\n")
        io.open(out, "w", encoding="utf-8").write(msg)
        if not a.quiet:
            print(msg)
        return 2

    missing_file = not os.path.exists(claims_path)
    claims, skipped = load_claims(claims_path, None if a.all else a.since)
    results = evaluate(claims, ledge)
    window = "all time" if a.all else f"last {a.since:g} day(s)"
    text, count, evaluated = report(results, window, skipped, missing_file)
    io.open(out, "w", encoding="utf-8").write(text)
    if not a.quiet:
        print(text)
    if a.lenient:
        return 0
    return 1 if (count["FAIL"] or evaluated == 0) else 0


if __name__ == "__main__":
    sys.exit(main())
