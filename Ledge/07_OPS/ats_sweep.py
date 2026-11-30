#!/usr/bin/env python3
"""
ATS SLUG SWEEP. Pull live postings from the public JSON APIs of Ashby, Greenhouse and Lever job
boards into today's survivors file, UNSCREENED.

Why this exists: the route that most reliably gives postings you can actually open and apply to is
a live sweep of company job boards by slug. One permalink per job, no account, no login, no
scraping of a search page. This script makes that sweep a stage of the daily hunt instead of
something done by hand.

  python3 07_OPS/ats_sweep.py ingest            # fetch, filter, send to survivors.py ingest
  python3 07_OPS/ats_sweep.py ingest --dry-run  # fetch and print the lines, send nothing, write nothing
  python3 07_OPS/ats_sweep.py list              # the boards and when each was last swept
  python3 07_OPS/ats_sweep.py --self-test       # offline, fake fetcher, proves filters, caps and order

Board lists (both in 06_RESEARCH):
  boards/ATS-SLUGS.tsv               your own boards (ats, slug, company, added, note). Always swept.
  worldwide/ATS-SLUGS-WORLDWIDE.tsv  public boards by country (ats, slug, company, cc, verified_on).
                                     Swept only when its cc is a country in one of your tracks.

Filters come from YOUR config (00_ME/ledge.config.json), never from this file:
  title words    goals.target_roles[].title, goals.reach_roles.examples, tracks[].role_families and
                 the track kind (internship, working-student, part-time). A title that shares a word
                 with them passes. No words configured: every title passes and the hunt screens all.
  title_exclude  optional list sweep.title_exclude, for example ["senior", "principal"]. A title with
                 one of these words is dropped. Empty by default: nothing is dropped for seniority.
  location       the countries and cities of your tracks, their regions (Europe, APAC, Americas)
                 and any remote or worldwide posting pass. A location that names another
                 country or region is dropped; a bare city the sweep cannot place is kept for
                 the hunt to screen. No countries configured: every location passes.
  age            sweep.posted_max_days, default 30.

The sweep harvests and does not judge (survivors.py rule): a loose filter only, every line lands
UNSCREENED and the hunt screens it. Every posting that passes the filter is also appended to
06_RESEARCH/postings/QUEUE.jsonl, so the ones over the per-run cap are not lost: queue_ingest.py
picks them up on a later run. Run log: 07_OPS/ats_sweep_log.jsonl, used to sweep the boards
least recently swept first.

The kill switch: when the file STOP exists in the Ledge folder, nothing is fetched (exit 0).

EXIT CODES
  0  done (or dry run, or stopped by STOP)
  1  survivors.py rejected lines or its injection scan hit, or more than half the boards errored. A finding.
  2  cannot run (no slug file, broken config). A setup fault, NEVER a finding.
"""
import argparse, datetime, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

LEDGE = str(ledgecfg.home())
SLUGS = str(ledgecfg.path("06_RESEARCH", "boards", "ATS-SLUGS.tsv"))
SLUGS_WORLD = str(ledgecfg.path("06_RESEARCH", "worldwide", "ATS-SLUGS-WORLDWIDE.tsv"))
SLUGS_GERMANY = str(ledgecfg.path("06_RESEARCH", "worldwide", "ATS-SLUGS-GERMANY.tsv"))  # optional, same format
QUEUE = str(ledgecfg.path("06_RESEARCH", "postings", "QUEUE.jsonl"))
RUNLOG = str(ledgecfg.path("07_OPS", "ats_sweep_log.jsonl"))

# Caps. Named here so a runaway is impossible by construction, not by discipline.
MAX_BOARDS_PER_RUN = 60      # boards fetched in one run; the rest wait, least recently swept first
MAX_LINES_PER_RUN = 40       # postings sent to survivors.py in one run
MAX_RUN_SECONDS = 120        # wall clock for all fetches together
FETCH_TIMEOUT_S = 8          # one board
POSTED_MAX_DAYS = 30         # default; config sweep.posted_max_days wins
UA = "Mozilla/5.0 (Macintosh) Ledge-ats-sweep/1.0 (reads public job-board JSON)"

APIS = {
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=false",
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs",
    "lever": "https://api.lever.co/v0/postings/{slug}?mode=json",
    "personio": "https://{slug}.jobs.personio.de/xml",
    "smartrecruiters": "https://api.smartrecruiters.com/v1/companies/{slug}/postings",
    "workable": "https://apply.workable.com/api/v1/widget/accounts/{slug}",
    "recruitee": "https://{slug}.recruitee.com/api/offers/",
    "dvinci": "https://{slug}.dvinci-hr.com/jobPublication/list.json",   # d.vinci, common in Germany; robots.txt allows it
}
# A slug goes into a URL, for two feeds into the host name, so it must be a plain name.
SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$")
CAREERS = str(ledgecfg.path("06_RESEARCH", "boards", "CAREERS-PAGES.tsv"))
GERMANY_COMPANIES = str(ledgecfg.path("06_RESEARCH", "germany", "GERMANY-COMPANIES.tsv"))
ROTATION = str(ledgecfg.path("06_RESEARCH", "germany", "CAREERS-ROTATION.tsv"))   # url, last_checked; written by careers-checked
CAREERS_PER_RUN = 15
CAREERS_RECHECK_DAYS = 3

# Germany: the Bundesagentur fuer Arbeit job search. A public endpoint with a published client id, documented by
# github.com/bundesAPI/jobsuche-api (not an official BA product, so it can change). Used only when a track has
# country DE and sweep.arbeitsagentur is not false. Polite by construction: few queries, a pause between calls.
BA_URL = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs"
BA_HEADERS = {"X-API-Key": "jobboerse-jobsuche"}
BA_DETAIL = "https://www.arbeitsagentur.de/jobsuche/jobdetail/{refnr}"
MAX_BA_QUERIES = 12          # title x city searches in one run
BA_PAGE_SIZE = 50
BA_PAUSE_S = 1.0             # between two BA calls

# Country names a posting's location line uses, by ISO 3166-1 code. The code itself also matches.
COUNTRY_WORDS = {
    "AE": ["united arab emirates", "uae", "dubai", "abu dhabi"], "AR": ["argentina"], "AT": ["austria", "osterreich"],
    "AU": ["australia"], "BE": ["belgium", "belgique", "belgie"], "BG": ["bulgaria"], "BR": ["brazil", "brasil"],
    "CA": ["canada"], "CH": ["switzerland", "schweiz", "suisse"], "CL": ["chile"], "CN": ["china"],
    "CO": ["colombia"], "CY": ["cyprus"], "CZ": ["czech republic", "czechia"], "DE": ["germany", "deutschland"],
    "DK": ["denmark", "danmark"], "EE": ["estonia"], "EG": ["egypt"], "ES": ["spain", "espana"],
    "FI": ["finland", "suomi"], "FR": ["france"], "GB": ["united kingdom", "uk", "great britain", "england",
    "scotland", "wales", "northern ireland"], "GR": ["greece"], "HK": ["hong kong"], "HR": ["croatia"],
    "HU": ["hungary"], "ID": ["indonesia"], "IE": ["ireland"], "IL": ["israel"], "IN": ["india"],
    "IS": ["iceland"], "IT": ["italy", "italia"], "JP": ["japan"], "KE": ["kenya"], "KR": ["south korea", "korea"],
    "LT": ["lithuania"], "LU": ["luxembourg"], "LV": ["latvia"], "MA": ["morocco"], "MT": ["malta"],
    "MX": ["mexico"], "MY": ["malaysia"], "NG": ["nigeria"], "NL": ["netherlands", "nederland", "holland"],
    "NO": ["norway", "norge"], "NZ": ["new zealand"], "PE": ["peru"], "PH": ["philippines"], "PK": ["pakistan"],
    "PL": ["poland", "polska"], "PT": ["portugal"], "QA": ["qatar"], "RO": ["romania"], "RS": ["serbia"],
    "SA": ["saudi arabia"], "SE": ["sweden", "sverige"], "SG": ["singapore"], "SI": ["slovenia"],
    "SK": ["slovakia"], "TH": ["thailand"], "TR": ["turkey", "turkiye"], "TW": ["taiwan"], "UA": ["ukraine"],
    "US": ["united states", "usa", "u.s.", "america"], "VN": ["vietnam", "viet nam"], "ZA": ["south africa"],
}
EUROPE = {"AT", "BE", "BG", "CH", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GB", "GR", "HR", "HU", "IE",
          "IS", "IT", "LT", "LU", "LV", "MT", "NL", "NO", "PL", "PT", "RO", "RS", "SE", "SI", "SK", "UA"}
