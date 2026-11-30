#!/usr/bin/env python3
"""dossier.py: renders an interview prep pack from its JSON file into HTML and PDF.

Input:  LEDGE_HOME/05_OUTPUT/dossiers/<slug>/dossier.json   (shape: install/DOSSIER-SCHEMA.md)
Output: dossier.html and dossier.pdf beside it, and the "checks" block written back into dossier.json.

Run:    python3 02_ENGINE/dossier.py <slug>
Exit:   0 every check passed, 1 a check failed (read the lines it prints and fix the text),
        2 the input is missing or broken.

The PDF is printed from the same HTML by a Chromium browser in headless mode (Google Chrome, Chromium,
Microsoft Edge or Brave; set LEDGE_CHROME to the browser's program file to pick one). If none is found
and the weasyprint package is installed, weasyprint prints it instead. With neither, pdf_written fails.

Checks (never weaken one to make it pass):
  facts_verified     every fact id used exists in 01_PROFILE/facts.json, is verified, has a source
  sources_resolve    every source id used exists in "sources"; every company number, news item and
                     found interviewer has a source
  no_long_dashes     no long dash anywhere in the pack
  banned_clear       nothing from facts.banned in the owner's own words (things_not_to_say is skipped,
                     and so is text quoted from the company or the posting)
  answer_lengths_fit answers fit the slot; at most three evidence cards; thank-you note under 120 words
  floor_respected    the money numbers are never below the floor in ledge.config.json salary
  html_written, pdf_written
Standard library only.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "07_OPS"))
import ledgecfg  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent / "dossier_template.html"
SLUG_RE = re.compile(r"[a-z0-9][a-z0-9-]{0,80}")
LONG_DASHES = (chr(0x2014), chr(0x2015), chr(0x2E3A), chr(0x2E3B))
EN_DASH_PUNCT = re.compile(r"\s" + chr(0x2013) + r"\s")
WORDS_PER_SECOND = 2.5  # about 150 spoken words a minute
# Text quoted from the company, the posting or a source. Banned words are about the owner's own
# claims, so a posting that says "passionate" must not fail the pack (rule 4: keep the posting word for word).
QUOTED = {("role", "posting_text"), ("role", "tasks", "text"), ("role", "requirements", "text"),
          ("role", "keywords"), ("company", "values_or_culture"), ("company", "recent_news", "headline"),
          ("interviewers", "recent_public_posts", "topic"), ("sources", "title")}
CHROME_PATHS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
)
CHROME_NAMES = ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "brave-browser")


def safe_href(u):
    """A web link for href: only http and https, anything else (javascript:, data:) becomes #."""
    return esc(u) if str(u or "").strip().lower().startswith(("https://", "http://")) else "#"


