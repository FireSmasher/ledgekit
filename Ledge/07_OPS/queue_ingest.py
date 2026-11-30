#!/usr/bin/env python3
"""
QUEUE INGEST. Send queued postings to today's survivors file, UNSCREENED, best first.

THE FEED, two files in 06_RESEARCH/postings/ (both optional):
  QUEUE.jsonl  written by 07_OPS/ats_sweep.py: every posting that passed its filter, including the
               ones over its per-run cap. One JSON object per line.
  LINKS.txt    links YOU give. One posting per line:
                   https://jobs.example.com/123
                   https://jobs.example.com/456 | Example GmbH | Junior Analyst
               Company and role are optional; give them when you know them. A line starting with #
               is skipped. Links you give rank first: you picked them on purpose.

Every posting lands UNSCREENED. The screening model reads each body and makes every kill.
A posting whose URL is already in a survivors file, or whose company and role are already in
04_RECORD/LEDGER.tsv, is skipped.

ORDER (it changes the order only, it never drops a row):
  links you give first, then public ATS boards (Ashby, Greenhouse, Lever: one permalink per job, no
  account), recruiter-farm company names last, and any source killed at least 80 percent of the
  time over the last 14 days of survivors files goes below the rest, while at least one other
  measured source is still below that bar. When every source is that dead, the queue is stale, not
  one source, and nobody is demoted.

USAGE
  python3 07_OPS/queue_ingest.py ingest [--limit 40] [--track A] [--dry-run]
  python3 07_OPS/queue_ingest.py show <url>      the queue row for one posting, for screening
  python3 07_OPS/queue_ingest.py --self-test

The kill switch: when the file STOP exists in the Ledge folder, ingest does nothing (exit 0).

EXIT CODES
  0  done (or nothing to do)
  1  survivors.py rejected lines or its injection scan hit, or `show` found no such row. A finding.
  2  cannot run. A setup fault, NEVER a finding.
"""
import argparse
import csv
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

LEDGE = str(ledgecfg.home())
QUEUE = str(ledgecfg.path("06_RESEARCH", "postings", "QUEUE.jsonl"))
LINKS = str(ledgecfg.path("06_RESEARCH", "postings", "LINKS.txt"))
DEFAULT_LIMIT = 40


def clean(v):
    return " ".join(str(v or "").replace("|", "/").split())


def load_queue(path=QUEUE):
    """Rows of QUEUE.jsonl, last row per URL wins. A broken line is counted, never fatal."""
    rows, bad = {}, 0
    if not os.path.exists(path):
        return [], 0
    with open(path, encoding="utf-8") as f:
        for l in f:
            if not l.strip():
                continue
            try:
                r = json.loads(l)
            except ValueError:
                bad += 1
                continue
            if isinstance(r, dict) and str(r.get("url", "")).startswith(("http://", "https://")):
                rows[r["url"]] = r
            else:
                bad += 1
    return list(rows.values()), bad


def load_links(path=LINKS):
    """Rows from the links you give. (rows, refused lines)."""
    rows, bad = [], []
    if not os.path.exists(path):
        return rows, bad
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = [x.strip() for x in s.split("|")]
            url = parts[0]
            u = urlparse(url)
            if u.scheme not in ("http", "https") or not u.netloc:
                bad.append("line %d: %r is not a web link" % (n, url[:80]))
                continue
            company = parts[1] if len(parts) > 1 and parts[1] else (u.netloc.split(":")[0])
            tail = [x for x in u.path.split("/") if x]
            role = parts[2] if len(parts) > 2 and parts[2] else "role not given (%s)" % (tail[-1] if tail else u.netloc)
            rows.append({"url": url, "company_name": company, "title": role, "ats": "", "source": "links",
                         "account_required": "unknown", "track_hint": parts[3] if len(parts) > 3 else ""})
    return rows, bad


def already_seen(ledge):
    urls = set()
    for f in glob.glob(os.path.join(ledge, "06_RESEARCH", "survivors-*.json")):
        try:
            with open(f, encoding="utf-8") as fh:
                urls.update(p.get("url", "") for p in json.load(fh).get("postings", []))
        except (OSError, ValueError):
            continue
    applied = set()
    ledger = os.path.join(ledge, "04_RECORD", "LEDGER.tsv")
    if os.path.exists(ledger):
        with open(ledger, encoding="utf-8") as fh:
            for row in csv.reader(fh, delimiter="\t"):
                if row and not row[0].startswith("#") and len(row) > 1:
                    applied.add((row[0].strip().lower(), row[1].strip().lower()))
    return urls, applied