APAC = {"AU", "CN", "HK", "ID", "IN", "JP", "KR", "MY", "NZ", "PH", "PK", "SG", "TH", "TW", "VN"}
AMERICAS = {"AR", "BR", "CA", "CL", "CO", "MX", "PE", "US"}
MENA = {"AE", "EG", "IL", "MA", "QA", "SA", "TR"}
REGION_WORDS = [(EUROPE, ["europe", "emea", "eu", "european union", "eea"]),
                (APAC, ["apac", "asia", "asia pacific", "asia-pacific", "oceania", "anz"]),
                (AMERICAS, ["americas", "north america", "latam", "latin america", "south america", "amer"]),
                (MENA, ["mena", "middle east", "emea", "gcc"])]
ANYWHERE = ["remote", "anywhere", "distributed", "worldwide", "global", "work from home", "wfh"]
KIND_WORDS = {"internship": ["intern", "internship", "trainee", "placement"],
              "working-student": ["working student", "student"],
              "part-time": ["part time", "part-time"], "freelance": ["freelance", "contract", "contractor"]}
STOP_WORDS = {"and", "the", "for", "with", "of", "in", "at", "to", "a", "an", "or", "any", "role", "roles", "job",
              "jobs", "work", "team", "level", "entry", "junior", "senior", "mid"}


def _norm(s):
    return " ".join(re.sub(r"[^\w.+#-]+", " ", (s or "").casefold()).split())


def _has_phrase(text, phrase):
    return re.search(r"(?<![\w])%s(?![\w])" % re.escape(phrase), text) is not None


class Filters:
    """The loose gate, built from the owner's config. Pure; the self-test builds it from a dict."""

    def __init__(self, cfg):
        goals = cfg.get("goals") or {}
        tracks = [t for t in (cfg.get("tracks") or []) if isinstance(t, dict)]
        sweep_cfg = cfg.get("sweep") or {}
        phrases = [r.get("title", "") for r in (goals.get("target_roles") or []) if isinstance(r, dict)]
        phrases += list((goals.get("reach_roles") or {}).get("examples") or [])
        for t in tracks:
            phrases += list(t.get("role_families") or [])
            phrases += KIND_WORDS.get(t.get("kind", ""), [])
        words = set()
        for p in phrases:
            for w in _norm(p).split():
                if len(w) >= 2 and w not in STOP_WORDS:
                    words.add(w)
        self.title_words = sorted(words)
        self.title_phrases = sorted({_norm(p) for p in phrases if _norm(p)})
        self.exclude = sorted({_norm(x) for x in (sweep_cfg.get("title_exclude") or []) if _norm(x)})
        try:
            self.max_days = int(sweep_cfg.get("posted_max_days") or POSTED_MAX_DAYS)
        except (TypeError, ValueError):
            self.max_days = POSTED_MAX_DAYS
        self.countries = {}
        for t in tracks:
            for cc in t.get("countries") or []:
                cc = ledgecfg.CC_ALIASES.get(str(cc).upper(), str(cc).upper())
                self.countries.setdefault(cc, t.get("id", ""))
        place = {}
        for cc, tid in self.countries.items():
            for w in COUNTRY_WORDS.get(cc, []) + [cc.lower()]:
                place.setdefault(w, tid)
            if cc == "GB":
                place.setdefault("uk", tid)
            for members, rwords in REGION_WORDS:
                if cc in members:
                    for w in rwords:
                        place.setdefault(w, tid)
        for t in tracks:
            for city in t.get("cities") or []:
                if _norm(city):
                    place.setdefault(_norm(city), t.get("id", ""))
        self.place = place
        self.first_track = tracks[0].get("id", "") if tracks else ""

    def title_score(self, title):
        """0 = no match. With no words configured every title scores 1."""
        t = _norm(title)
        if not self.title_words:
            return 1
        score = sum(2 for p in self.title_phrases if " " in p and _has_phrase(t, p))
        score += sum(1 for w in self.title_words if _has_phrase(t, w))
        return score

    def track_for(self, location, remote):
        """(passes, track id)."""
        if not self.place:
            return True, self.first_track
        loc = _norm(location)
        for w, tid in self.place.items():
            if len(w) == 2 and w.isalpha():
                # a bare country code only counts written as a separate token in the original case
                if re.search(r"(?<![A-Za-z])%s(?![A-Za-z])" % w.upper(), location or ""):
                    return True, tid
                continue
            if _has_phrase(loc, w):
                return True, tid
        if remote or any(_has_phrase(loc, w) for w in ANYWHERE):
            return True, self.first_track
        # Drop only a location that names another country or region. A bare city the sweep cannot
        # place ("Utrecht") is kept for the hunt to screen: a wrong drop is invisible, a wrong keep is not.
        for cc, words in COUNTRY_WORDS.items():
            if cc in self.countries:
                continue
            if any(_has_phrase(loc, w) for w in words) or re.search(r"(?<![A-Za-z])%s(?![A-Za-z])" % cc, location or ""):
                return False, ""
        for members, rwords in REGION_WORDS:
            if not (members & set(self.countries)) and any(_has_phrase(loc, w) for w in rwords):
                return False, ""
        return True, self.first_track

    def keep(self, p):
        """(True, '', score, track) or (False, reason, 0, '')."""
        title = p["role"] or ""
        t = _norm(title)
        if any(_has_phrase(t, x) for x in self.exclude):
            return False, "title has a word from sweep.title_exclude", 0, ""
        score = self.title_score(title)
        if not score:
            return False, "title shares no word with your roles", 0, ""
        ok, track = self.track_for(p["location"], p["remote"])
        if not ok:
            return False, "location outside your track countries and not remote", 0, ""
        d = _days_ago(p["posted"])
        if d is not None and d > self.max_days:
            return False, "posted more than %d days ago" % self.max_days, 0, ""
        if not str(p["url"]).startswith("https://"):
            return False, "no https permalink", 0, ""
        return True, "", score, track


def fetch(url, timeout=FETCH_TIMEOUT_S):
    headers = {"User-Agent": UA, "Accept": "application/json"}
    if url.startswith(BA_URL):
        headers.update(BA_HEADERS)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read(5_000_000).decode("utf-8", "replace")
    return body if ".jobs.personio." in url else json.loads(body)


def load_slugs(path, world=False):
    """Rows of a slug file, or None when the file is missing. world=True reads the cc column (4th)."""
    if not os.path.exists(path):
        return None
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            parts = [x.strip() for x in line.rstrip("\n").split("\t")]
            if len(parts) < 3 or parts[0] not in APIS or not SLUG_RE.match(parts[1]):
                continue
            cc = set()
            if world and len(parts) > 3:
                cc = {ledgecfg.CC_ALIASES.get(x.upper(), x.upper()) for x in re.split(r"[,\s/]+", parts[3]) if x}
            rows.append({"ats": parts[0], "slug": parts[1], "company": parts[2], "cc": cc})
    return rows


def all_slugs(track_countries):
    """Your own boards, plus worldwide boards whose cc is in a track country, deduplicated by ats and slug."""
    rows = load_slugs(SLUGS)
    world = load_slugs(SLUGS_WORLD, world=True)
    germany = load_slugs(SLUGS_GERMANY, world=True)
    if germany:
        world = (world or []) + germany
    if rows is None and world is None:
        return None
    rows = rows or []
    have = {(r["ats"], r["slug"].casefold()) for r in rows}
    for r in world or []:
        if (r["ats"], r["slug"].casefold()) in have:
            continue
        if track_countries and not (r["cc"] & set(track_countries)):
            continue
        have.add((r["ats"], r["slug"].casefold()))
        rows.append(r)
    return rows


def last_swept(path=RUNLOG):
    """{(ats, slug): iso ts of the last run that fetched it}."""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            for b in r.get("boards", []):
                out[(b.get("ats"), b.get("slug"))] = r.get("ts", "")
    return out


