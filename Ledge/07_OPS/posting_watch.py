#!/usr/bin/env python3
"""
POSTING WATCH. Is the job the owner applied to (or parked) still posted?

WHY THIS EXISTS
  A posting that has gone offline is the strongest silent "no" a company gives. Without this check
  the funnel only knows "no movement in N days" (stale), which cannot tell a slow recruiter from a
  closed role. Turned on and off by metrics.posting_watch in 00_ME/ledge.config.json.

WHAT IT CHECKS
  Every LEDGER.tsv row with outcome OPEN, and every PARKED.tsv row still PARKED (last row per company
  and role wins; a role already in the LEDGER was sent after all).

  Apply URL, in this order: LEDGER column 7 (board), the PARKED url column, then an ATS link in
  06_RESEARCH/companies/<Company>.md (only when that company has one open role). No URL is recorded
  as unknown, never guessed.

  Cheapest honest test first: the public ATS APIs (Ashby, Greenhouse, Lever, Personio XML,
  SmartRecruiters). Anything else gets one plain GET, judged by 07_OPS/live_check.classify (reused,
  not copied). A CAPTCHA, login or bot wall ends the check for that URL: unknown, never evaded.
  A private or local address is never fetched. Every "gone" needs a second method to agree.
  **UNKNOWN IS NOT LIVE.**

WHAT IT WRITES (inside LEDGE_HOME only)
  07_OPS/posting-watch.json   the current picture (rewritten each run)
  07_OPS/posting-watch.jsonl  one line per run (appended)
  It NEVER edits LEDGER.tsv or PARKED.tsv. Outcomes stay the owner's record. A row gone two checks in
  a row (on two different days) gets suggest = "posting gone, likely closed", a suggestion only.

USAGE
  python3 07_OPS/posting_watch.py            check and write
  python3 07_OPS/posting_watch.py --dry-run  check and print, write nothing
  python3 07_OPS/posting_watch.py --probe    read the record only, no network
  Tests: python3 -B 07_OPS/test_posting_watch.py
Exit 0 on a completed run (whatever it found), on a STOP file, or when the config turns it off.
Exit 2 on a setup fault or an unknown flag (an unknown flag never starts a real check).
"""
import ipaddress
import json
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ledgecfg  # noqa: E402
import live_check  # noqa: E402  the text rules live there, one copy only

LEDGER = ledgecfg.path("04_RECORD", "LEDGER.tsv")
PARKED = ledgecfg.path("04_RECORD", "PARKED.tsv")
COMPANIES = ledgecfg.path("06_RESEARCH", "companies")
OUT = ledgecfg.path("07_OPS", "posting-watch.json")
HIST = ledgecfg.path("07_OPS", "posting-watch.jsonl")

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
PACE = 1.0          # seconds between requests
TIMEOUT = 15
SUGGEST_AFTER = 2   # gone this many checks in a row
BLOCK_RE = re.compile(r"captcha|just a moment|access denied|enable javascript and cookies|attention required"
                      r"|verify you are (a )?human|are you a robot", re.I)
URL_RE = re.compile(r"(?:https?://)?((?:[a-z0-9-]+\.)+[a-z]{2,}/[^\s;,)\]\"'`]+)", re.I)
ATS_HOST = re.compile(r"ashbyhq\.com|greenhouse\.io|lever\.co|personio\.(de|com)|smartrecruiters\.com|join\.com"
                      r"|myworkdayjobs\.com|successfactors|workable\.com|recruitee\.com|factorial", re.I)
CALLS = []


def is_private_url(u, resolve=True):
    """True for anything that is not a public http(s) address: other schemes, localhost, private,
    loopback, link-local and reserved IPs, and (with resolve) a host name that resolves to one."""
    try:
        p = urlparse(u)
    except ValueError:
        return True
    if p.scheme not in ("http", "https") or not p.hostname:
        return True
    host = p.hostname.rstrip(".").lower()
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal", ".lan", ".home.arpa")):
        return True

    def bad_ip(s):
        try:
            ip = ipaddress.ip_address(s.split("%")[0])
        except ValueError:
            return None
        return not ip.is_global
    lit = bad_ip(host)
    if lit is not None:
        return lit
    if not resolve:
        return False
    try:
        infos = socket.getaddrinfo(host, None)
    except (socket.gaierror, UnicodeError, OSError):
        return False       # cannot resolve: the fetch itself will fail and report unknown
    return any(bad_ip(i[4][0]) for i in infos)


