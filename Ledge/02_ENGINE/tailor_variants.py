#!/usr/bin/env python3
"""tailor_variants.py: the mechanics of a CV tailored to one posting, from the owner's verified facts only.

The judgment (which lines fit this posting) belongs to FORGE, following 10_PLAYBOOKS/cv-tailor.md. This script
does the mechanics and refuses any plan that brings in text, a line that is not verified, or a line with no source.
A plan holds ids from 01_PROFILE/facts.json, never text. Tailoring adds no new words.

Steps (run from anywhere; paths come from LEDGE_HOME through 07_OPS/ledgecfg.py):
  1. pool     python3 02_ENGINE/tailor_variants.py pool --company "Example GmbH" --role "Data Analyst" \
                  --ad 06_RESEARCH/postings/example-gmbh.txt --country GB [--track A] [--slug example-gmbh]
              picks the track (pick_fair_variant.py), loads the norms for the country, ranks every verified line
              against the ad and writes 02_ENGINE/entries/<slug>.auto.json: a first plan plus every candidate id
              with the ad words it shares. The .auto.json file is a machine draft and is rewritten on each pool.
  2. plan     FORGE copies <slug>.auto.json to 02_ENGINE/entries/<slug>.json and edits it. Ids only.
  3. check    python3 02_ENGINE/tailor_variants.py check --slug <slug>
              every id exists, is verified and has a source; nothing twice; no fact printed twice in two
              wordings; languages and education never cut; summary only where the norms allow one; the
              availability kind has a line in facts. Exit 0 PASS, 1 FAIL, 2 cannot run.
  4. resolve  python3 02_ENGINE/tailor_variants.py resolve --slug <slug>
              runs check, then writes 02_ENGINE/entries/<slug>.resolved.json: the CV content with its text, in
              the section order of the norms file, for the renderer and cv_gate. It never overwrites: a second
              resolve of the same slug writes <slug>.resolved-2.json and so on.
Rendering, the PNG look, source_check.py, the HR panel and cv_gate follow in 10_PLAYBOOKS/cv-tailor.md.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "07_OPS"))
sys.path.insert(0, HERE)
import ledgecfg  # noqa: E402
import pick_fair_variant as P  # noqa: E402

SECTIONS = ("experience", "projects", "leadership")    # entries with bullets
FLAT = ("education", "certifications", "skills")       # entries chosen whole
MAX_BULLETS = 4
STOP = set("""about above after again also among and any are been before being both but can could does doing each
from have having here into its just more most must only other our out over same should some such than that the their
them then there these they this those through very was were what when where which while who will with within would
your you work working team teams role help support including ensure across daily strong high new based level""".split())


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-") or "posting"


def words(t):
    return {w for w in re.findall(r"[a-z][a-z0-9&+#-]{2,}", (t or "").lower()) if w not in STOP}


def _ok(x):
    return isinstance(x, dict) and x.get("verified") is True and bool(str(x.get("source") or "").strip())


def eligible(facts):
    """{id: {"section", "entry", "text", "tags"}} for every line the engine may print, and nothing else."""
    out = {}
    for sec in SECTIONS:
        for e in facts.get(sec) or []:
            if not _ok(e):
                continue
            out[e["id"]] = {"section": sec, "entry": None, "text": "", "tags": []}
            for b in e.get("bullets") or []:
                if _ok(b) and b.get("id"):
                    out[b["id"]] = {"section": sec, "entry": e["id"], "text": b.get("text", ""), "tags": b.get("tags") or []}
    for sec in FLAT:
        for e in facts.get(sec) or []:
            if _ok(e) and e.get("id"):
                text = e.get("text") or " ".join(str(e.get(k, "")) for k in ("degree", "field", "org", "name", "issuer"))
                out[e["id"]] = {"section": sec, "entry": None, "text": text, "tags": e.get("tags") or []}
    return out


def all_ids(facts):
    ids = set()
    for sec in SECTIONS + FLAT:
        for e in facts.get(sec) or []:
            if isinstance(e, dict) and e.get("id"):
                ids.add(e["id"])
                ids.update(b.get("id") for b in e.get("bullets") or [] if isinstance(b, dict))
    return ids


def match(item, adw):
    return sorted((words(item["text"]) | {t.lower() for t in item["tags"]}) & adw)


def same_fact(a, b):
    """One fact worded two ways: at least 40 per cent of the shorter line's content words shared."""
    wa, wb = words(a), words(b)
    return bool(wa and wb) and len(wa & wb) / min(len(wa), len(wb)) >= 0.4


def norms_for(cc):
    n = ledgecfg.country_norms(cc)
    if n.get("status") == "stub":
        raise LookupError(f"the norms for {cc} are a stub. Ask ATLAS to research them before any CV is built.")
    return n


def summary_allowed(norms, lang):
    rule = norms.get("summary", "optional")
    for v in norms.get("variants") or []:
        if (v.get("when") or {}).get("cv_language") == lang and "summary" in (v.get("overrides") or {}):
            rule = v["overrides"]["summary"]
    return rule not in ("never", "omit")