def esc(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        v = f"{v:,}"
    return html.escape("" if v is None else str(v))


def word(v):
    """A schema word such as hiring_manager, shown as plain words."""
    return esc(str(v or "").replace("_", " "))


def fold(s):
    return unicodedata.normalize("NFKC", str(s)).casefold()


def as_list(v):
    if v is None or v == "":
        return []
    return v if isinstance(v, list) else [v]


# ------------------------------------------------------------------ facts
def index_facts(facts):
    """{id: {"ok": bool, "why": str, "text": str}} for every object in facts.json that has an id."""
    out = {}

    def label(d):
        for k in ("text", "as_written", "name", "label"):
            if d.get(k):
                return str(d[k])
        bits = [d.get(k) for k in ("role", "degree", "field", "org", "issuer") if d.get(k)]
        return ", ".join(str(b) for b in bits) or ", ".join(str(i) for i in as_list(d.get("items")))

    def walk(node, parents_ok, parents_why):
        if isinstance(node, dict):
            ok, why = parents_ok, parents_why
            if "verified" in node and node.get("verified") is not True:
                ok, why = False, why or "not verified"
            if node.get("id"):
                own_ok, own_why = ok, why
                if own_ok and "source" in node and not str(node.get("source") or "").strip():
                    own_ok, own_why = False, "no source"
                if own_ok and "verified" not in node:
                    own_ok, own_why = False, "no verified flag"
                out[str(node["id"])] = {"ok": own_ok, "why": own_why, "text": label(node)}
            for k, v in node.items():
                if k != "banned":
                    walk(v, ok, why)
        elif isinstance(node, list):
            for v in node:
                walk(v, parents_ok, parents_why)

    walk(facts, True, "")
    return out


def banned_terms(facts):
    b = facts.get("banned") or {}
    terms = [str(t) for t in as_list(b.get("never_appears")) + as_list(b.get("never_about_self")) if str(t).strip()]
    for item in as_list(b.get("true_but_risky")):
        phrase = item.get("phrase") if isinstance(item, dict) else item
        if str(phrase or "").strip():
            terms.append(str(phrase))
    return terms


# ------------------------------------------------------------------ walking the pack
def strings(node, path=()):
    """Yield (path without list positions, text) for every string in the pack."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from strings(v, path + (k,))
    elif isinstance(node, list):
        for v in node:
            yield from strings(v, path)
    elif isinstance(node, str):
        yield path, node


def fact_refs(d):
    """Every (where, fact id) the pack uses."""
    refs = []

    def add(where, ids):
        refs.extend((where, str(i)) for i in as_list(ids))

    add("opening_answer", (d.get("opening_answer") or {}).get("facts_used"))
    for i, c in enumerate(as_list(d.get("evidence_cards")), 1):
        add(f"evidence card {i}", c.get("facts_used"))
    for i, q in enumerate(as_list(d.get("likely_questions")), 1):
        add(f"likely question {i}", q.get("facts_used"))
    role = d.get("role") or {}
    for i, t in enumerate(as_list(role.get("tasks")), 1):
        add(f"task {i}", t.get("evidence"))
    for i, r in enumerate(as_list(role.get("requirements")), 1):
        add(f"requirement {i}", r.get("evidence"))
    for p in as_list(d.get("interviewers")):
        for g in as_list(p.get("common_ground")):
            if isinstance(g, dict):
                add(f"common ground with {p.get('name', '?')}", g.get("facts_used"))
    return refs


def source_refs(d):
    """Every (where, source id) the pack uses, plus the claims that need a source and have none."""
    refs, missing = [], []
    c = d.get("company") or {}
    refs += [("company", s) for s in as_list(c.get("sources"))]
    for n in as_list(c.get("key_numbers")):
        (refs.append((f"number {n.get('label')}", n["source"])) if n.get("source")
         else missing.append(f"company number \"{n.get('label')}\" has no source"))
    for n in as_list(c.get("recent_news")):
        (refs.append((f"news {n.get('date')}", n["source"])) if n.get("source")
         else missing.append(f"news item \"{n.get('headline')}\" has no source"))
    band = (d.get("role") or {}).get("pay_band") or {}
    if band.get("source"):
        refs.append(("pay band", band["source"]))
    for p in as_list(d.get("interviewers")):
        srcs = as_list(p.get("sources"))
        refs += [(f"interviewer {p.get('name')}", s) for s in srcs]
        if p.get("found") is True and not srcs:
            missing.append(f"interviewer {p.get('name')} is marked found but has no source")
        for post in as_list(p.get("recent_public_posts")):
            if post.get("source"):
                refs.append((f"post by {p.get('name')}", post["source"]))
            else:
                missing.append(f"a post by {p.get('name')} has no source")
    refs += [("money", s) for s in as_list((d.get("money") or {}).get("sources"))]
    if not as_list(c.get("sources")):
        missing.append("the company section lists no sources")
    return [(w, str(s)) for w, s in refs], missing


# ------------------------------------------------------------------ checks
def slot_limits(d):
    iv = d.get("interview") or {}
    try:
        minutes = int(iv.get("duration_minutes") or 0)
    except (TypeError, ValueError):
        minutes = 0
    short = iv.get("stage") == "screen" or (0 < minutes <= 20)
    return (60, 60) if short else (90, 120)  # (opening answer, any other answer) in seconds


def words(s):
    return len(re.findall(r"\S+", str(s or "")))


def run_checks(d, facts, cfg):
    fails = {}
    idx = index_facts(facts)

    bad = []
    for where, fid in fact_refs(d):
        f = idx.get(fid)
        if f is None:
            bad.append(f"{where}: fact {fid} is not in facts.json")
        elif not f["ok"]:
            bad.append(f"{where}: fact {fid} cannot be used ({f['why']})")
    card_ids = {str(c.get("id")) for c in as_list(d.get("evidence_cards"))}
    for q in as_list(d.get("likely_questions")):
        if q.get("card") and str(q["card"]) not in card_ids:
            bad.append(f"question \"{q.get('question')}\" points at card {q['card']}, which does not exist")
    fails["facts_verified"] = bad

    have = {str(s.get("id")) for s in as_list(d.get("sources"))}
    refs, missing = source_refs(d)
    bad = [f"{w}: source {s} is not in the sources list" for w, s in refs if s not in have] + missing
    for s in as_list(d.get("sources")):
        if not s.get("url") or not s.get("accessed"):
            bad.append(f"source {s.get('id')} needs both a url and the date it was read")
    fails["sources_resolve"] = bad

    bad = []
    for path, text in strings(d):
        if path and path[0] == "checks":
            continue
        if any(ch in text for ch in LONG_DASHES) or EN_DASH_PUNCT.search(text):
            bad.append(f"{'.'.join(path)}: a long dash, use a comma, a full stop or brackets")
    fails["no_long_dashes"] = bad

    bad = []
    terms = [(t, re.compile(r"(?<!\w)" + re.escape(fold(t)) + r"(?!\w)")) for t in banned_terms(facts)]
    for path, text in strings(d):
        if not path or path[0] in ("things_not_to_say", "checks") or path in QUOTED:
            continue
        low = fold(text)
        bad += [f"{'.'.join(path)}: \"{t}\" is banned in facts.json" for t, rx in terms if rx.search(low)]
    fails["banned_clear"] = bad

    bad = []
    open_cap, answer_cap = slot_limits(d)
    oa = d.get("opening_answer") or {}
    secs = oa.get("seconds") or 0
    if secs > open_cap:
        bad.append(f"opening answer is {secs} seconds; this slot allows {open_cap}")
    if words(oa.get("text")) > open_cap * WORDS_PER_SECOND:
        bad.append(f"opening answer has {words(oa.get('text'))} words; {int(open_cap * WORDS_PER_SECOND)} fit in {open_cap} seconds")
    for q in as_list(d.get("likely_questions")):
        n = len(as_list(q.get("answer_outline")))
        if not 3 <= n <= 5:
            bad.append(f"\"{q.get('question')}\": the outline has {n} points, keep 3 to 5")
        if (q.get("seconds") or 0) > answer_cap:
            bad.append(f"\"{q.get('question')}\": {q.get('seconds')} seconds; this slot allows {answer_cap}")
    if len(as_list(d.get("evidence_cards"))) > 3:
        bad.append("more than three evidence cards; keep the three that fit the tasks best")
    ty = (d.get("after") or {}).get("thank_you_draft")
    if words(ty) >= 120:
        bad.append(f"thank-you draft has {words(ty)} words; keep it under 120")
    fails["answer_lengths_fit"] = bad

    fails["floor_respected"] = floor_problems(d.get("money") or {}, cfg)
    return fails


def floor_problems(money, cfg):
    nums = {k: money.get(k) for k in ("floor", "ask", "ceiling") if isinstance(money.get(k), (int, float))}
    if not money.get("sentence_to_say") and not nums:
        return []  # no money talk in this pack
    if cfg is None:
        return ["no ledge.config.json salary block, so the floor cannot be checked"]
    sal = cfg.get("salary") or {}
    cur = str(money.get("currency") or "").upper()
    period = str(money.get("period") or "year")
    floor = None
    for m in as_list(sal.get("per_market")):
        if str(m.get("currency", "")).upper() == cur and str(m.get("period") or "year") == period and m.get("source"):
            floor = m.get("floor")
            break
    if floor is None and str(sal.get("currency", "")).upper() == cur and period == "year":
        floor = sal.get("floor")
    if not isinstance(floor, (int, float)):
        return [f"no salary floor in ledge.config.json for {cur or 'this currency'} per {period}; add one before this pack is used"]
    bad = [f"money.{k} is {v}, below the floor of {floor} {cur} in ledge.config.json" for k, v in nums.items() if v < floor]
    if "ask" in nums and "ceiling" in nums and nums["ceiling"] < nums["ask"]:
        bad.append("money.ceiling is below money.ask")
    if "ask" not in nums:
        bad.append("money.ask is missing or not a number")
    return bad


# ------------------------------------------------------------------ rendering
class Page:
    def __init__(self, d, facts):
        self.d, self.idx = d, index_facts(facts)
        self.src_no = {str(s.get("id")): i for i, s in enumerate(as_list(d.get("sources")), 1)}

    def cite(self, ids):
        out = []
        for s in as_list(ids):
            n = self.src_no.get(str(s))
            out.append(f'<a class="src" href="#src-{esc(s)}">[{n}]</a>' if n else f'<span class="src">[{esc(s)}?]</span>')
        return " ".join(out)

    def ev(self, ids):
        items = []
        for fid in as_list(ids):
            f = self.idx.get(str(fid))
            items.append(f"{esc(f['text'])} <span class=\"muted\">({esc(fid)})</span>" if f else f"<b>missing fact {esc(fid)}</b>")
        return "<br>".join(items)

    @staticmethod
    def grid(pairs):
        rows = "".join(f"<dt>{esc(k)}</dt><dd>{v}</dd>" for k, v in pairs if v not in (None, "", "None"))
        return f'<dl class="grid">{rows}</dl>' if rows else ""

    @staticmethod
    def ul(items):
        items = [i for i in items if i]
        return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>" if items else ""

    @staticmethod
    def empty(what):
        return f'<p class="muted">No {what} in this pack yet.</p>'

    def interview(self):
        iv = self.d.get("interview") or {}
        when = " ".join(str(iv.get(k)) for k in ("date", "time", "timezone") if iv.get(k))
        mins = f"{iv['duration_minutes']} minutes" if iv.get("duration_minutes") else ""
        top = self.grid([("When", esc(when)), ("How long", esc(mins)), ("Stage", word(iv.get("stage"))),
                         ("Led by", word(iv.get("kind"))), ("Format", word(iv.get("format"))),
                         ("Language", esc(iv.get("language"))), ("Invitation", esc(iv.get("invitation")))])
        key = (f'<div class="card key"><p><b>What they are testing:</b> {esc(iv.get("what_is_tested"))}</p>'
               f'<p><b>Lead with:</b> {esc(iv.get("lead_with"))}</p></div>')
        return top + key

    def company(self):
        c = self.d.get("company") or {}
        site = f'<a href="{safe_href(c["website"])}">{esc(c["website"])}</a>' if c.get("website") else ""
        out = self.grid([("Website", site), ("Headquarters", esc(c.get("hq"))),
                         ("Countries", esc(", ".join(map(str, as_list(c.get("countries")))))),
                         ("People", esc(c.get("size"))), ("Founded", esc(c.get("founded"))),
                         ("Ownership", esc(c.get("ownership"))),
                         ("How it makes money", esc(c.get("business_model"))),
                         ("Products", esc(", ".join(map(str, as_list(c.get("products")))))),
                         ("Customers", esc(", ".join(map(str, as_list(c.get("customers")))))),
                         ("Competitors", esc(", ".join(map(str, as_list(c.get("competitors")))))),
                         ("Sources", self.cite(c.get("sources")))])
        nums = as_list(c.get("key_numbers"))
        if nums:
            out += "<h3>Numbers not to fumble</h3><table><tr><th>What</th><th>Number</th><th>As of</th><th>Source</th></tr>"
            out += "".join(f"<tr><td>{esc(n.get('label'))}</td><td><b>{esc(n.get('value'))}</b></td>"
                           f"<td>{esc(n.get('as_of'))}</td><td>{self.cite(n.get('source'))}</td></tr>" for n in nums)
            out += "</table>"
        news = as_list(c.get("recent_news"))
        if news:
            out += "<h3>Recent news</h3>" + "".join(
                f'<div class="card"><p><b>{esc(n.get("date"))}</b> {esc(n.get("headline"))} {self.cite(n.get("source"))}</p>'
                f'<p class="muted">Why it matters: {esc(n.get("why_it_matters"))}</p></div>' for n in news)
        vals = as_list(c.get("values_or_culture"))
        if vals:
            out += "<h3>Culture, in their words</h3>" + self.ul([f"&ldquo;{esc(v)}&rdquo;" for v in vals])
        if c.get("careers_page"):
            out += f'<p class="small">Careers page: <a href="{safe_href(c["careers_page"])}">{esc(c["careers_page"])}</a></p>'
        return out

    def role(self):
        r = self.d.get("role") or {}
        link = f'<a href="{safe_href(r["posting_url"])}">{esc(r["posting_url"])}</a>' if r.get("posting_url") else ""
        out = self.grid([("Title", esc(r.get("title"))), ("Team", esc(r.get("team"))),
                         ("Location", esc(r.get("location"))), ("Work model", esc(r.get("work_model"))),
                         ("Posting", link), ("Saved copy", esc(r.get("posting_saved")))])
        band = r.get("pay_band") or {}
        if band:
            if band.get("published"):
                txt = f"{esc(band.get('min'))} to {esc(band.get('max'))} {esc(band.get('currency'))} per {esc(band.get('period') or 'year')} {self.cite(band.get('source'))}"
            else:
                txt = "No pay band published."
            out += f"<p><b>Pay band:</b> {txt}</p>"
        tasks = as_list(r.get("tasks"))
        if tasks:
            out += "<h3>The work, line by line</h3><div class=\"scroll\"><table><tr><th>Task in the posting</th><th>Your evidence</th></tr>"
            for t in tasks:
                flag = ' <span class="tag gap">hardest for you</span>' if t.get("hardest") else ""
                out += f"<tr><td>{esc(t.get('text'))}{flag}</td><td class=\"ev\">{self.ev(t.get('evidence')) or 'none yet'}</td></tr>"
            out += "</table></div>"
        reqs = as_list(r.get("requirements"))
        if reqs:
            out += "<h3>What they ask for</h3><div class=\"scroll\"><table><tr><th>Requirement</th><th>Must</th><th>Match</th><th>Your evidence</th></tr>"
            for q in reqs:
                m = str(q.get("match") or "gap")
                out += (f"<tr><td>{esc(q.get('text'))}</td><td>{'yes' if q.get('must') else 'nice to have'}</td>"
                        f"<td><span class=\"tag {esc(m)}\">{esc(m)}</span></td><td class=\"ev\">{self.ev(q.get('evidence')) or 'none'}</td></tr>")
            out += "</table></div>"
        kw = as_list(r.get("keywords"))
        if kw:
            out += f"<p><b>Words to use naturally:</b> {esc(', '.join(map(str, kw)))}</p>"
        return out

    def interviewers(self):
        people = as_list(self.d.get("interviewers"))
        if not people:
            return self.empty("interviewer names")
        out = ""
        for p in people:
            head = f"{esc(p.get('name') or 'Name not given')}, {esc(p.get('title') or 'title not found')}"
            found = "" if p.get("found") else ' <span class="tag gap">not found online</span>'
            prof = f'<a href="{safe_href(p["profile_url"])}">profile</a>' if p.get("profile_url") else ""
            ground = []
            for g in as_list(p.get("common_ground")):
                ground.append(f"{esc(g.get('text'))} <span class=\"muted\">({esc(', '.join(map(str, as_list(g.get('facts_used')))))})</span>"
                              if isinstance(g, dict) else esc(g))
            posts = [f"{esc(x.get('date'))}: {esc(x.get('topic'))} {self.cite(x.get('source'))}" for x in as_list(p.get("recent_public_posts"))]
            out += (f'<div class="card"><h3>{head}{found}</h3>'
                    + self.grid([("Role in this interview", word(p.get("function"))), ("Background", esc(p.get("background"))),
                                 ("What they test", esc(p.get("what_they_test"))), ("Lead with", esc(p.get("lead_with"))),
                                 ("Common ground", "<br>".join(ground)), ("Recent posts", "<br>".join(posts)),
                                 ("Profile", prof), ("Sources", self.cite(p.get("sources")))])
                    + "</div>")
        return out

    def opening(self):
        oa = self.d.get("opening_answer") or {}
        out = ""
        if oa.get("text"):
            out += (f'<div class="say">{esc(oa["text"])}</div>'
                    f'<p class="ev">About {esc(oa.get("seconds"))} seconds. Built from: {self.ev(oa.get("facts_used"))}</p>')
        for c in as_list(self.d.get("evidence_cards")):
            out += (f'<div class="card" id="card-{esc(c.get("id"))}"><h3>{esc(c.get("title"))} <span class="muted small">({esc(c.get("id"))})</span></h3>'
                    + self.grid([("Situation", esc(c.get("situation"))), ("What you did", esc(c.get("action"))),
                                 ("Result", esc(c.get("result"))),
                                 ("Fits the tasks", esc(", ".join(map(str, as_list(c.get("fits_tasks")))))),
                                 ("Facts", self.ev(c.get("facts_used")))]) + "</div>")
        return out or self.empty("opening answer")

    def questions(self):
        qs = as_list(self.d.get("likely_questions"))
        out = ""
        for i, q in enumerate(qs, 1):
            card = f' Use card <a href="#card-{esc(q["card"])}">{esc(q["card"])}</a>.' if q.get("card") else ""
            out += (f'<div class="card"><h3>{i}. {esc(q.get("question"))}</h3>'
                    f'<p class="muted small">Why they will ask: {esc(q.get("why_likely"))}</p>'
                    + self.ul([esc(x) for x in as_list(q.get("answer_outline"))])
                    + f'<p class="ev">About {esc(q.get("seconds"))} seconds.{card} Facts: {self.ev(q.get("facts_used")) or "none"}</p></div>')
        return out or self.empty("likely questions")

    def gaps(self):
        out = ""
        for g in as_list(self.d.get("honest_gaps")):
            out += (f'<div class="card warn"><h3>{esc(g.get("gap"))}</h3>'
                    + self.grid([("Say it plainly", esc(g.get("name_it"))), ("What you can do instead", esc(g.get("instead"))),
                                 ("How you would close it", esc(g.get("close_it")))]) + "</div>")
        bad = as_list(self.d.get("things_not_to_say"))
        if bad:
            out += "<h3>Things not to say</h3><table><tr><th>Do not say</th><th>Why</th><th>Say instead</th></tr>"
            out += "".join(f"<tr><td>&ldquo;{esc(b.get('phrase'))}&rdquo;</td><td>{esc(b.get('why'))}</td><td>{esc(b.get('say_instead'))}</td></tr>" for b in bad)
            out += "</table>"
        return out or self.empty("gaps")

    def ask(self):
        qs = as_list(self.d.get("questions_to_ask"))
        if not qs:
            return self.empty("questions to ask")
        return "<ol>" + "".join(f"<li><b>{esc(q.get('question'))}</b><br><span class=\"muted small\">For {esc(q.get('for_whom'))}. {esc(q.get('why'))}</span></li>" for q in qs) + "</ol>"

    def money(self):
        m = self.d.get("money") or {}
        if not m:
            return self.empty("pay notes")
        cur, per = esc(m.get("currency")), esc(m.get("period") or "year")
        num = lambda k: f"{esc(m.get(k))} {cur} per {per}" if m.get(k) not in (None, "") else ""  # noqa: E731
        out = ""
        if m.get("sentence_to_say"):
            out += f'<p>The number to say, then stop talking:</p><div class="say">{esc(m["sentence_to_say"])}</div>'
        out += self.grid([("Your ask", f"<b>{num('ask')}</b>"), ("Your floor", num("floor")), ("Ceiling", num("ceiling")),
                          ("Country average", esc(m.get("country_average"))), ("Posting says", esc(m.get("posting_says"))),
                          ("Company signal", esc(m.get("company_signal"))),
                          ("If they ask first", esc(m.get("deflection"))),
                          ("Cost of a low number", esc(m.get("cost_of_a_low_number"))),
                          ("Sources", self.cite(m.get("sources")))])
        return out

    def logistics(self):
        lg = self.d.get("logistics") or {}
        af = self.d.get("after") or {}
        jl = str(lg.get("join_link_or_address") or "")
        jl_html = f'<a href="{safe_href(jl)}">{esc(jl)}</a>' if jl.startswith("http") else esc(jl)
        tech = lg.get("tech_check")
        tech_html = esc(", ".join(f"{k}: {v}" for k, v in tech.items())) if isinstance(tech, dict) else esc(", ".join(map(str, as_list(tech))))
        out = self.grid([("Join link or address", jl_html), ("Travel", esc(f"{lg['travel_minutes']} minutes" if lg.get("travel_minutes") else "")),
                         ("Be ready by", esc(lg.get("arrive_by"))), ("Bring", esc(", ".join(map(str, as_list(lg.get("bring")))))),
                         ("Dress", esc(lg.get("dress"))), ("Tech check", tech_html),
                         ("Have open", esc(", ".join(map(str, as_list(lg.get("documents")))))),
                         ("If something goes wrong", esc(lg.get("contact_for_problems")))])
        if af:
            out += "<h3>After the interview</h3>"
            if af.get("thank_you_draft"):
                out += f'<p>Thank-you note. A draft: you send it yourself.</p><div class="card">{esc(af["thank_you_draft"])}</div>'
            out += self.grid([("Send by", esc(af.get("send_by"))), ("Follow up on", esc(af.get("follow_up_on")))])
        return out or self.empty("logistics")

    def sources(self):
        srcs = as_list(self.d.get("sources"))
        if not srcs:
            return self.empty("sources")
        return "<ol class=\"small\">" + "".join(
            f'<li id="src-{esc(s.get("id"))}">{esc(s.get("title"))} <span class="muted">({esc(s.get("kind"))}, read {esc(s.get("accessed"))})</span><br>'
            f'<a href="{safe_href(s.get("url"))}">{esc(s.get("url"))}</a></li>' for s in srcs) + "</ol>"

    def posting(self):
        t = (self.d.get("role") or {}).get("posting_text")
        return f'<div class="posting">{esc(t)}</div>' if t else self.empty("saved posting text")


SECTIONS = (
    ("interview", "The interview", Page.interview),
    ("company", "The company", Page.company),
    ("role", "The role and the posting, line by line", Page.role),
    ("people", "Who you will meet", Page.interviewers),
    ("opening", "Your opening answer and your three stories", Page.opening),
    ("questions", "Likely questions and how to answer", Page.questions),
    ("gaps", "Honest gaps", Page.gaps),
    ("ask", "Questions to ask them", Page.ask),
    ("money", "Pay", Page.money),
    ("logistics", "Logistics", Page.logistics),
    ("posting", "The posting, as saved", Page.posting),
    ("sources", "Sources", Page.sources),
)


def check_badges(fails):
    tags = "".join(f'<span class="tag {"strong" if not v else "gap"}">{esc(k)}: {"pass" if not v else "FAIL"}</span>'
                   for k, v in fails.items())
    note = ""
    if any(fails.values()):
        note = '<p class="gap small"><b>Not ready.</b> A check failed. Fix the text in dossier.json and run dossier.py again.</p>'
    return f'<div class="checks">{tags}</div>{note}'


def render_html(d, facts, cfg, fails):
    page = Page(d, facts)
    c, r = d.get("company") or {}, d.get("role") or {}
    title = f"Interview prep: {c.get('name', '')}, {r.get('title', '')}"
    who = (facts.get("identity") or {}).get("preferred_name") or ((cfg or {}).get("owner") or {}).get("preferred_name") or "the owner"
    toc = '<ul class="toc">' + "".join(f'<li><a href="#{a}">{esc(h)}</a></li>' for a, h, _ in SECTIONS) + "</ul>"
    body = toc + "".join(f'<section id="{a}"><h2>{esc(h)}</h2>{fn(page)}</section>' for a, h, fn in SECTIONS)
    name = str(((cfg or {}).get("system_name")) or "Ledge")
    tpl = TEMPLATE.read_text(encoding="utf-8")
    fills = {"{{LANG}}": esc(d.get("language") or "en"), "{{TITLE}}": esc(title),
             "{{SUBTITLE}}": esc(f"For {who}. Built {d.get('built_on') or date.today().isoformat()}. Pack {d.get('slug', '')}."),
             "{{CHECKS}}": check_badges(fails), "{{BODY}}": body,
             "{{FOOTER}}": esc(f"Built by {name} from facts.json and the sources listed. Every claim about you comes from a verified fact.")}
    for k, v in fills.items():
        if k not in tpl:
            raise ValueError(f"{TEMPLATE} has no {k} placeholder")
        tpl = tpl.replace(k, v)
    return tpl


def find_browser():
    pick = os.environ.get("LEDGE_CHROME", "").strip()
    if pick:
        return pick if os.access(pick, os.X_OK) else None
    for p in CHROME_PATHS:
        if os.access(p, os.X_OK):
            return p
    for n in CHROME_NAMES:
        if shutil.which(n):
            return shutil.which(n)
    return None


def write_pdf(html_path, pdf_path):
    """Returns (True, how) or (False, why). Prints to a new file first, so an old PDF never counts as written."""
    fresh = pdf_path.with_name("dossier.pdf.writing")
    browser = find_browser()
    if browser:
        profile = tempfile.mkdtemp(prefix="ledge-dossier-chrome-")  # never the owner's own browser profile
        cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               "--use-mock-keychain",  # a temp profile must never ask macOS Keychain (that prompt hangs the run)
               f"--user-data-dir={profile}", "--no-pdf-header-footer", f"--print-to-pdf={fresh}",
               html_path.as_uri()]
        try:
            subprocess.run(cmd, capture_output=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as e:
            return False, f"the browser at {browser} failed: {e}"
        if fresh.is_file() and fresh.read_bytes()[:5] == b"%PDF-":
            os.replace(fresh, pdf_path)
            return True, f"printed by {Path(browser).name} (headless)"
        return False, f"the browser at {browser} ran but wrote no PDF"
    try:
        import weasyprint  # optional, only when no browser is installed
    except ImportError:
        return False, ("no Chromium browser and no weasyprint. Install Google Chrome, or run "
                       "python3 -m pip install weasyprint, or set LEDGE_CHROME to a Chromium browser program")
    weasyprint.HTML(filename=str(html_path)).write_pdf(str(fresh))
    if not fresh.is_file():
        return False, "weasyprint wrote no PDF"
    os.replace(fresh, pdf_path)
    return True, "printed by weasyprint"


def main(argv):
    if len(argv) != 2 or not SLUG_RE.fullmatch(argv[1]):
        print("Usage: python3 02_ENGINE/dossier.py <slug>   (slug: lower case letters, digits and hyphens)", file=sys.stderr)
        return 2
    slug = argv[1]
    if ledgecfg.stopped():
        print(f"STOPPED: {ledgecfg.path(ledgecfg.STOP_NAME)} exists. Nothing is built until the owner moves it away.")
        return 2
    folder = ledgecfg.path("05_OUTPUT", "dossiers", slug)
    src = folder / "dossier.json"
    try:
        d = json.loads(src.read_text(encoding="utf-8"))
        facts = ledgecfg.facts()
    except (OSError, ValueError) as e:
        print(f"Cannot build the pack: {e}", file=sys.stderr)
        return 2
    try:
        cfg = ledgecfg.config()
    except (OSError, ValueError) as e:
        print(f"Note: {e}", file=sys.stderr)
        cfg = None
    if not isinstance(d, dict) or d.get("schema_version") != 1:
        print(f"{src} is not a schema_version 1 dossier (install/DOSSIER-SCHEMA.md)", file=sys.stderr)
        return 2
    need = [k for k, v in (("company.name", (d.get("company") or {}).get("name")),
                           ("role.title", (d.get("role") or {}).get("title")),
                           ("interview.stage", (d.get("interview") or {}).get("stage"))) if not v]
    if need:
        print(f"{src} is missing: {', '.join(need)}", file=sys.stderr)
        return 2
    if d.get("slug") and d["slug"] != slug:
        print(f"{src} says slug {d['slug']}, but it sits in the folder {slug}", file=sys.stderr)
        return 2

    fails = run_checks(d, facts, cfg)
    html_path, pdf_path = folder / "dossier.html", folder / "dossier.pdf"
    html_path.write_text(render_html(d, facts, cfg, fails), encoding="utf-8")
    fails["html_written"] = [] if html_path.is_file() else ["dossier.html was not written"]
    ok, how = write_pdf(html_path, pdf_path)
    fails["pdf_written"] = [] if ok else [how]

    d["checks"] = {k: not v for k, v in fails.items()}
    tmp = src.with_name("dossier.json.writing")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, src)

    for k, v in fails.items():
        print(("PASS " if not v else "FAIL ") + k)
        for line in v:
            print("     " + line)
    print(f"HTML: {html_path}")
    print(f"PDF:  {pdf_path if ok else 'not written'} ({how})")
    return 1 if any(fails.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