def track_of(row):
    return (row.get("track_hint") or "").split(",")[0].strip()


SOURCE_PREFERRED = {"links": 3, "ashby": 2, "greenhouse": 2, "lever": 2}
FARM_COMPANY = re.compile(r"\b(recruit\w*|staffing|manpower|outsourc\w*|employment agency|talent (partners?|solutions?))\b", re.I)
FARM_PENALTY = -3
KILL_RATE_DEMOTE = 0.80          # a source killed this often in the window ranks below everything else
KILL_RATE_MIN_SCREENED = 10      # fewer screened than this and the rate is noise, no demotion
KILL_RATE_WINDOW_DAYS = 14
KILL_RATE_PENALTY = -3


def source_key(r):
    """'links' for a link you gave, else the ats field, else the url host."""
    if r.get("source") == "links":
        return "links"
    ats = str(r.get("ats") or "").lower()
    if ats and ats not in ("unknown", "?"):
        return ats
    return urlparse(r.get("url") or "").netloc.lower() or "unknown"


def source_kill_rates(ledge, today=None):
    """{source: kill rate} over survivors-*.json in the window. Only sources with enough screened rows."""
    today = today or datetime.date.today()
    cut = (today - datetime.timedelta(days=KILL_RATE_WINDOW_DAYS)).isoformat()
    screened, killed = {}, {}
    for f in glob.glob(os.path.join(ledge, "06_RESEARCH", "survivors-*.json")):
        day = os.path.basename(f)[len("survivors-"):][:10]
        if day < cut:
            continue
        try:
            with open(f, encoding="utf-8") as fh:
                posts = json.load(fh).get("postings", [])
        except (OSError, ValueError):
            continue
        for p in posts:
            v = str(p.get("verdict") or "").upper()
            if v in ("", "UNSCREENED"):
                continue
            a = source_key(p)
            screened[a] = screened.get(a, 0) + 1
            if v == "KILL":
                killed[a] = killed.get(a, 0) + 1
    return {a: killed.get(a, 0) / n for a, n in screened.items() if n >= KILL_RATE_MIN_SCREENED and a != "unknown"}


def demoted_sources(kill_rates):
    if not kill_rates or min(kill_rates.values()) >= KILL_RATE_DEMOTE:
        return set()
    return {a for a, v in kill_rates.items() if v >= KILL_RATE_DEMOTE}


def source_adjust(r, demoted):
    k = source_key(r)
    adj = SOURCE_PREFERRED.get(k, 0)
    if FARM_COMPANY.search(r.get("company_name") or ""):
        adj += FARM_PENALTY
    if k in demoted:
        adj += KILL_RATE_PENALTY
    return adj


def lines_for(queue, seen_urls, applied, limit, track=None, kill_rates=None):
    out = []
    demoted = demoted_sources(kill_rates or {})
    rows = sorted(((source_adjust(r, demoted), r) for r in queue), key=lambda x: -x[0])   # stable inside a score
    taken = set()
    for _, r in rows:
        if r["url"] in seen_urls or r["url"] in taken:
            continue
        if (str(r.get("company_name", "")).lower(), str(r.get("title", "")).lower()) in applied:
            continue
        if track and track_of(r) and track_of(r) != track:
            continue
        et = r.get("employment_type")
        hours = "full time" if et in ("full_time", "full time") else clean(et or "unknown")
        acct = "unknown" if r.get("source") == "links" else (r.get("account_required") or "unknown")
        out.append(" | ".join([clean(r.get("company_name")), clean(r.get("title")), r["url"],
                               clean(r.get("posted_on") or r.get("first_seen") or "unknown"),
                               clean(r.get("body_language") or "unknown"), clean(r.get("language_sentence") or "not quoted"),
                               clean(r.get("ats") or "unknown"), clean(acct), hours]))
        taken.add(r["url"])
        if len(out) >= limit:
            break
    return out