def pick_boards(rows, swept, cap=MAX_BOARDS_PER_RUN):
    """Least recently swept first, never swept before everything, stable inside a tie, capped."""
    ordered = sorted(enumerate(rows), key=lambda ir: (swept.get((ir[1]["ats"], ir[1]["slug"]), ""), ir[0]))
    return [r for _, r in ordered][:cap]


def _days_ago(iso):
    if not iso:
        return None
    try:
        if isinstance(iso, (int, float)):
            d = datetime.datetime.fromtimestamp(iso / 1000 if iso > 1e11 else iso)
        else:
            d = datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00")).replace(tzinfo=None)
        return (datetime.datetime.now() - d).days
    except (ValueError, TypeError, OSError):
        return None


def _hours(s, title=""):
    """The title wins over the ATS field: Ashby can mark an intern FullTime."""
    t = (title or "").lower()
    if "intern" in t or "trainee" in t:
        return "internship"
    if "working student" in t or "part time" in t or "part-time" in t:
        return "part time"
    s = (s or "").lower()
    if "intern" in s:
        return "internship"
    if "part" in s:
        return "part time"
    if "contract" in s or "freelance" in s:
        return "contract"
    if "full" in s:
        return "full time"
    return "unknown"


def parse(ats, company, payload, slug=""):
    """Normalise one board's JSON into dicts: company, role, url, posted (YYYY-MM-DD or ''), location, hours, remote."""
    out = []
    if ats == "ashby":
        for j in (payload or {}).get("jobs", []) or []:
            locs = [j.get("location") or ""] + [x.get("location", "") for x in j.get("secondaryLocations", []) or []]
            out.append({"company": company, "role": j.get("title", ""), "url": j.get("jobUrl") or j.get("applyUrl") or "",
                        "posted": (j.get("publishedAt") or "")[:10], "location": ", ".join(x for x in locs if x),
                        "hours": _hours(j.get("employmentType"), j.get("title")), "remote": bool(j.get("isRemote"))})
    elif ats == "greenhouse":
        for j in (payload or {}).get("jobs", []) or []:
            out.append({"company": company, "role": j.get("title", ""), "url": j.get("absolute_url", ""),
                        "posted": (j.get("first_published") or j.get("updated_at") or "")[:10],
                        "location": ((j.get("location") or {}).get("name") or ""), "hours": _hours("", j.get("title")),
                        "remote": False})
    elif ats == "lever":
        for j in payload or []:
            cat = j.get("categories") or {}
            created = j.get("createdAt")
            posted = ""
            if isinstance(created, (int, float)):
                posted = datetime.datetime.fromtimestamp(created / 1000).date().isoformat()
            out.append({"company": company, "role": j.get("text", ""), "url": j.get("hostedUrl") or j.get("applyUrl") or "",
                        "posted": posted, "location": cat.get("location") or "",
                        "hours": _hours(cat.get("commitment"), j.get("text")),
                        "remote": (j.get("workplaceType") or "").lower() == "remote"})
    elif ats == "arbeitsagentur":
        for j in (payload or {}).get("ergebnisliste", []) or []:
            ref = (j.get("referenznummer") or j.get("refnr") or "").strip()
            if not re.fullmatch(r"[A-Za-z0-9-]{3,40}", ref):
                continue
            places = [((x or {}).get("adresse") or {}).get("ort", "") for x in j.get("stellenlokationen") or []]
            kind = (j.get("stellenangebotsart") or "").upper()
            hours = "internship" if "PRAKTIKUM" in kind or "TRAINEE" in kind else (
                "full time" if j.get("arbeitszeitVollzeit") else ("part time" if j.get("arbeitszeitTeilzeit") else ""))
            out.append({"company": j.get("firma") or company, "role": j.get("stellenangebotsTitel") or j.get("titel") or "",
                        "url": BA_DETAIL.format(refnr=ref), "posted": (j.get("datumErsteVeroeffentlichung") or "")[:10],
                        "location": ", ".join([x for x in places if x] + ["Germany"]),
                        "hours": _hours(hours, j.get("stellenangebotsTitel")), "remote": False})
    elif ats == "personio":
        import xml.etree.ElementTree as ET
        root = ET.fromstring(payload) if isinstance(payload, str) and "<!ENTITY" not in payload else None
        for j in (root.findall("position") if root is not None else []):
            pid = (j.findtext("id") or "").strip()
            offices = [o.text or "" for o in j.findall("office")] + [o.text or "" for o in j.findall("additionalOffices/office")]
            out.append({"company": company, "role": (j.findtext("name") or "").strip(),
                        "url": "https://%s.jobs.personio.de/job/%s" % (slug, pid) if pid.isdigit() else "",
                        "posted": (j.findtext("createdAt") or "")[:10], "location": ", ".join(x for x in offices if x),
                        "hours": _hours(j.findtext("schedule") or j.findtext("employmentType"), j.findtext("name")),
                        "remote": "remote" in " ".join(offices).lower()})
    elif ats == "smartrecruiters":
        for j in (payload or {}).get("content", []) or []:
            loc = j.get("location") or {}
            out.append({"company": company, "role": j.get("name", ""),
                        "url": "https://jobs.smartrecruiters.com/%s/%s" % (slug, j.get("id")) if j.get("id") else "",
                        "posted": (j.get("releasedDate") or "")[:10],
                        "location": loc.get("fullLocation") or ", ".join(x for x in [loc.get("city"), (loc.get("country") or "").upper()] if x),
                        "hours": _hours((j.get("typeOfEmployment") or {}).get("label"), j.get("name")),
                        "remote": bool(loc.get("remote"))})
    elif ats == "workable":
        for j in (payload or {}).get("jobs", []) or []:
            out.append({"company": company, "role": j.get("title", ""), "url": j.get("url") or j.get("shortlink") or "",
                        "posted": (j.get("published_on") or j.get("created_at") or "")[:10],
                        "location": ", ".join(x for x in [j.get("city"), j.get("country")] if x),
                        "hours": _hours(j.get("employment_type"), j.get("title")), "remote": bool(j.get("telecommuting"))})
    elif ats == "recruitee":
        for j in (payload or {}).get("offers", []) or []:
            out.append({"company": company, "role": j.get("title", ""), "url": j.get("careers_url") or "",
                        "posted": (j.get("published_at") or j.get("created_at") or "")[:10],
                        "location": j.get("location") or ", ".join(x for x in [j.get("city"), j.get("country")] if x),
                        "hours": _hours(j.get("employment_type_code"), j.get("title")), "remote": bool(j.get("remote"))})
    elif ats == "dvinci":
        for j in payload if isinstance(payload, list) else []:
            op = j.get("jobOpening") or {}
            url = j.get("jobPublicationURL") or ""
            if not url.startswith("https://"):
                continue
            times = " ".join((x or {}).get("name", "") for x in op.get("workingTimes") or [])
            groups = " ".join((x or {}).get("name", "") for x in op.get("targetGroups") or [])
            loc = op.get("location") or ""
            out.append({"company": company, "role": (j.get("position") or op.get("name") or "").strip(), "url": url,
                        "posted": (j.get("startDate") or op.get("createdDate") or "")[:10],
                        "location": ", ".join(x for x in [loc, "Germany"] if x),
                        "hours": _hours(groups if "intern" in groups.lower() or "praktik" in groups.lower() else times, j.get("position")),
                        "remote": "remote" in loc.lower(), "language": (j.get("language") or "")[:5]})
    return out