def auto_plan(facts, cfg, company, role, ad, cc, track_id=None, slug=None):
    if track_id:
        t = next((x for x in cfg.get("tracks") or [] if x.get("id") == track_id), None)
        if t is None:
            raise ValueError(f"track {track_id!r} is not in the config")
        why = "given"
    else:
        t, why = P.pick(cfg, company, role, ad, cc)
    norms = norms_for(cc)
    kind, line, awhy = P.avail_for(facts, t.get("kind"))
    lang = (norms.get("cv_language") or {}).get("expected", ["en"])[0]
    if lang != "en" and (norms.get("cv_language") or {}).get("english_ok") in ("yes", "if_posting_in_english"):
        lang = "en"
    el = eligible(facts)
    adw = words(ad) | words(role)
    cands = [{"id": i, "section": v["section"], "entry": v["entry"], "match": match(v, adw)} for i, v in el.items()]
    plan = {"company": company, "role": role, "slug": slug or slugify(company + " " + role), "country": cc,
            "track": t["id"], "why_track": why, "avail_kind": kind, "avail_line": line, "why_avail": awhy,
            "cv_language": lang, "summary": summary_allowed(norms, lang) and _ok(facts.get("summary")),
            "sections": {}, "note": ["auto plan: bullets ranked by words shared with the ad. FORGE judges it (cv-tailor.md)."]}
    for sec in SECTIONS:
        ents = []
        for e in facts.get(sec) or []:
            if e.get("id") not in el:
                continue
            bs = sorted((c for c in cands if c["entry"] == e["id"]), key=lambda c: -len(c["match"]))
            chosen = []
            for c in bs:
                if len(chosen) < MAX_BULLETS and not any(same_fact(el[c["id"]]["text"], el[x]["text"]) for x in chosen):
                    chosen.append(c["id"])
            if sec == "experience" or any(c["match"] for c in bs):
                ents.append({"id": e["id"], "bullets": chosen})
        if sec != "experience" and not ents:
            first = next((e for e in facts.get(sec) or [] if e.get("id") in el), None)
            if first:
                ents.append({"id": first["id"], "bullets": [c["id"] for c in cands if c["entry"] == first["id"]][:MAX_BULLETS]})
        plan["sections"][sec] = ents
    for sec in FLAT:
        plan["sections"][sec] = [c["id"] for c in sorted((c for c in cands if c["section"] == sec), key=lambda c: -len(c["match"]))]
    plan["candidates"] = cands
    return plan


def validate(plan, facts, cfg):
    """A list of plain error lines. Empty means PASS."""
    errs = []
    for k in ("company", "role", "country", "track", "avail_kind", "sections"):
        if not plan.get(k):
            errs.append(f"the plan has no {k!r}")
    if errs:
        return errs
    if '"text":' in json.dumps({k: v for k, v in plan.items() if k not in ("note", "candidates")}):
        errs.append("the plan carries a 'text' key. A plan holds ids only; tailoring adds no new words.")
    t = next((x for x in cfg.get("tracks") or [] if x.get("id") == plan["track"]), None)
    if t is None:
        errs.append(f"track {plan['track']!r} is not in the config")
    try:
        norms = norms_for(plan["country"])
    except (LookupError, ValueError) as e:
        return errs + [str(e)]
    try:
        kind, line, _ = P.avail_for(facts, plan["avail_kind"])
        if kind != plan["avail_kind"] and plan["avail_kind"] != (t or {}).get("kind"):
            errs.append(f"avail_kind {plan['avail_kind']!r} has no line in facts and is not the track's kind")
    except ValueError as e:
        errs.append(str(e))
    lang = plan.get("cv_language", "en")
    cl = norms.get("cv_language") or {}
    if lang not in (cl.get("expected") or []) and not (lang == "en" and cl.get("english_ok") != "no"):
        errs.append(f"cv_language {lang!r} is not one the {plan['country']} norms accept ({cl.get('expected')})")
    if plan.get("summary") and not summary_allowed(norms, lang):
        errs.append(f"the {plan['country']} norms leave the summary out; set summary to false")
    if plan.get("summary") and not _ok(facts.get("summary")):
        errs.append("facts.summary is not verified with a source")
    el, known, seen = eligible(facts), all_ids(facts), set()

    def use(i, sec, entry=None):
        if i not in known:
            errs.append(f"{i!r} is not an id in facts.json")
        elif i not in el:
            errs.append(f"{i!r} is not verified or has no source, so it never reaches a CV")
        elif el[i]["section"] != sec or el[i]["entry"] != entry:
            errs.append(f"{i!r} does not belong under {entry or sec}")
        if i in seen:
            errs.append(f"{i!r} appears twice")
        seen.add(i)

    secs = plan["sections"]
    for sec in SECTIONS:
        for e in secs.get(sec) or []:
            use(e.get("id"), sec)
            bs = e.get("bullets") or []
            for b in bs:
                use(b, sec, e.get("id"))
            tx = [el[b]["text"] for b in bs if b in el]
            for i in range(len(tx)):
                for j in range(i + 1, len(tx)):
                    if same_fact(tx[i], tx[j]):
                        errs.append(f"one fact twice in two wordings: {tx[i][:50]!r} / {tx[j][:50]!r}")
    for sec in FLAT:
        for i in secs.get(sec) or []:
            use(i, sec)
    for k in secs:
        if k not in SECTIONS + FLAT:
            errs.append(f"unknown section {k!r}")
    if any(e.get("id") in el for e in facts.get("education") or []) and not secs.get("education"):
        errs.append("education is never cut")
    return sorted(set(errs), key=errs.index)