# ---------- reading Ledge's record ----------

def _rows(path):
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    return [(l.split("\t") + [""] * 12) for l in lines if l.strip() and not l.startswith("#")]


def first_url(text):
    for m in URL_RE.finditer(text or ""):
        u = m.group(1).rstrip(".")
        if "@" in u.split("/")[0]:
            continue
        return "https://" + u
    return ""


def company_file_url(company):
    if not company or "/" in company or "\\" in company or company.startswith("."):
        return ""
    f = Path(COMPANIES) / (company + ".md")
    if not f.is_file():
        return ""
    for m in re.finditer(r"https?://[^\s)>\"'`,]+", f.read_text(errors="ignore")):
        u = m.group(0).rstrip(".")
        if ATS_HOST.search(u) and re.search(r"/(jobs?|job|o|postings?)/|[0-9a-f]{8}-[0-9a-f]{4}|/\d{5,}", u):
            return re.sub(r"/(application|apply)/?$", "", u)
    return ""


def targets(ledger=LEDGER, parked=PARKED):
    out = []
    sent = set()
    open_count = {}
    for c in _rows(ledger):
        if c[3].strip().upper() == "OPEN":
            open_count[c[0].strip()] = open_count.get(c[0].strip(), 0) + 1
    for c in _rows(ledger):
        company, role, applied, outcome = c[0].strip(), c[1].strip(), c[2].strip(), c[3].strip().upper()
        sent.add((company.lower(), role.lower()))
        if outcome != "OPEN":
            continue
        url, src = first_url(c[6]), "LEDGER board column"
        if not url and open_count.get(company, 0) == 1:
            # the research file's link is only trusted when the company has one open role: with two,
            # it cannot be matched to this role
            url, src = company_file_url(company), "06_RESEARCH/companies/%s.md" % company
        out.append({"kind": "sent", "company": company, "role": role, "applied": applied,
                    "url": url, "url_source": src if url else ""})
    last = {}
    for c in _rows(parked):
        last[(c[0].strip().lower(), c[1].strip().lower())] = c
    for key, c in last.items():
        if c[5].strip().upper() != "PARKED" or key in sent:
            continue
        url = c[2].strip()
        out.append({"kind": "parked", "company": c[0].strip(), "role": c[1].strip(), "applied": c[4].strip(),
                    "url": url if url.startswith("http") else first_url(url), "url_source": "PARKED url column" if url else ""})
    return out


# ---------- the check ----------