def ba_boards(filters, cfg):
    """Pseudo-boards for the Arbeitsagentur sweep: one per (title, city) search, capped. [] when no track is in DE
    or the owner set sweep.arbeitsagentur to false."""
    if "DE" not in filters.countries or (cfg.get("sweep") or {}).get("arbeitsagentur") is False:
        return []
    tracks = [t for t in (cfg.get("tracks") or []) if isinstance(t, dict)
              and "DE" in {ledgecfg.CC_ALIASES.get(str(c).upper(), str(c).upper()) for c in t.get("countries") or []}]
    titles = [r.get("title", "") for r in ((cfg.get("goals") or {}).get("target_roles") or []) if isinstance(r, dict)]
    for t in tracks:
        titles += list(t.get("role_families") or [])
    titles = [x for i, x in enumerate(titles) if x and x.strip() and x not in titles[:i]] or [""]
    out = []
    for t in tracks or [{}]:
        kind = t.get("kind", "")
        art = "34" if kind == "internship" else "1"
        cities = [c for c in (t.get("cities") or []) if str(c).strip()] or [""]
        for title in titles:
            for city in cities:
                q = {"angebotsart": art, "page": "1", "size": str(BA_PAGE_SIZE), "pav": "false",
                     "veroeffentlichtseit": str(max(0, min(filters.max_days, 100)))}
                if title:
                    q["was"] = title
                if city:
                    q["wo"], q["umkreis"] = city, "25"
                if kind in ("part-time", "working-student"):
                    q["arbeitszeit"] = "tz"
                label = "%s @ %s" % (title or "any title", city or "Germany")
                b = {"ats": "arbeitsagentur", "slug": label, "company": "", "url": BA_URL + "?" + urllib.parse.urlencode(q)}
                if b["url"] not in {x["url"] for x in out}:
                    out.append(b)
    return out[:MAX_BA_QUERIES]


def already_seen(ledge=LEDGE):
    import queue_ingest
    return queue_ingest.already_seen(ledge)


def clean(s):
    return " ".join((s or "").replace("|", "/").split())


def to_line(p, ats):
    # company | role | url | posted | body_language | language_sentence | ats | account_required | hours
    return " | ".join([clean(p["company"]), clean(p["role"]), p["url"].strip(), p["posted"] or "unknown",
                       "unknown", "not quoted", ats, "unknown" if ats == "arbeitsagentur" else "no", p["hours"]])


def to_queue_row(p, ats, track, today):
    return {"url": p["url"].strip(), "company_name": clean(p["company"]), "title": clean(p["role"]),
            "posted_on": p["posted"] or "", "location": clean(p["location"]), "ats": ats,
            "account_required": "unknown" if ats == "arbeitsagentur" else "no", "employment_type": p["hours"], "track_hint": track,
            "source": "arbeitsagentur" if ats == "arbeitsagentur" else "ats_sweep", "first_seen": today}


def sweep(boards, seen_urls, applied, filters, fetcher=fetch, line_cap=MAX_LINES_PER_RUN, clock=time.monotonic,
          budget_s=MAX_RUN_SECONDS, pause=time.sleep):
    """Fetch each board, filter, dedupe, rank by title score. Returns (lines, queue_rows, report).
    queue_rows holds every posting that passed, the over-cap ones included. Pure apart from fetcher and clock."""
    t0 = clock()
    today = datetime.date.today().isoformat()
    cands = []
    report = {"boards": [], "jobs_seen": 0, "kept": 0, "dropped": {}, "errors": 0, "timed_out": False}
    ba_calls = [0]

    def drop(why):
        report["dropped"][why] = report["dropped"].get(why, 0) + 1
    for b in boards:
        if clock() - t0 > budget_s:
            report["timed_out"] = True
            break
        entry = {"ats": b["ats"], "slug": b["slug"], "jobs": 0, "kept": 0, "error": ""}
        try:
            if b["ats"] == "arbeitsagentur":
                if ba_calls[0]:
                    pause(BA_PAUSE_S)
                ba_calls[0] += 1
                payload = fetcher(b["url"])
            else:
                payload = fetcher(APIS[b["ats"]].format(slug=b["slug"]))
            posts = parse(b["ats"], b["company"], payload, b["slug"])
        except Exception as e:      # noqa: BLE001  one dead board must never end the sweep
            entry["error"] = "%s: %s" % (type(e).__name__, str(e)[:80])
            report["errors"] += 1
            report["boards"].append(entry)
            continue
        entry["jobs"] = len(posts)
        report["jobs_seen"] += len(posts)
        for p in posts:
            ok, why, score, track = filters.keep(p)
            if not ok:
                drop(why)
                continue
            if p["url"] in seen_urls:
                drop("already in a survivors file")
                continue
            if (p["company"].strip().lower(), p["role"].strip().lower()) in applied:
                drop("already in LEDGER")
                continue
            seen_urls.add(p["url"])
            cands.append((score, len(cands), p, b["ats"], track, entry))
        report["boards"].append(entry)
    cands.sort(key=lambda c: (-c[0], c[1]))
    lines, queue_rows = [], []
    for score, _, p, ats, track, entry in cands:
        queue_rows.append(to_queue_row(p, ats, track, today))
        if len(lines) >= line_cap:
            drop("over the per-run line cap (kept in QUEUE.jsonl)")
            continue
        lines.append(to_line(p, ats))
        entry["kept"] += 1
    report["kept"] = len(lines)
    return lines, queue_rows, report


def append_queue(rows, path=QUEUE):
    if not rows:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def log_run(report, sent, dry, path=RUNLOG):
    rec = {"ts": datetime.datetime.now().replace(microsecond=0).isoformat(), "dry_run": dry, "sent": sent,
           "boards_fetched": len(report["boards"]), "jobs_seen": report["jobs_seen"], "kept": report["kept"],
           "errors": report["errors"], "timed_out": report["timed_out"], "dropped": report["dropped"],
           "boards": [b for b in report["boards"] if not b["error"]],
           "board_errors": [b for b in report["boards"] if b["error"]]}
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- add one company by its careers page

# Where a careers page's job links point, per ATS. Group 1 is the slug.
DETECT = [
    ("greenhouse", r"(?:boards|job-boards)(?:\.eu)?\.greenhouse\.io/(?:embed/job_board\?for=)?([A-Za-z0-9_-]+)"),
    ("greenhouse", r"greenhouse\.io/embed/job_board(?:/js)?\?for=([A-Za-z0-9_-]+)"),
    ("lever", r"jobs\.(?:eu\.)?lever\.co/([A-Za-z0-9_-]+)"),
    ("ashby", r"jobs\.ashbyhq\.com/([A-Za-z0-9_-]+)"),
    ("personio", r"([A-Za-z0-9-]+)\.jobs\.personio\.(?:de|com)"),
    ("smartrecruiters", r"(?:jobs|careers)\.smartrecruiters\.com/([A-Za-z0-9_-]+)"),
    ("workable", r"apply\.workable\.com/([A-Za-z0-9_-]+)"),
    ("recruitee", r"([A-Za-z0-9-]+)\.recruitee\.com"),
    ("dvinci", r"([A-Za-z0-9-]+)\.dvinci-hr\.com"),
]
NOT_SLUGS = {"embed", "api", "jobs", "j", "v1", "widget", "www", "careers", "static", "assets", "cdn"}


def _public_url(url, resolve=True):
    """Only http(s) to a public host name: no localhost, no bare IPs, no .local, no user:pass@, and (with
    resolve) no name that resolves to a private, loopback or link-local address (posting_watch.is_private_url)."""
    try:
        u = urllib.parse.urlsplit(url)
    except ValueError:
        return False
    host = (u.hostname or "").lower().rstrip(".")
    if u.scheme not in ("http", "https") or not host or "@" in u.netloc or host == "localhost":
        return False
    if host.endswith((".local", ".internal", ".localhost")) or re.fullmatch(r"[\d.]+|\[?[0-9a-f:.]+\]?|(0x[0-9a-f]*|\d+)(\.(0x[0-9a-f]*|\d+)){0,3}", host):
        return False
    import posting_watch
    return "." in host and not posting_watch.is_private_url(url, resolve=resolve)


def detect_ats(url, html):
    """(ats, slug) from the URL itself or the page's links, or (None, None). Most frequent match wins."""
    counts = {}
    for text in (url, html or ""):
        for ats, pat in DETECT:
            for m in re.finditer(pat, text):
                slug = m.group(1)
                if slug.lower() in NOT_SLUGS or not SLUG_RE.match(slug):
                    continue
                counts[(ats, slug)] = counts.get((ats, slug), 0) + (100 if text is url else 1)
    if not counts:
        return None, None
    return max(counts.items(), key=lambda kv: kv[1])[0]


def fetch_page(url, timeout=FETCH_TIMEOUT_S):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    import posting_watch                                  # its opener refuses a redirect to a private address
    with posting_watch._OPENER.open(req, timeout=timeout) as r:
        return r.read(3_000_000).decode("utf-8", "replace")