def self_test():
    ok_all = []

    def ok(name, cond):
        ok_all.append((name, bool(cond)))
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "06_RESEARCH", "postings")); os.makedirs(os.path.join(d, "04_RECORD"))
        with open(os.path.join(d, "06_RESEARCH", "survivors-2026-01-12.json"), "w") as fh:
            json.dump({"postings": [{"url": "https://a.example/1"}]}, fh)
        with open(os.path.join(d, "04_RECORD", "LEDGER.tsv"), "w") as fh:
            fh.write("# header\nExample GmbH\tAnalyst\t2026-01-01\tOPEN\n")
        q = [{"url": "https://a.example/1", "company_name": "Old", "title": "X", "track_hint": "A"},
             {"url": "https://a.example/2", "company_name": "Example GmbH", "title": "Analyst", "track_hint": "A"},
             {"url": "https://a.example/3", "company_name": "New | Co", "title": "Graduate", "track_hint": "A",
              "employment_type": "full_time", "body_language": "EN"},
             {"url": "https://a.example/4", "company_name": "Example Labs", "title": "Intern", "track_hint": "B"}]
        seen, applied = already_seen(d)
        got = lines_for(q, seen, applied, 10, "A")
        ok("skips a seen url and an applied company and role, strips pipes",
           len(got) == 1 and got[0].startswith("New / Co | Graduate | https://a.example/3") and got[0].endswith("full time"))
        ok("track filter", len(lines_for(q, seen, applied, 10, "B")) == 1 and len(lines_for(q, seen, applied, 10)) == 2)
        ok("limit holds", len(lines_for(q, set(), set(), 1)) == 1)

        lp = os.path.join(d, "06_RESEARCH", "postings", "LINKS.txt")
        with open(lp, "w") as fh:
            fh.write("# my links\nhttps://jobs.example.com/acme/987\n"
                     "https://jobs.example.com/acme/654 | Example Co | Data Analyst | A\n"
                     "not a link\njavascript:alert(1)\n")
        links, bad = load_links(lp)
        ok("two good links read, two bad lines refused", len(links) == 2 and len(bad) == 2)
        ok("a bare link gets its host and a role note", links[0]["company_name"] == "jobs.example.com"
           and links[0]["title"] == "role not given (987)")
        ok("company, role and track are read when given", links[1]["company_name"] == "Example Co"
           and links[1]["title"] == "Data Analyst" and links[1]["track_hint"] == "A")

        qp = os.path.join(d, "06_RESEARCH", "postings", "QUEUE.jsonl")
        with open(qp, "w") as fh:
            fh.write(json.dumps({"url": "https://jobs.ashbyhq.com/x/1", "company_name": "X", "title": "Ops", "ats": "ashby"}) + "\n")
            fh.write("{broken\n")
            fh.write(json.dumps({"url": "https://jobs.ashbyhq.com/x/1", "company_name": "X", "title": "Ops v2", "ats": "ashby"}) + "\n")
            fh.write(json.dumps({"url": "ftp://x"}) + "\n")
        qrows, qbad = load_queue(qp)
        ok("queue: last row per url wins, broken and non-web lines counted", len(qrows) == 1
           and qrows[0]["title"] == "Ops v2" and qbad == 2)

        sq = [{"url": "https://x.example/9", "company_name": "EXAMPLE RECRUIT", "title": "Sales", "ats": "other"},
              {"url": "https://acme.example/job/1", "company_name": "Example Energy", "title": "Operations", "ats": "other"},
              {"url": "https://jobs.ashbyhq.com/ex/2", "company_name": "Example Board", "title": "Operations", "ats": "ashby"}] + links
        sg = [l.split(" | ")[0] for l in lines_for(sq, set(), set(), 10)]
        ok("links first, then ATS boards, farms last, nothing dropped",
           sg == ["jobs.example.com", "Example Co", "Example Board", "Example Energy", "EXAMPLE RECRUIT"])
        ok("a link you give never claims to need no account", lines_for(links, set(), set(), 1)[0].split(" | ")[7] == "unknown")

        kd = os.path.join(d, "06_RESEARCH", "survivors-%s.json" % datetime.date.today().isoformat())
        with open(kd, "w") as fh:
            json.dump({"postings": [{"url": "https://k/%d" % i, "ats": "workday", "verdict": "KILL"} for i in range(10)]
                       + [{"url": "https://a/%d" % i, "ats": "ashby", "verdict": "KILL" if i % 2 else "SURVIVES"} for i in range(10)]
                       + [{"url": "https://k/w", "ats": "rare", "verdict": "KILL"}]
                       + [{"url": "https://u/%d" % i, "ats": "lever", "verdict": "UNSCREENED"} for i in range(12)]}, fh)
        rates = source_kill_rates(d)
        ok("kill rates measured on screened rows only", rates.get("workday") == 1.0 and rates.get("ashby") == 0.5
           and "rare" not in rates and "lever" not in rates)
        ok("the dead source is demoted", demoted_sources(rates) == {"workday"})
        ok("every source dead demotes nobody", demoted_sources({"workday": 1.0, "ashby": 0.9}) == set())
        kq = [{"url": "https://w.example/1", "company_name": "W", "title": "Analyst", "ats": "workday"},
              {"url": "https://u.example/2", "company_name": "U", "title": "Analyst", "ats": "unknown"}]
        ok("demotion reorders", lines_for(kq, set(), set(), 10, None, rates)[0].startswith("U | ")
           and lines_for(kq, set(), set(), 10, None, {})[0].startswith("W | "))
        ok("the same url in both feeds goes once", len(lines_for(q[2:3] + q[2:3], set(), set(), 10)) == 1)
    bad = [n for n, g in ok_all if not g]
    for n, g in ok_all:
        print("  [%s] %s" % ("ok " if g else "BAD", n))
    print("SELF-TEST %s: %d of %d" % ("FAIL" if bad else "PASS", len(ok_all) - len(bad), len(ok_all)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["ingest", "show"])
    ap.add_argument("url", nargs="?")
    ap.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    ap.add_argument("--track", help="only rows for this track id (rows with no track pass)")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="print the lines in rank order, send nothing")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(self_test())
    if a.cmd == "ingest" and ledgecfg.stopped():
        print("STOPPED: %s exists, so nothing was ingested. Move the file away to start again." % ledgecfg.path("STOP"))
        return
    if a.limit < 1:
        print("CANNOT RUN: --limit must be 1 or more."); sys.exit(2)
    queue, qbad = load_queue()
    links, lbad = load_links()
    for b in lbad:
        print("LINKS.txt REFUSED %s" % b)
    if qbad:
        print("QUEUE.jsonl: %d line(s) could not be read and were skipped." % qbad)
    feed = links + queue
    if a.cmd == "show":
        hit = next((r for r in feed if r["url"] == a.url), None)
        if not hit:
            print("not in the feed (already screened, never queued, or a different spelling of the link)")
            sys.exit(1)
        print(json.dumps(hit, indent=1, ensure_ascii=False))
        return
    if a.cmd != "ingest":
        ap.print_help(); sys.exit(2)
    if not feed:
        print("Nothing queued. Run 07_OPS/ats_sweep.py ingest, or put links in %s (one per line)." % LINKS)
        return
    seen, applied = already_seen(LEDGE)
    rates = source_kill_rates(LEDGE)
    lines = lines_for(feed, seen, applied, a.limit, a.track, rates)
    if not lines:
        print("feed has %d postings (%d links, %d queued), none new for Ledge" % (len(feed), len(links), len(queue)))
        return
    if a.dry_run:
        demoted = sorted(demoted_sources(rates))
        print("DRY RUN: %d of %d would be sent. Demoted by kill rate, last %d days: %s"
              % (len(lines), len(feed), KILL_RATE_WINDOW_DAYS, ", ".join(demoted) or "none"))
        print("kill rates: " + (", ".join("%s %.0f%%" % (k, v * 100) for k, v in sorted(rates.items(), key=lambda x: -x[1])) or "none measured"))
        print("\n".join(lines))
        return
    r = subprocess.run([sys.executable, os.path.join(LEDGE, "07_OPS", "survivors.py"), "ingest"], input="\n".join(lines) + "\n",
                       text=True, capture_output=True, cwd=LEDGE)
    print(r.stdout.strip() or r.stderr.strip())
    print("sent %d of %d postings (%d links, %d queued) to today's survivors file, all UNSCREENED"
          % (len(lines), len(feed), len(links), len(queue)))
    sys.exit(r.returncode)   # 1: survivors.py rejected lines or the injection scan hit; read its output above


if __name__ == "__main__":
    main()