class _NoRedirectToPrivate(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if is_private_url(newurl):
            raise urllib.error.URLError("refused a redirect to a private or non-http address")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _peer_checked(cls):
    """cls with a connect() that refuses a socket whose far end is not a public address, so a host name that
    answers public to the check and loopback to the connect (DNS rebinding) is never read."""
    class Checked(cls):
        def connect(self):
            super().connect()
            if getattr(self, "_tunnel_host", None) is None:     # through a proxy, the proxy is the far end
                try:
                    ip = ipaddress.ip_address(self.sock.getpeername()[0].split("%")[0])
                except (OSError, ValueError):
                    ip = None
                if ip is None or not ip.is_global:
                    self.sock.close()
                    raise OSError("refused: the address connected to is not a public one")
    return Checked


class _PeerHTTP(urllib.request.HTTPHandler):
    def do_open(self, http_class, req, **kw):
        return super().do_open(_peer_checked(http_class), req, **kw)


class _PeerHTTPS(urllib.request.HTTPSHandler):
    def do_open(self, http_class, req, **kw):
        return super().do_open(_peer_checked(http_class), req, **kw)


_OPENER = urllib.request.build_opener(_NoRedirectToPrivate, _PeerHTTP, _PeerHTTPS)


def http_get(url):
    """(status, final_url, text). Network errors come back as status 0."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, text/html;q=0.9, */*;q=0.5"})
    try:
        with _OPENER.open(req, timeout=TIMEOUT) as r:
            return r.status, r.geturl(), r.read(2_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        try:
            body = e.read(200_000).decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            body = ""
        return e.code, url, body
    except Exception as e:  # noqa: BLE001
        return 0, url, "%s: %s" % (type(e).__name__, e)


def ats_of(url):
    h = url.lower()
    for name in ("ashbyhq", "greenhouse", "lever", "personio", "smartrecruiters", "join.com", "myworkdayjobs",
                 "successfactors", "workable", "recruitee"):
        if name in h:
            return {"ashbyhq": "Ashby", "join.com": "JOIN", "myworkdayjobs": "Workday"}.get(name, name.capitalize())
    return "page"


ASHBY_Q = ("query ApiJobPosting($organizationHostedJobsPageName: String!, $jobPostingId: String!) { jobPosting("
           "organizationHostedJobsPageName: $organizationHostedJobsPageName, jobPostingId: $jobPostingId) { id isListed } }")


def ashby_posting(slug, jid, post=None):
    """True if Ashby still has the posting, False if it says none exists, None if it could not tell.
    The same public endpoint the jobs.ashbyhq.com page itself calls."""
    body = json.dumps({"operationName": "ApiJobPosting", "query": ASHBY_Q,
                       "variables": {"organizationHostedJobsPageName": slug, "jobPostingId": jid}}).encode()
    if post is None:
        time.sleep(PACE)
        req = urllib.request.Request("https://jobs.ashbyhq.com/api/non-user-graphql?op=ApiJobPosting", data=body,
                                     headers={"User-Agent": UA, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                txt = r.read(200_000).decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            return None
    else:
        txt = post(slug, jid)
    try:
        d = json.loads(txt)
    except ValueError:
        return None
    if not isinstance(d, dict) or "data" not in d or d.get("errors") or not isinstance(d["data"], dict):
        return None
    return d["data"].get("jobPosting") is not None


def _api(url):
    """(api_url, judge) for a public ATS API, or (None, None). judge(status, text) -> (status, reason) or None."""
    u = url.split("?")[0].rstrip("/")
    m = re.search(r"jobs\.ashbyhq\.com/([^/]+)/([0-9a-f-]{36})", u)
    if m:
        slug, jid = m.groups()

        def judge(st, txt):
            if st != 200:
                return None
            try:
                jobs = json.loads(txt).get("jobs") or []
            except (ValueError, AttributeError):
                return None
            ids = {j.get("id") for j in jobs} | {(j.get("jobUrl") or "").rstrip("/").split("/")[-1] for j in jobs}
            if jid in ids:
                return ("live", "on the Ashby job board API")
            # the board lists only listed jobs; ask Ashby about this posting itself before calling it gone
            v = ashby_posting(slug, jid)
            if v is None:
                return None
            return ("live", "unlisted but still open on Ashby") if v else \
                   ("gone", "Ashby says the posting no longer exists (not on %s's board of %d jobs either)" % (slug, len(jobs)))
        return "https://api.ashbyhq.com/posting-api/job-board/%s" % slug, judge
    m = re.search(r"(job-boards(?:\.eu)?|boards(?:\.eu)?)\.greenhouse\.io/(?:embed/job_app\?for=)?([^/&]+)/jobs/(\d+)", url)
    if m:
        eu = ".eu" if ".eu." in m.group(1) + "." else ""
        slug, jid = m.group(2), m.group(3)
        return ("https://boards-api%s.greenhouse.io/v1/boards/%s/jobs/%s" % (eu, slug, jid),
                lambda st, txt: ("live", "Greenhouse API has the job") if st == 200 else
                ("gone", "Greenhouse API answers %d for the job" % st) if st == 404 else None)
    m = re.search(r"jobs(\.eu)?\.lever\.co/([^/]+)/([0-9a-f-]{36})", u)
    if m:
        eu, slug, jid = m.group(1) or "", m.group(2), m.group(3)
        return ("https://api%s.lever.co/v0/postings/%s/%s" % (eu, slug, jid),
                lambda st, txt: ("live", "Lever API has the posting") if st == 200 else
                ("gone", "Lever API answers %d for the posting" % st) if st == 404 else None)
    m = re.search(r"([a-z0-9-]+)\.jobs\.personio\.(de|com)/job/(\d+)", u)
    if m:
        sub, tld, jid = m.groups()

        def judge(st, txt):
            if st != 200 or "<position" not in txt and "<workzag-jobs" not in txt:
                return None
            return ("live", "in the Personio XML feed") if re.search(r"<id>\s*%s\s*</id>" % jid, txt) else \
                   ("gone", "not in %s's Personio XML feed" % sub)
        return "https://%s.jobs.personio.%s/xml" % (sub, tld), judge
    m = re.search(r"(?:jobs|careers)\.smartrecruiters\.com/([^/]+)/(\d+)", u)
    if m:
        co, jid = m.groups()

        def judge(st, txt):
            if st == 404:
                return ("gone", "SmartRecruiters API answers 404")
            if st == 200:
                try:
                    active = json.loads(txt).get("active", True)
                except (ValueError, AttributeError):
                    return None
                return ("live", "SmartRecruiters API: active") if active else ("gone", "SmartRecruiters API: not active")
            return None
        return "https://api.smartrecruiters.com/v1/companies/%s/postings/%s" % (co, jid), judge
    return None, None


def confirm_gone(url, fetch=http_get):
    """(True, how) only when the posting page itself shows the job is gone."""
    time.sleep(PACE if fetch is http_get else 0)
    st, final, txt = fetch(url)
    if st in (404, 410):
        return True, "the page answers HTTP %d" % st
    if "greenhouse.io" in url and "error=true" in final:
        return True, "Greenhouse sends the job link back to the board with error=true"
    jid = re.findall(r"[0-9a-f-]{36}|\d{5,}", url)
    if st == 200 and jid and jid[-1] not in final:
        return True, "the job link redirects to %s, without the job id" % final[:80]
    if st == 200 and live_check.DEAD_RE.search(live_check.strip_tags(txt)):
        return True, "the page says %r" % live_check.DEAD_RE.search(live_check.strip_tags(txt)).group(0)
    return False, "page HTTP %s, no death notice, no redirect" % (st or "none")


def check(url, fetch=http_get):
    """(status, reason, ats) for one URL. status is live | gone | unknown."""
    if not url:
        return "unknown", "no apply URL on record", ""
    if is_private_url(url, resolve=fetch is http_get):
        return "unknown", "refused: private or non-http address", ""
    ats = ats_of(url)
    api, judge = _api(url)
    if api:
        st, _, txt = fetch(api)
        v = judge(st, txt)
        if v and v[0] == "gone" and "Ashby" not in v[1]:
            # every gone needs a second method. Ashby already has one (board, then Ashby's own posting
            # endpoint). The others: read the posting page itself.
            ok, how = confirm_gone(url, fetch)
            return ("gone", v[1] + "; confirmed: " + how, ats) if ok else \
                   ("unknown", v[1] + ", but the page does not confirm it (" + how + ")", ats)
        if v:
            return v[0], v[1], ats
        api_note = "%s API answered %s, so the page was read: " % (ats, st or "nothing")
        time.sleep(PACE if fetch is http_get else 0)
    else:
        api_note = ""
    st, final, txt = fetch(url)
    if st == 0:
        return "unknown", "could not connect (%s)" % txt[:80], ats
    if BLOCK_RE.search(txt[:20000]) and st in (200, 403, 429, 503):
        return "unknown", "bot or login wall (HTTP %d); not evaded" % st, ats
    if st in (401, 403, 429):
        return "unknown", "HTTP %d, the site refused an anonymous check" % st, ats
    if "greenhouse.io" in url and "error=true" in final:
        return "gone", "Greenhouse sends the job link back to the board with error=true", ats
    verdict, why = live_check.classify(txt, st)
    why = api_note + why
    if verdict == "DEAD":
        return "gone", why, ats
    if verdict == "LIVE":
        return "live", why, ats
    if verdict == "ACCOUNT":
        return "unknown", "account wall: " + why, ats
    return "unknown", why, ats


# ---------- one run ----------

def _days(d, today):
    try:
        return (today - date.fromisoformat(d[:10])).days
    except (ValueError, TypeError):
        return None


def key_of(r):
    return "%s|%s|%s" % (r["company"], r["role"], r["applied"])


def run(fetch=http_get, now=None, previous=None, pace=PACE, ledger=LEDGER, parked=PARKED):
    now = now or datetime.now()
    today = now.date()
    prev = {key_of(r): r for r in (previous or {}).get("rows", []) if isinstance(r, dict) and "company" in r}
    rows, seen_url = [], {}
    for i, t in enumerate(targets(ledger, parked)):
        if t["url"] in seen_url:  # the same posting twice: one fetch
            status, reason, ats = seen_url[t["url"]]
        else:
            if i and t["url"] and pace:
                time.sleep(pace)
            status, reason, ats = check(t["url"], fetch)
            if t["url"]:
                seen_url[t["url"]] = (status, reason, ats)
        p = prev.get(key_of(t), {})
        # "two checks in a row" means two different days; a same-day rerun does not count twice
        same_day = (p.get("checked") or "")[:10] == now.strftime("%Y-%m-%d")
        gone_runs = (p.get("gone_runs", 0) + (0 if same_day and p.get("status") == "gone" else 1)) if status == "gone" else 0
        row = dict(t, ats=ats, status=status, reason=reason, checked=now.strftime("%Y-%m-%d %H:%M"),
                   since=(p.get("since") if p.get("status") == "gone" and p.get("since") else now.strftime("%Y-%m-%d"))
                   if status == "gone" else "",
                   gone_runs=gone_runs, days_waiting=_days(t["applied"], today))
        if gone_runs >= SUGGEST_AFTER:
            row["suggest"] = "posting gone, likely closed"
        rows.append(row)
    counts = {s: sum(r["status"] == s for r in rows) for s in ("live", "gone", "unknown")}
    return {"generated": now.strftime("%Y-%m-%d %H:%M"), "counts": counts, "rows": rows,
            "note": "Suggestions only. LEDGER.tsv and PARKED.tsv are never edited by this check. UNKNOWN IS NOT LIVE."}


def main(argv):
    unknown = [a for a in argv if a not in ("--probe", "--dry-run")]
    if unknown:
        print("usage: posting_watch.py [--dry-run] [--probe]   (unknown: %s; nothing was checked)" % " ".join(unknown))
        return 2
    if "--probe" in argv:  # reads the record only, no network: proves a scheduled job can read the folder
        print("probe ok: %d targets readable from %s" % (len(targets()), LEDGER))
        return 0
    if ledgecfg.stopped():
        print("STOPPED: %s exists, so nothing was checked. Move the file away to start again." % ledgecfg.path("STOP"))
        return 0
    try:
        cfg = ledgecfg.config()
    except (OSError, ValueError) as e:
        print("SETUP FAULT: %s" % e)
        return 2
    if (cfg.get("metrics") or {}).get("posting_watch") is False:
        print("OFF: metrics.posting_watch is false in your config, so nothing was checked.")
        return 0
    dry = "--dry-run" in argv
    if not LEDGER.exists():
        print("SETUP FAULT: %s not found" % LEDGER)
        return 2
    try:
        previous = json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        previous = None
    res = run(previous=previous)
    for r in res["rows"]:
        print("%-7s %-8s %-28s %s" % (r["status"], r["kind"], r["company"][:28], r["reason"][:90]))
    print("counts:", res["counts"])
    if dry:
        return 0
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(OUT)
    with HIST.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"generated": res["generated"], "counts": res["counts"],
                            "gone": [key_of(r) for r in res["rows"] if r["status"] == "gone"]}, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