def _tsv_has(path, col, value):
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as fh:
        return any(len(l.split("\t")) > col and l.split("\t")[col].strip().casefold() == value.casefold()
                   for l in fh if not l.startswith("#"))


def _clean_cell(s):
    return " ".join(re.sub(r"[\t\r\n]+", " ", s or "").split())[:120]


def add_company(url, name="", page_fetcher=fetch_page, feed_fetcher=fetch, slugs=SLUGS, careers=CAREERS):
    """Detect the ATS behind a careers page. Feed found and working: a row in ATS-SLUGS.tsv. Otherwise a row in
    CAREERS-PAGES.tsv, which the daily hunt visits. Returns (where, message)."""
    url = (url or "").strip()
    if not _public_url(url, resolve=page_fetcher is fetch_page):
        return "refused", "not a public http(s) careers page URL: %r" % url[:200]
    today = datetime.date.today().isoformat()
    try:
        html = page_fetcher(url)
    except Exception as e:      # noqa: BLE001  a dead page is not recorded (below), unless its URL names a feed
        html = ""
        note = "page fetch failed: %s" % type(e).__name__
    else:
        note = ""
    ats, slug = detect_ats(url, html)
    if not name:
        # the host name, never the page <title>: a title is text from the web and would be read back to the hunt
        name = urllib.parse.urlsplit(url).hostname
    name = _clean_cell(name)
    if ats:
        try:
            jobs = len(parse(ats, name, feed_fetcher(APIS[ats].format(slug=slug)), slug))
        except Exception as e:  # noqa: BLE001
            jobs = None
            note = "feed %s/%s did not answer (%s)" % (ats, slug, type(e).__name__)
        if jobs is not None:
            if _tsv_has(slugs, 1, slug):
                return "exists", "%s is already in %s as %s/%s" % (name, os.path.basename(slugs), ats, slug)
            with open(slugs, "a", encoding="utf-8") as fh:
                fh.write("%s\t%s\t%s\t%s\t%s\n" % (ats, slug, name, today, "added from " + _clean_cell(url)))
            return "ats", "%s: %s/%s, %d open postings now. Swept every run from now on." % (name, ats, slug, jobs)
    if note.startswith("page fetch failed"):
        return "refused", "%s: the page could not be fetched (%s), so it is not recorded. Check the address." % (
            url[:200], note)
    if _tsv_has(careers, 1, url):
        return "exists", "%s is already in %s" % (url, os.path.basename(careers))
    new = not os.path.exists(careers)
    with open(careers, "a", encoding="utf-8") as fh:
        if new:
            fh.write("# Careers pages with no public job feed. The daily hunt visits each one: plain fetch first, "
                     "Chrome only if the page needs JavaScript.\n# company\turl\tadded\tlast_checked\n")
        fh.write("%s\t%s\t%s\t\n" % (name, _clean_cell(url), today))
    return "careers", "%s: no public feed found%s. Added to %s for the daily hunt." % (
        name, " (%s)" % note if note else "", os.path.basename(careers))


# ---------------------------------------------------------------- careers pages: what the daily hunt visits next

CITY_ALIASES = {"muenchen": "munich", "münchen": "munich", "koeln": "cologne", "köln": "cologne", "nuernberg": "nuremberg",
                "nürnberg": "nuremberg", "hannover": "hanover", "düsseldorf": "duesseldorf", "dusseldorf": "duesseldorf",
                "frankfurt am main": "frankfurt"}


def _city(s):
    s = _norm(s)
    return CITY_ALIASES.get(s, s)


def _read_tsv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return [l.rstrip("\n").split("\t") for l in fh if l.strip() and not l.startswith("#")]


def _old_enough(day, today):
    try:
        return (today - datetime.date.fromisoformat(day)).days >= CAREERS_RECHECK_DAYS
    except ValueError:
        return True


def careers_due(cfg, today=None, n=CAREERS_PER_RUN, careers=CAREERS, companies=GERMANY_COMPANIES, rotation=ROTATION):
    """The careers pages to visit this run, at most n: your own CAREERS-PAGES.tsv first, then, only when
    sweep.germany_careers is true and a track has country DE, url_ok companies from the Germany map in your DE track
    cities (all of Germany when those tracks name no city), filtered by sweep.germany_sectors, oldest checked first."""
    today = today or datetime.date.today()
    due = []
    for r in _read_tsv(careers):
        if len(r) >= 2 and _public_url(r[1]) and _old_enough(r[3] if len(r) > 3 else "", today):
            due.append((r[3] if len(r) > 3 else "", r[0], r[1], "own"))
    due.sort()
    sweep_cfg = cfg.get("sweep") or {}
    de_tracks = [t for t in cfg.get("tracks") or []
                 if "DE" in {ledgecfg.CC_ALIASES.get(str(c).upper(), str(c).upper()) for c in t.get("countries") or []}]
    if sweep_cfg.get("germany_careers") is True and de_tracks:
        cities = {_city(c) for t in de_tracks for c in t.get("cities") or [] if _norm(c)}
        sectors = [_norm(s) for s in sweep_cfg.get("germany_sectors") or [] if _norm(s)]
        last = {r[0]: r[1] for r in _read_tsv(rotation) if len(r) >= 2}
        have = {d[2] for d in due}
        rows = _read_tsv(companies)
        head = rows[0] if rows and rows[0][0] == "company" else []
        idx = {k: head.index(k) for k in ("company", "city", "sector", "careers_url", "verified")} if head else {}
        extra = []
        for r in rows[1:] if idx else []:
            r = r + [""] * (len(head) - len(r))
            url = r[idx["careers_url"]]
            if r[idx["verified"]] != "url_ok" or not _public_url(url) or url in have:
                continue
            if cities and _city(r[idx["city"]]) not in cities:
                continue
            if sectors and not any(s in _norm(r[idx["sector"]]) for s in sectors):
                continue
            if not _old_enough(last.get(url, ""), today):
                continue
            extra.append((last.get(url, ""), r[idx["company"]], url, "germany"))
            have.add(url)
        extra.sort()
        due += extra
    return [{"company": d[1], "url": d[2], "source": d[3], "last_checked": d[0]} for d in due[:n]]