def resolve(plan, facts):
    """The CV content with text, in the norms' section order. Run only after validate() is empty."""
    norms = norms_for(plan["country"])
    by_id = {}
    for sec in SECTIONS + FLAT:
        for e in facts.get(sec) or []:
            by_id[e["id"]] = e
            for b in e.get("bullets") or []:
                by_id[b["id"]] = b
    secs = {}
    for sec in SECTIONS:
        secs[sec] = [dict({k: v for k, v in by_id[e["id"]].items() if k not in ("bullets", "source", "verified", "verified_on", "note")},
                          bullets=[by_id[b]["text"] for b in e.get("bullets") or []]) for e in plan["sections"].get(sec) or []]
    for sec in FLAT:
        secs[sec] = [{k: v for k, v in by_id[i].items() if k not in ("source", "verified", "verified_on", "note", "evidence")}
                     for i in plan["sections"].get(sec) or []]
    secs["languages"] = [x.get("as_written") for x in facts.get("languages") or [] if _ok(x)]
    _, line, _ = P.avail_for(facts, plan["avail_kind"])
    return {"company": plan["company"], "role": plan["role"], "slug": plan["slug"], "country": plan["country"],
            "track": plan["track"], "cv_language": plan.get("cv_language", "en"),
            "section_order": norms.get("section_order"), "paper": norms.get("paper"),
            "summary": facts["summary"]["text"] if plan.get("summary") else "", "availability": line,
            "sections": secs, "from_plan": f"02_ENGINE/entries/{plan['slug']}.json"}


def _entries(*parts):
    return ledgecfg.path("02_ENGINE", "entries", *parts)


def _load(slug):
    p = _entries(f"{slug}.json")
    if not p.is_file():
        raise FileNotFoundError(f"{p} does not exist. Copy {slug}.auto.json to {slug}.json and judge it first.")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def cmd_pool(a):
    with open(a.ad, encoding="utf-8", errors="replace") as f:
        ad = f.read()
    plan = auto_plan(ledgecfg.facts(), ledgecfg.config(), a.company, a.role, ad, a.country.upper(), a.track, a.slug)
    p = _entries(f"{plan['slug']}.auto.json")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"track {plan['track']} ({plan['why_track']})\navail {plan['avail_kind']}: {plan['avail_line']}")
    print(f"plan  {p}\nnext  copy it to {plan['slug']}.json, judge it (10_PLAYBOOKS/cv-tailor.md), then: check --slug {plan['slug']}")
    return 0


def cmd_check(a):
    errs = validate(_load(a.slug), ledgecfg.facts(), ledgecfg.config())
    for e in errs:
        print("FAIL  " + e)
    print("PASS  plan " + a.slug if not errs else f"PLAN REFUSED: {len(errs)} problem(s)")
    return 1 if errs else 0


def cmd_resolve(a):
    plan, facts = _load(a.slug), ledgecfg.facts()
    errs = validate(plan, facts, ledgecfg.config())
    if errs:
        for e in errs:
            print("FAIL  " + e)
        print("PLAN REFUSED. Nothing was written.")
        return 1
    n, p = 1, _entries(f"{a.slug}.resolved.json")
    while p.exists():
        n += 1
        p = _entries(f"{a.slug}.resolved-{n}.json")
    with open(p, "x", encoding="utf-8") as f:
        f.write(json.dumps(resolve(plan, facts), indent=1, ensure_ascii=False) + "\n")
    print(f"PASS  resolved {p}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("pool")
    p1.add_argument("--company", required=True)
    p1.add_argument("--role", required=True)
    p1.add_argument("--ad", required=True)
    p1.add_argument("--country", required=True, help="two-letter code of the posting's country")
    p1.add_argument("--track")
    p1.add_argument("--slug")
    for name in ("check", "resolve"):
        sub.add_parser(name).add_argument("--slug", required=True)
    a = ap.parse_args()
    try:
        return {"pool": cmd_pool, "check": cmd_check, "resolve": cmd_resolve}[a.cmd](a)
    except (ValueError, LookupError, FileNotFoundError) as e:
        print(f"CANNOT RUN: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
