#!/usr/bin/env python3
"""tailoring.py: the per-posting plan. Chooses and orders verified fact lines by id. Never writes text.

The rule that matters most (10_PLAYBOOKS/cv-tailor.md): tailoring adds no new text. A plan names
line ids from 01_PROFILE/facts.json; the renderer prints those lines exactly as written there.

ONE FILE PER APPLICATION: 02_ENGINE/entries/<slug>.json. FORGE edits that file and nothing else.
Shape (every key but company is optional; an absent section is left off the CV):
  {
    "company": "Example GmbH",
    "role": "Product Analyst",
    "country": "NL",                      the posting's country (ISO 3166-1); build.py can override
    "kind": "full-time",                  picks facts.availability.lines[kind], else "default"
    "cv_language": "en", "posting_language": "en",
    "employer_type": "corporate",         startup, corporate, public, academic (norms variants)
    "target_title": "",                   only printed where the norms order has target_title
    "summary": true,                      print facts.summary where the norms allow one
    "experience":   [{"id": "exp.example-gmbh", "bullets": ["exp.example-gmbh.1", "exp.example-gmbh.2"]}],
    "education":    [{"id": "edu.example-university", "bullets": ["edu.example-university.1"]}],
    "projects":     [{"id": "proj.demand-forecast", "bullets": ["proj.demand-forecast.1"]}],
    "leadership":   [],
    "certifications": ["cert.sql-example"],
    "skills":       ["skill.data", "skill.tools"],
    "languages":    true,                 true = every verified language, or a list of language names
    "interests":    true,
    "references":   [],                   names from facts.references, only where norms say name_referees
    "cut_order":    ["exp.sample-logistics.1"],   what goes first if the page runs long (bullet or entry ids)
    "note":         {"exp.example-gmbh.1": "answers the must-have: SQL reporting"}
  }

Run it (from the Ledge folder)
  python3 -B 02_ENGINE/tailoring.py pool --posting 06_RESEARCH/postings/<slug>.txt --slug <slug> \\
        --company "Example GmbH" --country NL [--kind full-time] [--out <path>]
      ranks every verified line against the posting and writes a FIRST plan to entries/<slug>.json
      (never over an existing file). It also prints the posting words no verified line answers:
      those are gaps, never something to claim.
  python3 -B 02_ENGINE/tailoring.py check <slug>
      every id exists, is verified, has a source, and sits under the entry it is listed with.
  python3 -B 02_ENGINE/tailoring.py --self-test

Exit codes: 0 fine, 1 the plan has problems, 2 cannot run.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "07_OPS"))
import ledgecfg  # noqa: E402
import facts as F  # noqa: E402

ENTRY_SECTIONS = ("experience", "education", "projects", "leadership")
ENTRIES_REL = ("02_ENGINE", "entries")
SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,80}$")
STOP = set("""a an and are as at be by for from has have in is it its of on or our the their this to was we
were will with you your who what when where which while all any can may must should would able also about
into more most other some such than that them they there these those than very via per not no yes etc
role team work working job candidate candidates experience years year strong good great new join us""".split())


class PlanError(Exception):
    pass


def plan_path(slug):
    if not SLUG_RE.match(str(slug)):
        raise PlanError(f"{slug!r} is not a usable slug: letters, digits, _ . - only")
    return ledgecfg.path(*ENTRIES_REL, f"{slug}.json")


def load_plan(slug):
    p = plan_path(slug)
    if not p.is_file():
        raise PlanError(f"no plan at {p}. Write it first (python3 02_ENGINE/tailoring.py pool ...).")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        raise PlanError(f"{p} is not valid JSON: {e}") from None


def check_plan(plan, facts):
    """A list of problems. Empty means every id the plan names may be printed."""
    idx = F.Index(facts)
    probs = []

    def need(i, kinds, where):
        o = idx.get(i)
        if o is None:
            probs.append(f"{where}: {i} is not an id in facts.json")
        elif idx.kind(i) not in kinds:
            probs.append(f"{where}: {i} is a {idx.kind(i)}, not a {'/'.join(kinds)}")
        elif not F.usable(o):
            probs.append(f"{where}: {i} is not verified or has no source; the engine refuses it")
        return o

    for sec in ENTRY_SECTIONS:
        items = plan.get(sec) or []
        if not isinstance(items, list):
            probs.append(f"{sec} must be a list")
            continue
        for it in items:
            if not isinstance(it, dict) or not it.get("id"):
                probs.append(f"{sec}: every item is {{\"id\": ..., \"bullets\": [...]}}")
                continue
            if need(it["id"], (sec,), sec) is None:
                continue
            for b in it.get("bullets") or []:
                if need(b, ("bullet",), it["id"]) is not None and idx.entry_of(b) != it["id"]:
                    probs.append(f"{it['id']}: bullet {b} belongs to {idx.entry_of(b)}, not to this entry")
    for i in plan.get("certifications") or []:
        need(i, ("certification",), "certifications")
    for i in plan.get("skills") or []:
        o = need(i, ("skill",), "skills")
        if o is not None and not [e for e in o.get("evidence") or [] if F.usable(idx.get(e))]:
            probs.append(f"skills: {i} has no verified evidence line, so it is never printed")
    langs = plan.get("languages")
    if isinstance(langs, list):
        have = {str(x.get("language", "")).lower(): x for x in facts.get("languages") or []}
        for name in langs:
            x = have.get(str(name).lower())
            if x is None:
                probs.append(f"languages: {name} is not in facts.json")
            elif not F.usable(x):
                probs.append(f"languages: {name} is not verified or has no source")
    for name in plan.get("references") or []:
        r = next((r for r in facts.get("references") or [] if r.get("name") == name), None)
        if r is None:
            probs.append(f"references: {name} is not in facts.json")
        elif r.get("consent_given") is not True:
            probs.append(f"references: {name} has not given consent; never named")
    if plan.get("summary") and not F.usable(facts.get("summary")):
        probs.append("summary: facts.summary is not verified or has no source")
    for i in plan.get("cut_order") or []:
        if idx.get(i) is None:
            probs.append(f"cut_order: {i} is not an id in facts.json")
    if plan.get("country") and not re.fullmatch(r"[A-Za-z]{2}", str(plan["country"])):
        probs.append(f"country {plan['country']!r} is not a two-letter code")
    return probs


def inside_home(p):
    """A path given on the command line, relative to the Ledge folder or absolute; refused outside it."""
    p = Path(p).expanduser()
    if not p.is_absolute():
        return ledgecfg.path(str(p))
    return ledgecfg.path(os.path.relpath(p.resolve(), ledgecfg.home()))


# ------------------------------------------------------------------ ranking a posting
def words(text):
    t = re.sub(r"[^\w+#./ -]", " ", str(text).lower())
    return [w.strip(".-/") for w in t.split() if w.strip(".-/") and w.strip(".-/") not in STOP and len(w.strip(".-/")) > 1]


def score_line(line, post_words, post_text):
    """Tags that the posting names count 3 each, other shared words 1 each."""
    s = 0.0
    for t in line.get("tags") or []:
        t = str(t).lower().strip()
        if t and re.search(r"(?<![\w])" + re.escape(t) + r"(?![\w])", post_text):
            s += 3
    s += len(set(words(line.get("text", ""))) & post_words)
    return s


def pool(facts, posting_text, company, country, kind=None, top_bullets=4):
    """A first plan, ranked by the posting. FORGE judges it before it is built."""
    post_text = " " + re.sub(r"\s+", " ", posting_text.lower()) + " "
    post_words = set(words(posting_text))
    plan = {"company": company, "country": country, "kind": kind or "default",
            "cv_language": "en", "posting_language": "en", "summary": True, "note": {}}
    scored = []
    for sec in ENTRY_SECTIONS:
        out = []
        for e in facts.get(sec) or []:
            if not F.usable(e):
                continue
            bl = [(score_line(b, post_words, post_text), n, b) for n, b in enumerate(e.get("bullets") or []) if F.usable(b)]
            bl.sort(key=lambda x: (-x[0], x[1]))
            keep = bl[:top_bullets] if sec in ("experience", "education") else [x for x in bl if x[0] > 0][:2]
            if sec in ("projects", "leadership") and not keep:
                continue
            out.append({"id": e["id"], "bullets": [b["id"] for _, _, b in keep]})
            for s, _, b in keep:
                scored.append((s, b["id"]))
                plan["note"][b["id"]] = f"score {s:g}" + (" (no posting word matched)" if s == 0 else "")
        plan[sec] = out
    plan["certifications"] = [c["id"] for c in facts.get("certifications") or [] if F.usable(c)]
    idx = F.Index(facts)
    plan["skills"] = [s["id"] for s in facts.get("skills") or []
                      if F.usable(s) and any(F.usable(idx.get(e)) for e in s.get("evidence") or [])]
    plan["languages"] = True
    plan["interests"] = True
    plan["references"] = []
    # Lowest score goes first; the line that answers the most is never the first cut.
    plan["cut_order"] = [i for _, i in sorted(scored, key=lambda x: x[0])]
    covered = set()
    for _, i in scored:
        o = idx.get(i)
        covered |= set(words(o.get("text", ""))) | {str(t).lower() for t in o.get("tags") or []}
    for s in facts.get("skills") or []:
        covered |= {str(x).lower() for x in s.get("items") or []}
    gaps = sorted(w for w in post_words if w not in covered and not w.isdigit())
    return plan, gaps


def _self_test():
    facts = {
        "summary": {"text": "x", "source": "a.md", "verified": True},
        "experience": [{"id": "exp.a", "source": "a.md", "verified": True, "bullets": [
            {"id": "exp.a.1", "text": "Built SQL reports for sales", "tags": ["sql"], "source": "a.md", "verified": True},
            {"id": "exp.a.2", "text": "Ran supplier calls", "tags": ["operations"], "source": "a.md", "verified": True},
            {"id": "exp.a.3", "text": "Cut costs by 40 per cent", "tags": ["sql"], "source": "", "verified": False}]}],
        "projects": [{"id": "proj.b", "source": "a.md", "verified": True, "bullets": [
            {"id": "proj.b.1", "text": "Forecast demand in Python", "tags": ["python"], "source": "a.md", "verified": True}]}],
        "skills": [{"id": "skill.s", "evidence": ["exp.a.1"], "source": "a.md", "verified": True},
                   {"id": "skill.none", "evidence": ["exp.a.3"], "source": "a.md", "verified": True}],
        "languages": [{"language": "English", "source": "a.md", "verified": True}],
    }
    checks = []
    plan, gaps = pool(facts, "We need SQL and Kubernetes for sales reporting.", "Example GmbH", "GB")
    checks.append(("pool ranks the SQL line first", plan["experience"][0]["bullets"][0] == "exp.a.1"))
    checks.append(("pool never picks an unverified line", "exp.a.3" not in json.dumps(plan["experience"])))
    checks.append(("pool drops a project that answers nothing", plan["projects"] == []))
    checks.append(("pool drops a skill with no verified evidence", plan["skills"] == ["skill.s"]))
    checks.append(("pool names the gap it cannot answer", "kubernetes" in gaps))
    checks.append(("pool cuts the weakest line first", plan["cut_order"][0] == "exp.a.2"))
    checks.append(("a pooled plan passes check_plan", check_plan(plan, facts) == []))
    bad = {"experience": [{"id": "exp.a", "bullets": ["exp.a.3", "proj.b.1", "exp.zz"]}], "skills": ["skill.none"],
           "languages": ["Klingon"]}
    probs = check_plan(bad, facts)
    checks.append(("check_plan refuses unverified, wrong-entry, unknown, no-evidence and unknown language (5)", len(probs) == 5))
    try:
        plan_path("../escape")
        checks.append(("a slug that climbs out is refused", False))
    except PlanError:
        checks.append(("a slug that climbs out is refused", True))
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    failed = sum(1 for _, ok in checks if not ok)
    print(f"{len(checks) - failed} of {len(checks)} checks passed")
    return 1 if failed else 0


def main(argv):
    if "--self-test" in argv:
        return _self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pool")
    p.add_argument("--posting", required=True)
    p.add_argument("--slug", required=True)
    p.add_argument("--company", required=True)
    p.add_argument("--country", required=True)
    p.add_argument("--kind")
    p.add_argument("--out")
    c = sub.add_parser("check")
    c.add_argument("slug")
    a = ap.parse_args(argv)
    try:
        facts = F.load()
    except (FileNotFoundError, ValueError) as e:
        print(f"CANNOT RUN: {e}")
        return 2
    try:
        if a.cmd == "check":
            probs = check_plan(load_plan(a.slug), facts)
            for x in probs:
                print("FAIL  " + x)
            print("PASS  every id in the plan may be printed" if not probs else f"{len(probs)} problem(s)")
            return 1 if probs else 0
        text = inside_home(a.posting).read_text(encoding="utf-8")
        plan, gaps = pool(facts, text, a.company, a.country.upper(), a.kind)
        out = inside_home(a.out) if a.out else plan_path(a.slug)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "x", encoding="utf-8") as fh:
            json.dump(plan, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        print(f"wrote the first plan: {out}")
        print("FORGE judges it against the posting before building: drop noise, write a note per choice.")
        if gaps:
            print("Posting words no verified line answers (gaps, NEVER claims): " + ", ".join(gaps[:40]))
        return 0
    except FileExistsError:
        print(f"NOT WRITTEN: {out} exists. A plan is never overwritten; edit it, or pass --out with a new name.")
        return 1
    except (PlanError, ValueError, OSError) as e:
        print(f"CANNOT RUN: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