def careers_checked(urls, today=None, careers=CAREERS, rotation=ROTATION):
    """Record today as last_checked: in CAREERS-PAGES.tsv for your own rows, in CAREERS-ROTATION.tsv for the rest."""
    day = (today or datetime.date.today()).isoformat()
    urls = [u.strip() for u in urls if _public_url(u.strip())]
    own = set()
    if os.path.exists(careers):
        with open(careers, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        for i, l in enumerate(lines):
            p = l.split("\t")
            if not l.startswith("#") and len(p) >= 2 and p[1] in urls:
                lines[i] = "\t".join((p + ["", ""])[:3] + [day])
                own.add(p[1])
        tmp = careers + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        os.replace(tmp, careers)
    rest = [u for u in urls if u not in own]
    if rest:
        last = {r[0]: r[1] for r in _read_tsv(rotation) if len(r) >= 2}
        last.update({u: day for u in rest})
        os.makedirs(os.path.dirname(rotation), exist_ok=True)
        tmp = rotation + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write("# url\tlast_checked  (written by ats_sweep.py careers-checked)\n")
            fh.writelines("%s\t%s\n" % (u, d) for u, d in sorted(last.items()))
        os.replace(tmp, rotation)
    return len(urls)


# ---------------------------------------------------------------- self-test, offline

TEST_CONFIG = {
    "goals": {"target_roles": [{"title": "Operations Analyst", "track": "A"}, {"title": "Chief of Staff", "track": "A"}],
              "reach_roles": {"examples": ["Product Manager"]}},
    "tracks": [{"id": "A", "kind": "full-time", "countries": ["NL", "UK"], "cities": ["Exampletown"],
                "role_families": ["growth", "business development"]},
               {"id": "B", "kind": "internship", "countries": ["US"], "cities": [], "role_families": []}],
    "sweep": {"title_exclude": ["senior", "principal"]},
}


def self_test():
    fails = []

    def chk(cond, msg):
        if not cond:
            fails.append(msg)
    today = datetime.date.today().isoformat()
    old = (datetime.date.today() - datetime.timedelta(days=POSTED_MAX_DAYS + 5)).isoformat()
    fixtures = {
        APIS["ashby"].format(slug="good"): {"jobs": [
            {"title": "Operations Analyst", "location": "Amsterdam, Netherlands", "jobUrl": "https://jobs.ashbyhq.com/good/1", "publishedAt": today + "T09:00:00Z", "employmentType": "FullTime", "isRemote": False},
            {"title": "Senior Operations Analyst", "location": "Amsterdam", "jobUrl": "https://jobs.ashbyhq.com/good/2", "publishedAt": today, "isRemote": False},
            {"title": "Operations Intern", "location": "Mumbai, India", "jobUrl": "https://jobs.ashbyhq.com/good/3", "publishedAt": today, "isRemote": False},
            {"title": "Growth Analyst", "location": "Lisbon", "jobUrl": "https://jobs.ashbyhq.com/good/4", "publishedAt": today, "isRemote": True},
            {"title": "Growth Analyst II", "location": "London, UK", "jobUrl": "https://jobs.ashbyhq.com/good/5", "publishedAt": old, "isRemote": False},
            {"title": "Product Intern | Ops", "location": "New York, United States", "jobUrl": "https://jobs.ashbyhq.com/good/6", "publishedAt": today, "employmentType": "Intern"},
        ]},
        APIS["greenhouse"].format(slug="gh"): {"jobs": [
            {"title": "Business Development Associate", "location": {"name": "Exampletown"}, "absolute_url": "https://boards.greenhouse.io/gh/jobs/1", "first_published": today},
            {"title": "Product Analyst", "location": {"name": "Remote - EMEA"}, "absolute_url": "https://boards.greenhouse.io/gh/jobs/2", "updated_at": today},
        ]},
        APIS["lever"].format(slug="lv"): [
            {"text": "Chief of Staff", "categories": {"location": "Utrecht", "commitment": "Full-time"}, "hostedUrl": "https://jobs.lever.co/lv/1", "createdAt": int(time.time() * 1000)},
            {"text": "Account Executive", "categories": {"location": "Utrecht, NL"}, "hostedUrl": "https://jobs.lever.co/lv/2", "createdAt": int(time.time() * 1000)},
        ],
    }

    def fake(url, timeout=0):
        if url not in fixtures:
            raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
        return fixtures[url]

    f = Filters(TEST_CONFIG)
    boards = [{"ats": "ashby", "slug": "good", "company": "Example GmbH"}, {"ats": "greenhouse", "slug": "gh", "company": "Example Labs"},
              {"ats": "lever", "slug": "lv", "company": "Example Co"}, {"ats": "ashby", "slug": "dead", "company": "Dead Example"}]

    # 1. parsing and the config-driven filters
    lines, qrows, rep = sweep(boards, set(), set(), f, fetcher=fake)
    chk(rep["jobs_seen"] == 10, "jobs_seen %d, expected 10" % rep["jobs_seen"])
    chk(rep["errors"] == 1, "one dead board should count one error, got %d" % rep["errors"])
    kept = [l.split(" | ")[2] for l in lines]
    chk("https://jobs.ashbyhq.com/good/1" in kept, "a target title in a track country must be kept")
    chk("https://jobs.ashbyhq.com/good/2" not in kept, "a title_exclude word must drop the posting")
    chk("https://jobs.ashbyhq.com/good/3" not in kept, "a location outside every track and not remote must be dropped")
    chk("https://jobs.ashbyhq.com/good/4" in kept, "isRemote must pass the location gate")
    chk("https://jobs.ashbyhq.com/good/5" not in kept, "a %d-day-old posting must be dropped" % (POSTED_MAX_DAYS + 5))
    chk("https://jobs.ashbyhq.com/good/6" in kept, "an intern title in a US track must be kept")
    chk("https://boards.greenhouse.io/gh/jobs/1" in kept, "a track city must pass the location gate")
    chk("https://boards.greenhouse.io/gh/jobs/2" in kept, "Remote - EMEA must pass for a European track")
    chk("https://jobs.lever.co/lv/1" in kept, "a multi-word target title must be kept")
    chk("https://jobs.lever.co/lv/2" not in kept, "a title sharing no word with the owner's roles must be dropped")
    chk(len(lines) == 6, "expected 6 lines, got %d" % len(lines))
    chk(len(qrows) == 6 and all(r["source"] == "ats_sweep" for r in qrows), "every kept posting goes to the queue rows")
    chk(all(len(l.split(" | ")) == 9 for l in lines), "every line must carry 9 fields for survivors.py")
    chk(any("Product Intern / Ops" in l for l in lines), "a pipe in a title must become a slash")
    chk(any(l.endswith("| internship") for l in lines), "an intern title must map to internship")
    chk(lines[0].split(" | ")[2] in ("https://jobs.ashbyhq.com/good/1", "https://jobs.lever.co/lv/1"),
        "the closest title match must rank first, got %s" % lines[0])
    by_url = {r["url"]: r for r in qrows}
    chk(by_url["https://jobs.ashbyhq.com/good/6"]["track_hint"] == "B", "a US posting must carry track B")
    chk(by_url["https://boards.greenhouse.io/gh/jobs/1"]["track_hint"] == "A", "a track A city must carry track A")

    # 2. dedupe against survivors files and LEDGER
    lines2, _, _ = sweep(boards, {"https://jobs.ashbyhq.com/good/1"}, {("example labs", "product analyst")}, f, fetcher=fake)
    chk(len(lines2) == 4, "seen url and applied (company, role) must drop two, got %d" % len(lines2))

    # 3. the per-run line cap keeps the rest in the queue
    lines3, q3, rep3 = sweep(boards, set(), set(), f, fetcher=fake, line_cap=2)
    chk(len(lines3) == 2, "line cap 2 must yield 2, got %d" % len(lines3))
    chk(len(q3) == 6, "over-cap postings must still reach the queue rows, got %d" % len(q3))
    chk(rep3["dropped"].get("over the per-run line cap (kept in QUEUE.jsonl)") == 4, "4 must be reported as over the cap")

    # 4. the board cap and least-recently-swept rotation
    many = [{"ats": "ashby", "slug": "s%d" % i, "company": "C%d" % i} for i in range(5)]
    swept = {("ashby", "s0"): "2026-10-20T09:00:00", ("ashby", "s1"): "2026-10-19T09:00:00"}
    picked = pick_boards(many, swept, cap=3)
    chk([b["slug"] for b in picked] == ["s2", "s3", "s4"], "never-swept boards go first, capped at 3: %s" % [b["slug"] for b in picked])
    picked2 = pick_boards(many, {("ashby", "s%d" % i): "2026-10-%02dT09:00:00" % (20 - i) for i in range(5)}, cap=2)
    chk([b["slug"] for b in picked2] == ["s4", "s3"], "least recently swept first: %s" % [b["slug"] for b in picked2])

    # 5. the wall-clock budget
    ticks = iter([0, 0, 500, 500, 500])
    _, _, rep5 = sweep(boards, set(), set(), f, fetcher=fake, clock=lambda: next(ticks), budget_s=100)
    chk(rep5["timed_out"] and len(rep5["boards"]) == 1, "budget must stop after the first board, got %d" % len(rep5["boards"]))

    # 6. an empty config lets everything through (the hunt screens it), never drops silently
    open_f = Filters({})
    chk(open_f.keep({"role": "Nurse", "location": "Anywhere at all", "remote": False, "posted": today, "url": "https://x.example/1"})[0],
        "with no roles and no countries configured every posting must pass")
    chk(not open_f.exclude, "title_exclude must default to empty: no seniority is dropped unless the owner says so")

    # 7. a bare country code only counts as its own token in capitals
    chk(f.track_for("Remote, NL", False)[0], "NL as a token passes")
    chk(f.track_for("Utrecht", False)[0], "a city the sweep cannot place is kept for the hunt to screen")
    chk(not f.track_for("Paris, France", False)[0] and not f.track_for("Toronto, CA", False)[0],
        "a location naming another country is dropped")
    chk(not f.track_for("APAC", False)[0], "a region outside every track is dropped")

    # 8. the slug files parse (an empty own file is fine on a fresh install)
    own, world = load_slugs(SLUGS), load_slugs(SLUGS_WORLD, world=True)
    chk(own is not None or world is not None, "neither slug file found under %s" % LEDGE)
    chk(all(r["ats"] in APIS for r in (own or []) + (world or [])), "every slug row must name a known ATS")

    # 9. the new public feeds parse
    px = ('<?xml version="1.0"?><workzag-jobs><position><id>42</id><office>Berlin</office><name>Ops Analyst</name>'
          '<schedule>full-time</schedule><createdAt>%sT10:00:00+00:00</createdAt></position></workzag-jobs>' % today)
    pp = parse("personio", "P GmbH", px, "pco")
    chk(pp and pp[0]["url"] == "https://pco.jobs.personio.de/job/42" and pp[0]["hours"] == "full time", "personio XML must parse: %s" % pp)
    chk(parse("personio", "P", '<!DOCTYPE x [<!ENTITY a "b">]><workzag-jobs/>', "pco") == [], "personio XML with an entity must be refused")
    sr = parse("smartrecruiters", "S", {"content": [{"id": "7", "name": "Growth Analyst", "releasedDate": today,
               "location": {"city": "Berlin", "country": "de", "fullLocation": "Berlin, Germany"}}]}, "sco")
    chk(sr and sr[0]["url"] == "https://jobs.smartrecruiters.com/sco/7" and "Germany" in sr[0]["location"], "smartrecruiters must parse: %s" % sr)
    wk = parse("workable", "W", {"jobs": [{"title": "Ops Intern", "url": "https://apply.workable.com/w/j/AB12/", "city": "Berlin",
               "country": "Germany", "published_on": today, "telecommuting": False}]}, "w")
    chk(wk and wk[0]["hours"] == "internship" and wk[0]["url"].startswith("https://"), "workable must parse: %s" % wk)
    rc = parse("recruitee", "R", {"offers": [{"title": "Analyst", "careers_url": "https://r.recruitee.com/o/analyst",
               "location": "Berlin, Germany", "published_at": today + " 09:00:00 UTC", "remote": True}]}, "r")
    chk(rc and rc[0]["remote"] and rc[0]["posted"] == today, "recruitee must parse: %s" % rc)
    chk(not f.keep({"role": "Operations Analyst", "location": "Amsterdam", "remote": False, "posted": today,
                    "url": "javascript:alert(1)"})[0], "a non-https permalink must be dropped")

    # 10. the Arbeitsagentur sweep: queries from config, parse, dedupe across queries, polite pause
    de_cfg = {"goals": {"target_roles": [{"title": "Operations Analyst"}]},
              "tracks": [{"id": "D", "kind": "full-time", "countries": ["DE"], "cities": ["Berlin", "Hamburg"], "role_families": []}]}
    de_f = Filters(de_cfg)
    bb = ba_boards(de_f, de_cfg)
    chk(len(bb) == 2 and all(b["ats"] == "arbeitsagentur" and b["url"].startswith(BA_URL + "?") for b in bb),
        "one BA query per title and city, got %s" % [b["slug"] for b in bb])
    chk("was=Operations+Analyst" in bb[0]["url"] and "wo=Berlin" in bb[0]["url"] and "angebotsart=1" in bb[0]["url"], bb[0]["url"])
    chk(ba_boards(f, TEST_CONFIG) == [], "no DE track means no BA query")
    chk(ba_boards(de_f, dict(de_cfg, sweep={"arbeitsagentur": False})) == [], "sweep.arbeitsagentur false turns it off")
    many_cfg = {"goals": {"target_roles": [{"title": "T%d" % i} for i in range(10)]},
                "tracks": [{"id": "D", "countries": ["DE"], "cities": ["C1", "C2", "C3"]}]}
    chk(len(ba_boards(Filters(many_cfg), many_cfg)) == MAX_BA_QUERIES, "BA queries must be capped at %d" % MAX_BA_QUERIES)
    ba_payload = {"ergebnisliste": [
        {"stellenangebotsTitel": "Operations Analyst (m/w/d)", "firma": "Beispiel GmbH", "referenznummer": "10001-1-S",
         "datumErsteVeroeffentlichung": today, "arbeitszeitVollzeit": True, "stellenangebotsart": "ARBEIT",
         "stellenlokationen": [{"adresse": {"ort": "Berlin"}}]},
        {"stellenangebotsTitel": "Operations Analyst", "firma": "Bad", "referenznummer": "../../x?y", "stellenlokationen": []}]}
    pauses = []
    l10, q10, r10 = sweep(bb, set(), set(), de_f, fetcher=lambda u: ba_payload, pause=pauses.append)
    chk(len(l10) == 1, "the same refnr from two queries must land once, a bad refnr never: %s" % l10)
    chk(l10 and "https://www.arbeitsagentur.de/jobsuche/jobdetail/10001-1-S" in l10[0] and "Beispiel GmbH" in l10[0], l10)
    chk(q10 and q10[0]["source"] == "arbeitsagentur" and q10[0]["account_required"] == "unknown", "BA rows are marked as BA")
    chk(pauses == [BA_PAUSE_S], "a pause between BA calls, none before the first: %s" % pauses)

    # 11. add a company by its careers page
    import tempfile
    tmp = tempfile.mkdtemp(prefix="ats-add-")
    sl, cp = os.path.join(tmp, "s.tsv"), os.path.join(tmp, "c.tsv")
    open(sl, "w").close()
    page = '<title>Example Co Careers</title><a href="https://job-boards.greenhouse.io/exampleco/jobs/1">x</a>'
    w1 = add_company("https://example.com/careers", "", page_fetcher=lambda u: page, feed_fetcher=lambda u: {"jobs": []}, slugs=sl, careers=cp)
    chk(w1[0] == "ats" and "greenhouse\texampleco\texample.com\t" in open(sl).read(), "greenhouse link must add a slug row named by host, never by page title: %s" % (w1,))
    chk(add_company("https://example.com/careers", "", page_fetcher=lambda u: page, feed_fetcher=lambda u: {"jobs": []},
                    slugs=sl, careers=cp)[0] == "exists", "adding the same company twice must not duplicate")
    w2 = add_company("https://acme.example/jobs", "Acme", page_fetcher=lambda u: "<p>no feed</p>", slugs=sl, careers=cp)
    chk(w2[0] == "careers" and "Acme\thttps://acme.example/jobs" in open(cp).read(), "no feed must go to CAREERS-PAGES: %s" % (w2,))
    chk(detect_ats("https://acme.jobs.personio.de/", "")[0] == "personio", "a personio URL must be detected")
    chk(detect_ats("https://x.example", '<script src="https://boards.greenhouse.io/embed/job_board/js?for=acme">')[1] == "acme",
        "a greenhouse embed must be detected")
    for bad in ["file:///etc/passwd", "http://localhost:8000/", "http://127.0.0.1/", "http://10.0.0.1/", "https://u:p@x.com/",
                "http://printer.local/", "ftp://x.com/", "http://0x7f.1/", "http://localhost./", "http://[::ffff:127.0.0.1]/"]:
        chk(add_company(bad, "", page_fetcher=lambda u: "", slugs=sl, careers=cp)[0] == "refused", "must refuse %s" % bad)
    chk(not SLUG_RE.match("evil.com#") and not SLUG_RE.match("a/b"), "a slug with a dot, hash or slash must be refused")

    # d.vinci: public JSON list, one object per posting
    dv = [{"id": 1, "language": "en", "position": "Operations Analyst (m/w/d)", "startDate": "2026-11-20T22:00Z",
           "jobPublicationURL": "https://acme.dvinci-hr.com/en/jobs/1/operations-analyst",
           "jobOpening": {"location": "Berlin (onsite)", "workingTimes": [{"name": "Full-time"}],
                          "targetGroups": [{"name": "Permanent employment"}]}},
          {"id": 2, "position": "No link", "jobPublicationURL": "javascript:alert(1)", "jobOpening": {}}]
    pd = parse("dvinci", "Acme", dv, "acme")
    chk(len(pd) == 1 and pd[0]["url"].startswith("https://acme.dvinci-hr.com/") and pd[0]["posted"] == "2026-11-20"
        and "Berlin" in pd[0]["location"] and pd[0]["language"] == "en", "dvinci must parse a posting and drop a non-https link: %s" % pd)
    chk(parse("dvinci", "Acme", {"not": "a list"}, "acme") == [], "dvinci must ignore a payload that is not a list")
    chk(detect_ats("https://acme.dvinci-hr.com/de/jobs", "")[0] == "dvinci", "a d.vinci URL must be detected")

    # careers pages: own list first, Germany map only when switched on, city and sector filters, rotation
    gc, rot, own_cp = os.path.join(tmp, "g.tsv"), os.path.join(tmp, "rot.tsv"), os.path.join(tmp, "own.tsv")
    with open(gc, "w") as fh:
        fh.write("company\tcity\tsector\tstage\tcareers_url\tats\tslug\tenglish_ok\tsource_url\tnote\tverified\tchecked_on\n"
                 "Alpha\tBerlin\tfintech\tstartup\thttps://alpha.example/jobs\tunknown\t\tyes\t\t\turl_ok\t2026-11-29\n"
                 "Beta\tMunich\tfintech\tstartup\thttps://beta.example/jobs\tunknown\t\tyes\t\t\turl_ok\t2026-11-29\n"
                 "Gamma\tBerlin\tmobility\tstartup\thttps://gamma.example/jobs\tunknown\t\tyes\t\t\turl_ok\t2026-11-29\n"
                 "Delta\tBerlin\tfintech\tstartup\thttps://delta.example/jobs\tunknown\t\tyes\t\t\turl_dead\t2026-11-29\n"
                 "Local\tBerlin\tfintech\tstartup\thttp://localhost/jobs\tunknown\t\tyes\t\t\turl_ok\t2026-11-29\n")
    with open(own_cp, "w") as fh:
        fh.write("# company\turl\tadded\tlast_checked\nMine\thttps://mine.example/careers\t2026-11-01\t\n")
    de_cfg = {"tracks": [{"id": "A", "countries": ["DE"], "cities": ["Berlin"]}],
              "sweep": {"germany_careers": True, "germany_sectors": ["fintech"]}}
    day = datetime.date(2026, 12, 1)
    d1 = careers_due(de_cfg, day, careers=own_cp, companies=gc, rotation=rot)
    chk([x["company"] for x in d1] == ["Mine", "Alpha"], "careers-due must give own pages first, then url_ok Berlin fintech only: %s" % d1)
    chk([x["company"] for x in careers_due({"tracks": de_cfg["tracks"]}, day, careers=own_cp, companies=gc, rotation=rot)] == ["Mine"],
        "the Germany map must stay off unless sweep.germany_careers is true")
    chk(len(careers_due(de_cfg, day, n=1, careers=own_cp, companies=gc, rotation=rot)) == 1, "careers-due must respect the cap")
    careers_checked(["https://mine.example/careers", "https://alpha.example/jobs"], day, careers=own_cp, rotation=rot)
    chk(careers_due(de_cfg, day, careers=own_cp, companies=gc, rotation=rot) == [], "pages checked today must wait 3 days")
    chk("Mine\thttps://mine.example/careers\t2026-11-01\t2026-12-01" in open(own_cp).read(), "own row must get last_checked")
    chk(len(careers_due(de_cfg, day + datetime.timedelta(days=3), careers=own_cp, companies=gc, rotation=rot)) == 2,
        "after 3 days both pages must be due again")

    if fails:
        print("SELF-TEST FAIL (%d):" % len(fails))
        for x in fails:
            print("  - " + x)
        return 1
    print("SELF-TEST PASS: parse 8 ATS shapes and the Arbeitsagentur search, add-company detection, careers-page rotation, config filters, rank, dedupe, line cap %d with queue spill, board cap, "
          "rotation, %ds budget, open config, slug files (%d own, %d worldwide)"
          % (MAX_LINES_PER_RUN, MAX_RUN_SECONDS, len(own or []), len(world or [])))
    return 0


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["ingest", "list", "add", "careers-due", "careers-checked"])
    ap.add_argument("urls", nargs="*", help="add: the company's careers page URL. careers-checked: the URLs visited")
    ap.add_argument("--name", default="", help="add: the company name (default: the page title)")
    ap.add_argument("--dry-run", action="store_true", help="fetch and print the lines, send nothing, write nothing")
    ap.add_argument("--limit-boards", type=int, default=MAX_BOARDS_PER_RUN, help="boards this run, never above %d" % MAX_BOARDS_PER_RUN)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(self_test())
    a.url = a.urls[0] if a.urls else ""
    if a.cmd == "careers-checked":
        print("recorded %d page(s) as checked today" % careers_checked(a.urls))
        return
    if a.cmd == "careers-due":
        try:
            cfg = ledgecfg.config()
        except (OSError, ValueError) as e:
            print("CANNOT RUN: %s" % e); sys.exit(2)
        for d in careers_due(cfg):
            print("%s\t%s\t%s\tlast checked %s" % (d["company"], d["url"], d["source"], d["last_checked"] or "never"))
        return
    if a.cmd == "add":
        if not a.url:
            print("usage: ats_sweep.py add <careers-page-url> [--name \"Company\"]"); sys.exit(2)
        where, msg = add_company(a.url, a.name)
        print(msg)
        sys.exit(2 if where == "refused" else 0)
    if a.cmd == "ingest" and ledgecfg.stopped():
        print("STOPPED: %s exists, so nothing was swept. Move the file away to start again." % ledgecfg.path("STOP"))
        return
    try:
        cfg = ledgecfg.config()
        filters = Filters(cfg)
    except (OSError, ValueError) as e:
        print("CANNOT RUN: %s" % e); sys.exit(2)
    rows = all_slugs(filters.countries)
    if rows is None:
        print("CANNOT RUN: neither %s nor %s found." % (SLUGS, SLUGS_WORLD)); sys.exit(2)
    swept = last_swept()
    if a.cmd == "list":
        for r in rows:
            print("%-10s %-20s %-22s last swept %s" % (r["ats"], r["slug"], r["company"], swept.get((r["ats"], r["slug"]), "never")))
        print("%d boards, cap %d per run" % (len(rows), MAX_BOARDS_PER_RUN))
        return
    if a.cmd != "ingest":
        ap.print_help(); sys.exit(2)
    if not rows and not ba_boards(filters, cfg):
        print("NO BOARDS: add your own to %s, or add a track country that %s covers." % (SLUGS, SLUGS_WORLD))
        return
    if not filters.title_words:
        print("NOTE: no target_roles or role_families in your config, so every title passes the sweep.")
    boards = pick_boards(rows, swept, cap=min(a.limit_boards, MAX_BOARDS_PER_RUN)) + ba_boards(filters, cfg)
    seen, applied = already_seen()
    lines, qrows, rep = sweep(boards, seen, applied, filters, fetcher=fetch)
    dropped = ", ".join("%s %d" % (k, v) for k, v in sorted(rep["dropped"].items(), key=lambda x: -x[1]))
    print("ATS SWEEP: %d boards fetched (%d errors%s), %d jobs seen, %d kept. Dropped: %s" % (
        len(rep["boards"]), rep["errors"], ", budget hit" if rep["timed_out"] else "", rep["jobs_seen"], len(lines), dropped or "none"))
    for b in rep["boards"]:
        if b["error"]:
            print("  board error %s/%s: %s" % (b["ats"], b["slug"], b["error"]))
    if a.dry_run:
        print("DRY RUN: %d line(s) would be sent to survivors.py ingest, %d to QUEUE.jsonl. Nothing written." % (len(lines), len(qrows)))
        print("\n".join(lines))
        return
    append_queue(qrows)
    if not lines:
        log_run(rep, 0, False)
        print("nothing new for Ledge from %d boards" % len(rep["boards"]))
        sys.exit(1 if rep["boards"] and rep["errors"] * 2 > len(rep["boards"]) else 0)
    r = subprocess.run([sys.executable, os.path.join(LEDGE, "07_OPS", "survivors.py"), "ingest"], input="\n".join(lines) + "\n",
                       text=True, capture_output=True, cwd=LEDGE)
    print(r.stdout.strip() or r.stderr.strip())
    log_run(rep, len(lines), False)
    print("sent %d line(s) from %d boards to today's survivors file, all UNSCREENED; %d in QUEUE.jsonl"
          % (len(lines), len(rep["boards"]), len(qrows)))
    sys.exit(r.returncode)   # 1: survivors.py rejected lines or its injection scan hit


if __name__ == "__main__":
    main()
