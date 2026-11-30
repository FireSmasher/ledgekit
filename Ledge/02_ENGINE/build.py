#!/usr/bin/env python3
"""build.py: builds the tailored CV for one posting, for the posting's country, and checks it.

  facts.json (what is true)  +  entries/<slug>.json (which lines, in what order)
  +  country_norms/<CC>.json (what this country expects)  ->  one PDF, checked before you see PASS.

Run it (from the Ledge folder)
  python3 -B 02_ENGINE/build.py <slug> --country NL
      [--lang en] [--posting-lang en] [--kind full-time] [--employer-type corporate]

  <slug>        the plan, 02_ENGINE/entries/<slug>.json (tailoring.py writes the first one)
  --country     the POSTING's country, ISO 3166-1 (GB, not UK). Falls back to the plan's "country".
  --lang        the language the CV is written in (default: the plan's cv_language, else en)
  --posting-lang  the posting's language (default: the plan's posting_language, else en)
  --kind        the track kind that picks the availability line (default: the plan's kind)

What it applies from the country norms, every time
  photo, date of birth, marital status, gender, nationality and work permit line, address detail,
  page limit (the stricter of the norms, early career aware, and config style.cv_pages), paper
  (A4 or Letter), section order (education first for students and new graduates where the norms
  say so), date format, summary and hobbies rules, grades rule, references rule, signature and
  "place, date" line, document name (file name and PDF title), CV language, and the norms'
  variants (local-language CV, employer type, seniority). A country with no norms file falls back
  to country_norms/GENERIC.json with a LOUD warning: the build is flagged, and cv_gate still
  refuses it until ATLAS writes the real file.

Output, never over an existing file (a rebuild is the next _vN):
  05_OUTPUT/tailored/<Owner>_<Doc>_<SLUG>_vN.pdf     the CV
  ...vN.build.json      what was printed, section by section (07_OPS/country_norms_check.py reads it)
  ...vN.verify.json     every check line and the result
  ...vN-1.png           an image of each page, to look at before anything else (02_ENGINE/pdfview.py)
  02_ENGINE/build_log.tsv   one line per build: when, slug, country, PASS or FAIL, file, bytes

Checks on the rendered PDF (a build that cannot be inspected never reports PASS)
  page count and paper size; smallest type; images only where the norms ask (photo, signature);
  every printed piece reads back from the PDF text (a missing glyph or a clipped line fails);
  every link is a live link; the owner's banned words and the AI tells (voice_check); raw markup
  on the page; page fill (over 97 per cent fails, under 80 warns); summary at most 75 words;
  no 6-word run repeated on the page; no line too wide; and the full country norms check.

Exit codes: 0 PASS. 1 FAIL (the file is kept as a record; do not send it). 2 cannot run (setup
fault, never a finding). 3 stopped to ask the owner: the norms expect a fact facts.json lacks.
"""
import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "07_OPS"))
import ledgecfg  # noqa: E402
import facts as F  # noqa: E402
import tailoring as T  # noqa: E402
import voice_check as V  # noqa: E402
import country_norms_check as CNC  # noqa: E402
import cv_stress_test as CST  # noqa: E402
import cv_render as R  # noqa: E402

MIN_PT = 8.5          # below 8 pt several parsers fail; nothing on the page goes under this
SUMMARY_MAX_WORDS = 75
CANON = ["contact", "target_title", "summary", "education", "experience", "projects", "leadership",
         "certifications", "skills", "languages", "interests", "references", "signature"]

WORDS = {
    "en": {"summary": "Profile", "education": "Education", "experience": "Experience", "projects": "Projects",
           "leadership": "Leadership and activities", "certifications": "Certifications", "skills": "Skills",
           "skills_languages": "Skills and languages", "languages": "Languages", "interests": "Interests",
           "references": "References", "to": "to", "present": "Present", "expected": "expected",
           "dob": "Date of birth", "nationality": "Nationality", "marital": "Marital status", "gender": "Gender"},
    "de": {"summary": "Profil", "education": "Ausbildung", "experience": "Berufserfahrung", "projects": "Projekte",
           "leadership": "Engagement", "certifications": "Zertifikate", "skills": "Kenntnisse",
           "skills_languages": "Kenntnisse", "languages": "Sprachen", "interests": "Interessen",
           "references": "Referenzen", "to": "bis", "present": "heute", "expected": "voraussichtlich",
           "dob": "Geburtsdatum", "nationality": "Staatsangehörigkeit", "marital": "Familienstand", "gender": "Geschlecht"},
    "fr": {"summary": "Profil", "education": "Formation", "experience": "Expérience professionnelle",
           "projects": "Projets", "leadership": "Activités", "certifications": "Certifications",
           "skills": "Compétences", "skills_languages": "Compétences", "languages": "Langues",
           "interests": "Centres d'intérêt", "references": "Références", "to": "à", "present": "aujourd'hui",
           "expected": "prévu", "dob": "Date de naissance", "nationality": "Nationalité",
           "marital": "Situation de famille", "gender": "Sexe"},
    "es": {"summary": "Perfil", "education": "Formación", "experience": "Experiencia profesional",
           "projects": "Proyectos", "leadership": "Actividades", "certifications": "Certificaciones",
           "skills": "Habilidades", "skills_languages": "Habilidades", "languages": "Idiomas",
           "interests": "Intereses", "references": "Referencias", "to": "a", "present": "actualidad",
           "expected": "previsto", "dob": "Fecha de nacimiento", "nationality": "Nacionalidad",
           "marital": "Estado civil", "gender": "Sexo"},
    "nl": {"summary": "Profiel", "education": "Opleiding", "experience": "Werkervaring", "projects": "Projecten",
           "leadership": "Activiteiten", "certifications": "Certificaten", "skills": "Vaardigheden",
           "skills_languages": "Vaardigheden", "languages": "Talen", "interests": "Interesses",
           "references": "Referenties", "to": "tot", "present": "heden", "expected": "verwacht",
           "dob": "Geboortedatum", "nationality": "Nationaliteit", "marital": "Burgerlijke staat", "gender": "Geslacht"},
}
MONTHS = {
    "en": ("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec",
           "January February March April May June July August September October November December"),
    "de": ("Jan Feb Mär Apr Mai Jun Jul Aug Sep Okt Nov Dez",
           "Januar Februar März April Mai Juni Juli August September Oktober November Dezember"),
    "fr": ("jan fév mar avr mai jun jul aoû sep oct nov déc",
           "janvier février mars avril mai juin juillet août septembre octobre novembre décembre"),
    "es": ("ene feb mar abr may jun jul ago sep oct nov dic",
           "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre"),
    "nl": ("jan feb maa apr mei jun jul aug sep okt nov dec",
           "januari februari maart april mei juni juli augustus september oktober november december"),
}


class NeedOwner(Exception):
    """The norms expect a fact that facts.json does not hold. Exit 3: ask the owner, never guess."""


class Refused(Exception):
    """The build must not happen (stub norms, wrong language, a bad plan). Exit 1."""


def warn(msg):
    print(f"\n!!! {msg}\n", file=sys.stderr)


# ------------------------------------------------------------------ dates
def fmt_ym(ym, fmt, lang):
    s = str(ym or "").strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})(?:-(\d{2}))?", s)
    if not m:
        raise Refused(f"date {s!r} in facts.json is not YYYY-MM; fix it there")
    y, mo = int(m.group(1)), int(m.group(2))
    short, full = (x.split() for x in MONTHS.get(lang, MONTHS["en"]))
    return {"MMM YYYY": f"{short[mo - 1]} {y}", "MMMM YYYY": f"{full[mo - 1]} {y}", "MM/YYYY": f"{mo:02}/{y}",
            "MM.YYYY": f"{mo:02}.{y}", "YYYY-MM": f"{y}-{mo:02}", "YYYY.MM": f"{y}.{mo:02}",
            "YYYY": f"{y}"}.get(fmt) or f"{short[mo - 1]} {y}"


def fmt_day(iso, fmt, lang):
    d = datetime.date.fromisoformat(str(iso))
    short, full = (x.split() for x in MONTHS.get(lang, MONTHS["en"]))
    if fmt == "MMM YYYY":
        return f"{d.day} {short[d.month - 1]} {d.year}"
    if fmt == "MMMM YYYY":
        return f"{d.day} {full[d.month - 1]} {d.year}"
    if fmt.startswith("YYYY"):
        return d.isoformat()
    sep = "/" if "/" in fmt else "."
    return f"{d.day:02}{sep}{d.month:02}{sep}{d.year}"


def when(e, fmt, lang, w):
    start = fmt_ym(e["start"], fmt, lang) if e.get("start") else ""
    end = w["present"] if e.get("current") or not e.get("end") else fmt_ym(e["end"], fmt, lang)
    if start and fmt == "YYYY" and start == end:
        return start
    return f"{start} {w['to']} {end}" if start else end


# ------------------------------------------------------------------ norms
def load_norms(cc):
    try:
        return ledgecfg.country_norms(cc), False
    except LookupError as e:
        p = ledgecfg.path("02_ENGINE", "country_norms", "GENERIC.json")
        if not p.is_file():
            raise Refused(str(e) + " There is no GENERIC.json fallback either.") from None
        warn(f"NO CV NORMS FOR {cc}. Building with the GENERIC fallback ({p}). This CV is FLAGGED: norms unknown, "
             f"ATLAS to research {cc}. cv_gate refuses it until 02_ENGINE/country_norms/{cc}.json exists.")
        return json.loads(p.read_text(encoding="utf-8")), True


def section_order(norms, stage, present):
    order = list(norms.get("section_order") or CANON)
    if stage in CNC.EARLY and norms.get("education_first_early_career") and "education" in order and "experience" in order:
        if order.index("education") > order.index("experience"):
            order.remove("education")
            order.insert(order.index("experience"), "education")
    out = [s for s in order if s in present]
    for s in CANON:
        if s in present and s not in out:
            before = [c for c in CANON[:CANON.index(s)] if c in out]
            out.insert(out.index(before[-1]) + 1 if before else 0, s)
    return out


def lang_allowed(norms, lang, posting_lang):
    cl = norms.get("cv_language") or {}
    expected = [str(x).lower() for x in cl.get("expected") or ["en"]]
    if lang in expected:
        return True, ""
    ok = cl.get("english_ok")
    if lang == "en" and ok == "yes":
        return True, ""
    if lang == "en" and ok == "if_posting_in_english":
        return (posting_lang == "en"), "English is fine here only when the posting is in English"
    if lang == "en" and ok == "by_employer":
        return True, "English is accepted by some employers only; check the posting"
    return False, f"a CV in {lang} is not the habit here; the norms expect {', '.join(expected)}"


# ------------------------------------------------------------------ the model
def link_text(url):
    return re.sub(r"^(mailto:|https?://)(www\.)?", "", url).rstrip("/")


def hex_rgb(h):
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", str(h or "").strip())
    if not m:
        return (17, 85, 204)
    v = m.group(1)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def build_model(facts, plan, norms, cfg, cc, lang, kind, stage, notes):
    w = WORDS.get(lang, WORDS["en"])
    if lang not in WORDS:
        notes.append(f"WARN  no heading words for language {lang}; headings are in English")
    fmt = norms.get("date_format") or "MMM YYYY"
    idx = F.Index(facts)
    ident = facts.get("identity") or {}
    contact = ident.get("contact") or {}
    addr = ident.get("address") or {}
    shown = {"photo": False, "date_of_birth": False, "nationality": False, "work_permit_line": False,
             "marital_status": False, "gender": False, "address": norms.get("address_detail"),
             "salary": False, "signature": False, "date_and_place": False, "referees": []}
    printed = {"contact": []}
    name = str(ident.get("cv_name") or ident.get("full_legal_name") or "").strip()
    if not name:
        raise NeedOwner("facts.identity has no cv_name or full_legal_name")
    printed["contact"].append(name)

    def rule(field):
        return norms.get(field) or "omit"

    segs = []
    ad = norms.get("address_detail") or "city_country"
    if ad == "full":
        parts = [addr.get("street"), " ".join(x for x in (addr.get("postcode"), addr.get("city")) if x), addr.get("country")]
    elif ad == "city_country":
        parts = [addr.get("city"), addr.get("country")]
    else:
        parts = []
    place = ", ".join(str(x).strip() for x in parts if x and str(x).strip())
    if place:
        segs.append((place, None))
    if contact.get("phone"):
        segs.append((str(contact["phone"]).strip(), None))
    if contact.get("email"):
        segs.append((contact["email"].strip(), "mailto:" + contact["email"].strip()))
    for ln in facts.get("links") or []:
        if ln.get("show_on_cv") and ln.get("url"):
            segs.append((link_text(ln["url"]), ln["url"]))
    header = [join_segs(segs)]

    line2 = []
    avail = F.availability_line(facts, kind, lambda d: fmt_day(d, fmt, lang) if len(str(d)) == 10 else fmt_ym(d, fmt, lang))
    if avail and F.usable(facts.get("availability")):
        line2.append(avail)
    wp = F.permit(facts, cc)
    wp_rule = norms.get("work_permit_line")
    if wp_rule in ("one_line_header", "expected"):
        if wp and wp.get("cv_line") and F.usable(wp):
            line2.append(wp["cv_line"].strip())
            shown["work_permit_line"] = True
        elif wp_rule == "expected":
            raise NeedOwner(f"{cc} norms expect a work permit line and facts.work_authorisation has no verified cv_line for {cc}")
    nat_rule = norms.get("nationality_line")
    nats = ident.get("nationality_as_written") or ", ".join(ident.get("nationalities") or [])
    if nats and (nat_rule in ("include", "expected") or (nat_rule == "with_permit_only" and plan.get("show_nationality")
                                                         and shown["work_permit_line"])):
        line2.append(f"{w['nationality']}: {nats}")
        shown["nationality"] = True
    if line2:
        header.append(join_segs([(x, None) for x in line2]))

    personal = []
    dob = ident.get("date_of_birth")
    if rule("date_of_birth") in ("include", "expected"):
        if dob:
            personal.append(f"{w['dob']}: {fmt_day(dob, fmt, lang)}")
            shown["date_of_birth"] = True
        elif rule("date_of_birth") == "expected":
            raise NeedOwner(f"{cc} norms expect a date of birth and facts.identity has none")
    for field, key, label in (("marital_status", "marital_status", "marital"), ("gender", "gender", "gender")):
        if rule(field) in ("include", "expected"):
            if ident.get(key):
                personal.append(f"{w[label]}: {ident[key]}")
                shown[field] = True
            elif rule(field) == "expected":
                raise NeedOwner(f"{cc} norms expect {field.replace('_', ' ')} and facts.identity has none")
    if personal:
        header.append(join_segs([(x, None) for x in personal]))
    for line in header:
        printed["contact"].append("".join(t for t, _ in line))

    photo = None
    ph = ident.get("photo") or {}
    ph_path = ph.get("path") if isinstance(ph, dict) else ph
    if rule("photo") in ("include", "expected"):
        p = ledgecfg.path(ph_path) if ph_path else None
        if p and p.is_file():
            photo = str(p)
            shown["photo"] = True
        elif rule("photo") == "expected":
            raise NeedOwner(f"{cc} norms expect a photo and facts.identity.photo.path does not point at a file")
        else:
            notes.append(f"WARN  {cc} norms say include a photo; facts hold none, so none is printed")

    secs = {}
    present = []
    if plan.get("target_title") and "target_title" in (norms.get("section_order") or []):
        header.insert(1, [(str(plan["target_title"]).strip(), None)])
        printed["target_title"] = [str(plan["target_title"]).strip()]
    summ = facts.get("summary") or {}
    if rule("summary") == "expected" and not (summ.get("text") and F.usable(summ)):
        raise NeedOwner(f"{cc} norms expect a summary and facts.summary has no verified text")
    if (plan.get("summary") or rule("summary") == "expected") and rule("summary") not in ("never", "omit") \
            and summ.get("text") and F.usable(summ):
        secs["summary"] = {"lines": [("", summ["text"].strip())]}
        present.append("summary")

    grades = (norms.get("grades") or {}).get("show", "include")
    for sec in T.ENTRY_SECTIONS:
        ents = []
        for it in plan.get(sec) or []:
            e = idx.get(it["id"])
            bullets = [(b, idx.get(b)["text"].strip()) for b in it.get("bullets") or []]
            if sec == "education":
                title = " ".join(x for x in (e.get("degree"), e.get("field")) if x)
                if e.get("status") == "expected":
                    title += f" ({w['expected']})"
                g = e.get("grade") or {}
                if grades not in ("never", "omit") and g.get("as_written"):
                    title += f", {g['as_written']}"
                    for c in g.get("conversions") or []:
                        if str(c.get("country", "")).upper() == cc and c.get("value") and c.get("issued_by"):
                            title += f" ({cc}: {c['value']}, {c['issued_by']})"
                if e.get("thesis"):
                    bullets.insert(0, (e["id"] + ".thesis", str(e["thesis"]).strip()))
            else:
                title = str(e.get("role") or "").strip()
            ents.append({"id": e["id"], "org": str(e.get("org") or "").strip(),
                         "descriptor": str(e.get("org_descriptor") or "").strip() if sec == "experience" else "",
                         "when": when(e, fmt, lang, w), "title": title, "place": str(e.get("place") or "").strip(),
                         "bullets": bullets, "one_line": False})
        if ents and not plan.get("keep_order"):
            # Newest first, the order every recruiter and parser expects. "keep_order": true in the plan overrides.
            recency = {it["id"]: (bool(idx.get(it["id"]).get("current")), str(idx.get(it["id"]).get("end") or "9999"),
                                  str(idx.get(it["id"]).get("start") or "")) for it in plan.get(sec) or []}
            ents.sort(key=lambda e: recency[e["id"]], reverse=True)
        if ents:
            secs[sec] = {"entries": ents}
            present.append(sec)
    certs = [idx.get(i) for i in plan.get("certifications") or []]
    if certs:
        secs["certifications"] = {"entries": [
            {"id": c["id"], "org": c.get("name", ""), "title": c.get("issuer", ""),
             "when": fmt_ym(c["date"], fmt, lang) if c.get("date") else "", "place": "", "subline": "",
             "one_line": True, "bullets": []} for c in certs]}
        present.append("certifications")
    sk = []
    for i in plan.get("skills") or []:
        s = idx.get(i)
        if any(F.usable(idx.get(e)) for e in s.get("evidence") or []):
            lab = str(s.get("label") or "").strip()
            sk.append((lab + ": " if lab else "", str(s.get("text") or ", ".join(s.get("items") or [])).strip()))
    langs = [x for x in facts.get("languages") or [] if F.usable(x)]
    if isinstance(plan.get("languages"), list):
        want = [str(n).lower() for n in plan["languages"]]
        langs = sorted([x for x in langs if str(x.get("language", "")).lower() in want],
                       key=lambda x: want.index(str(x.get("language", "")).lower()))
    elif not plan.get("languages"):
        langs = []
    lang_text = "; ".join(str(x.get("as_written") or f"{x.get('language')} ({x.get('cefr')})") for x in langs)
    norm_order = norms.get("section_order") or CANON
    merge_langs = bool(lang_text) and "languages" not in norm_order and (sk or "skills" in norm_order)
    if sk or merge_langs:
        secs["skills"] = {"lines": sk + ([(w["languages"] + ": ", lang_text)] if merge_langs else []),
                          "heading": w["skills_languages"] if merge_langs else w["skills"]}
        present.append("skills")
    if lang_text and not merge_langs:
        secs["languages"] = {"lines": [("", lang_text)]}
        present.append("languages")
    intr = facts.get("interests") or {}
    hob = rule("hobbies")
    if hob == "expected" and not (intr.get("text") and F.usable(intr)):
        raise NeedOwner(f"{cc} norms expect interests and facts.interests has no verified text")
    if (plan.get("interests") and hob not in ("never", "omit") or hob == "expected") and intr.get("text") and F.usable(intr):
        secs["interests"] = {"lines": [("", intr["text"].strip())]}
        present.append("interests")
    refs = [r for r in facts.get("references") or [] if r.get("name") in (plan.get("references") or [])
            and r.get("consent_given") is True]
    if refs and norms.get("references") == "name_referees":
        secs["references"] = {"entries": [
            {"id": "ref." + r["name"], "org": r["name"], "title": ", ".join(x for x in (r.get("role"), r.get("org")) if x),
             "when": "", "place": "", "one_line": True, "bullets": [],
             "subline": " | ".join(x for x in (r.get("email"), r.get("phone")) if x)} for r in refs]}
        shown["referees"] = [r["name"] for r in refs]
        present.append("references")
    elif refs:
        notes.append(f"WARN  referees left off: {cc} norms say {norms.get('references')}")

    footer, signature = [], None
    sig = norms.get("signature") or {}
    sigf = facts.get("signature") or {}
    if sig.get("date_and_place_on_cv"):
        place_d = str(sigf.get("place_for_dating") or addr.get("city") or "").strip()
        if not place_d:
            raise NeedOwner(f"{cc} norms expect a place and date on the CV and facts.signature has no place_for_dating")
        footer.append([(f"{place_d}, {fmt_day(datetime.date.today().isoformat(), fmt, lang)}", None)])
        shown["date_and_place"] = True
    if sig.get("cv") in ("expected", "customary"):
        sp = ledgecfg.path(sigf["image_path"]) if sigf.get("image_path") else None
        if sp and sp.is_file():
            signature = str(sp)
            shown["signature"] = True
        elif sig.get("cv") == "expected":
            raise NeedOwner(f"{cc} norms expect a signed CV and facts.signature.image_path is not a file")
    if footer or signature:
        present.append("signature")

    order = section_order(norms, stage, set(present))
    sections = []
    for s in order:
        if s == "signature":
            continue
        d = secs[s]
        sections.append({"key": s, "heading": (d.get("heading") or w.get(s, s)).upper(),
                         "entries": d.get("entries") or [], "lines": d.get("lines") or []})
    owner = str((cfg.get("owner") or {}).get("name") or name).strip()
    doc = str(norms.get("document_name") or "CV")
    model = {"title": f"{name} {doc}", "author": owner, "subject": doc,
             "lang": lang + ("-GB" if lang == "en" and "british" in str((norms.get("cv_language") or {}).get("spelling", "")
                                                                         + (norms.get("cv_language") or {}).get("rule", "")).lower() else ""),
             "paper": norms.get("paper") or "A4", "name": name, "photo": photo, "header": header,
             "sections": sections, "footer": footer, "signature": signature,
             "link_rgb": hex_rgb((cfg.get("style") or {}).get("link_colour")),
             "cut_order": list(plan.get("cut_order") or [])}
    return model, shown, printed, ["contact"] + (["target_title"] if "target_title" in printed else []) + order, owner, doc


def join_segs(segs):
    out = []
    for s in segs:
        if out:
            out.append((R.HEADER_SEP, None))
        out.append(s)
    return out


def section_text(model, printed):
    """[{name, text}] in printed order for the build JSON (text exactly as printed)."""
    out = []
    for s in model["sections"]:
        lines = [s["heading"]]
        for e in s["entries"]:
            lines.append(" ".join(x for x in (e["org"], e.get("descriptor"), e.get("title"), e.get("place"), e.get("when"),
                                             e.get("subline")) if x))
            lines += [t for _, t in e["bullets"]]
        lines += [(a + b) for a, b in s["lines"]]
        out.append({"name": s["key"], "text": lines})
    return out


# ------------------------------------------------------------------ checks on the rendered PDF
def _flat(s):
    s = unicodedata.normalize("NFKC", str(s))
    return re.sub(r"[\s­]+", " ", s).strip()


def _ngrams(text, n=6):
    t = re.sub(r"[^a-z0-9 ]", " ", unicodedata.normalize("NFKD", text.lower())).split()
    return {" ".join(t[i:i + n]) for i in range(len(t) - n + 1)}


def verify(pdf_path, model, info, norms, cfg, facts, cc, limit_pages, generic, build_json):
    lines, ok = [], True

    def fail(m):
        nonlocal ok
        ok = False
        lines.append("FAIL  " + m)

    import pdfplumber
    with pdfplumber.open(pdf_path) as pdf:
        n = len(pdf.pages)
        (fail if n > limit_pages else lambda m: lines.append("PASS  " + m))(f"{n} page(s), limit {limit_pages}")
        want = R.PAPER_MM[model["paper"]]
        sizes = {(round(p.width * R.PT, 0), round(p.height * R.PT, 0)) for p in pdf.pages}
        if sizes != {(round(want[0], 0), round(want[1], 0))}:
            fail(f"paper is {sizes} mm, {cc} norms want {model['paper']}")
        else:
            lines.append(f"PASS  paper {model['paper']}")
        floor = max(MIN_PT, float((norms.get("layout") or {}).get("font_pt_min") or 0))
        small = sorted({round(c["size"], 2) for p in pdf.pages for c in p.chars if c["size"] < floor - 0.05})
        (fail if small else lambda m: lines.append("PASS  " + m))(
            f"text below {floor} pt at {small}" if small else f"no text below {floor} pt")
        imgs = sum(len(p.images) for p in pdf.pages)
        allowed = int(bool(model.get("photo"))) + int(bool(model.get("signature")))
        (fail if imgs != allowed else lambda m: lines.append("PASS  " + m))(
            f"{imgs} image(s) on the page, {allowed} expected (photo or signature only; text must be text)")
        text = "\n".join(p.extract_text() or "" for p in pdf.pages)
        flat = _flat(text)
        missing = [p for p in info["pieces"] if _flat(p) not in flat]
        (fail if missing else lambda m: lines.append("PASS  " + m))(
            f"pieces that do not read back from the PDF text (missing glyph or clipped): {missing[:5]}" if missing
            else f"all {len(info['pieces'])} printed pieces read back from the PDF text")
        uris = {a.get("uri") for p in pdf.pages for a in (p.hyperlinks or [])}
        want_uris = {u for line in model["header"] for _, u in line if u}
        lost = sorted(want_uris - uris)
        (fail if lost else lambda m: lines.append("PASS  " + m))(
            f"links not clickable: {lost}" if lost else f"{len(want_uris)} link(s) clickable")
        tags = sorted({m.group(0).lower() for m in re.finditer(r"</?[a-zA-Z][a-zA-Z0-9]{0,9}>", text)})
        (fail if tags else lambda m: lines.append("PASS  " + m))(
            f"raw markup on the page: {tags}" if tags else "no raw markup on the page")
        last = pdf.pages[-1]
        words = last.extract_words()
        if words:
            fill = max(x["bottom"] for x in words) / last.height * 100
            if fill > 97:
                fail(f"last page {fill:.0f}% full, it runs into the bottom band (parsers drop it)")
            elif fill < 80 and n == 1:
                lines.append(f"WARN  page only {fill:.0f}% full. Add a posting-relevant line, never padding.")
            else:
                lines.append(f"PASS  last page {fill:.0f}% full")
    vok, vfails, vwarns = V.check(text, "CV")
    if vok is None:
        raise R.CannotRun(vfails[0])
    for f in vfails:
        fail("voice_check: " + f)
    lines += ["WARN  voice_check: " + x for x in vwarns]
    if vok:
        lines.append("PASS  voice_check: no banned words, no AI tells, no long dashes")
    summ = next((s for s in model["sections"] if s["key"] == "summary"), None)
    if summ:
        nw = len(summ["lines"][0][1].split())
        (fail if nw > SUMMARY_MAX_WORDS else lambda m: lines.append("PASS  " + m))(f"summary {nw} words, cap {SUMMARY_MAX_WORDS}")
    seen, dup = {}, []
    for s in model["sections"]:
        for e in s["entries"]:
            for bid, t in e["bullets"]:
                for g in _ngrams(t):
                    if g in seen and seen[g] != bid:
                        dup.append(f"{seen[g]} and {bid}: '{g}'")
                    seen.setdefault(g, bid)
    (fail if dup else lambda m: lines.append("PASS  " + m))(
        f"the same words twice on one page: {dup[:3]}" if dup else "no 6-word run repeated on the page")
    if info["too_wide"]:
        fail(f"{info['too_wide']} line(s) too wide for the page even at {R.SIDE_MIN} mm margins")
    if info["overflow"]:
        fail("the CV runs past its page limit after every cut")
    # the layout stress test cv_gate runs (10_PLAYBOOKS/cv-format.md), so a build that passes here passes there
    _, sfails, _ = CST.analyse(pdf_path, limit_pages)
    for f in sfails:
        fail("cv-format: " + f)
    # the full country norms check, on this PDF and its build JSON
    real = CNC.ledgecfg.country_norms
    if generic:
        CNC.ledgecfg.country_norms = lambda c: dict(norms, country_code=cc)
    try:
        rep = CNC.check(cc, pdf_path, build=build_json, facts=facts, config=cfg)
    except CNC.CannotRun as e:
        raise R.CannotRun(f"country norms check could not run: {e}") from None
    finally:
        CNC.ledgecfg.country_norms = real
    lines += ["norms " + x for x in rep.lines]
    if not rep.ok:
        ok = False
    if generic:
        lines.append(f"WARN  GENERIC NORMS: no {cc}.json yet. Flagged for ATLAS; cv_gate refuses this CV until it exists.")
    return ok, lines


def next_version(folder, stem):
    n = 1
    while (folder / f"{stem}_v{n}.pdf").exists() or (folder / f"{stem}_v{n}.build.json").exists():
        n += 1
    return folder / f"{stem}_v{n}.pdf"


def safe(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--country")
    ap.add_argument("--lang")
    ap.add_argument("--posting-lang")
    ap.add_argument("--kind")
    ap.add_argument("--employer-type")
    a = ap.parse_args(argv)
    try:
        if ledgecfg.stopped():
            print(f"STOPPED: {ledgecfg.path(ledgecfg.STOP_NAME)} exists. Nothing is built until the owner moves it away.")
            return 2
        cfg = ledgecfg.config()
        plan = T.load_plan(a.slug)
        lang = str(a.lang or plan.get("cv_language") or "en").lower()
        facts = F.load(lang)
    except (FileNotFoundError, ValueError, T.PlanError) as e:
        print(f"CANNOT RUN: {e}")
        return 2
    probs = T.check_plan(plan, facts)
    if probs:
        for p in probs:
            print("FAIL  plan: " + p)
        print("\nREFUSED: the plan names lines the engine may not print. Fix entries/%s.json." % a.slug)
        return 1
    cc = str(a.country or plan.get("country") or "").strip().upper()
    if not cc:
        print("CANNOT RUN: no posting country. Pass --country or set \"country\" in the plan.")
        return 2
    cc = ledgecfg.CC_ALIASES.get(cc, cc)
    if F.language(facts) != lang:
        print(f"REFUSED: a CV in {lang} needs facts written in {lang}. facts.json is in {F.language(facts)}. "
              f"Write 01_PROFILE/facts.{lang}.json (same ids and sources, text in {lang}, \"language\": \"{lang}\").")
        return 1
    posting_lang = str(a.posting_lang or plan.get("posting_language") or "en").lower()
    kind = a.kind or plan.get("kind") or "default"
    notes = []
    try:
        norms, generic = load_norms(cc)
        stage = CNC.career_stage(facts)
        rep = CNC.Report(cc)
        norms = CNC.apply_variants(norms, {"cv_language": lang, "employer_type": a.employer_type or plan.get("employer_type")},
                                   stage, rep)
        notes += rep.lines
        if norms.get("status") == "stub":
            raise Refused(f"{cc} norms are a stub. ATLAS must research {cc} before any CV goes there.")
        allowed, why = lang_allowed(norms, lang, posting_lang)
        if not allowed:
            raise Refused(f"CV language {lang} for {cc}: {why}")
        if why:
            notes.append("WARN  " + why)
        length = norms.get("length") or {}
        nl = length.get("max_pages_early_career") if stage in CNC.EARLY and length.get("max_pages_early_career") else length.get("max_pages")
        limits = [int(x) for x in (nl, (cfg.get("style") or {}).get("cv_pages")) if isinstance(x, int) and x >= 1]
        limit = min(limits) if limits else 1
        model, shown, printed, names, owner, doc = build_model(facts, plan, norms, cfg, cc, lang, kind, stage, notes)
        model["max_pages"] = limit
        folder = ledgecfg.path("05_OUTPUT", "tailored")
        folder.mkdir(parents=True, exist_ok=True)
        docpart = "CV" if not safe(doc) or doc.upper() == "CV" else safe(doc)
        out = next_version(folder, f"{safe(owner)}_{docpart}_{safe(a.slug)}")
        log = []
        info = R.render(model, str(out), log)
    except NeedOwner as e:
        print(f"STOPPED TO ASK THE OWNER: {e}. Add it to facts.json with its source, or park this posting.")
        return 3
    except Refused as e:
        print(f"REFUSED: {e}")
        return 1
    except (R.CannotRun, LookupError, ValueError, OSError) as e:
        print(f"CANNOT RUN: {e}")
        return 2
    sections = [{"name": "contact", "text": printed["contact"]}]
    if "target_title" in printed:
        sections.append({"name": "target_title", "text": printed["target_title"]})
    sections += section_text(model, printed)
    if model["footer"] or model["signature"]:
        sections.append({"name": "signature", "text": ["".join(t for t, _ in line) for line in model["footer"]]})
    bj = out.with_name(out.stem + ".build.json")
    build = {"pdf": out.name, "slug": a.slug, "company": plan.get("company", ""), "country_code": cc,
             "norms_source": "GENERIC" if generic else f"{cc}.json", "norms_status": norms.get("status"),
             "cv_language": lang, "posting_language": posting_lang, "employer_type": a.employer_type or plan.get("employer_type"),
             "career_stage": stage, "kind": kind, "document_name": doc, "paper": model["paper"], "pages": info["pages"],
             "page_limit": limit, "europass": False,
             "layout": {"columns": 1, "tables_or_text_boxes": False, "font_pt_min": R.BODY},
             "shown": shown, "sections": sections, "render_log": log, "notes": notes,
             "built": datetime.datetime.now().isoformat(timespec="seconds")}
    with open(bj, "x", encoding="utf-8") as fh:
        json.dump(build, fh, indent=2, ensure_ascii=False)
    try:
        ok, vlines = verify(out, model, info, norms, cfg, facts, cc, limit, generic, bj)
    except (R.CannotRun, ImportError) as e:
        print(f"CANNOT RUN: {e}. The PDF at {out} was never inspected: do not send it.")
        return 2
    with open(out.with_name(out.stem + ".verify.json"), "x", encoding="utf-8") as fh:
        json.dump({"pdf": out.name, "ok": ok, "lines": vlines}, fh, indent=2, ensure_ascii=False)
    png = ""
    try:
        import pdfview
        pngs = pdfview.page_images(out, 100)
        png = Path(pngs[0]).name if pngs else ""
    except Exception as e:  # noqa: BLE001, a missing page image is reported below, never hidden
        print(f"WARN  page image failed: {e}")
    try:
        with open(ledgecfg.path("02_ENGINE", "build_log.tsv"), "a", encoding="utf-8") as fh:
            fh.write("\t".join([datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), a.slug, cc,
                                "GENERIC" if generic else "norms", "PASS" if ok else "FAIL", out.name,
                                str(out.stat().st_size)]) + "\n")
    except OSError as e:
        print(f"WARN  could not write build_log.tsv: {e}")
    print(f"Written: {out}  pages={info['pages']}  bytes={info['bytes']}  norms={build['norms_source']}")
    for x in notes:
        print("  " + x)
    for x in log:
        print("  render: " + x)
    for x in vlines:
        print("  " + x)
    print(f"  page image: {png}" if png else "  WARN  no page image; open the PDF and look at it")
    if generic:
        warn(f"GENERIC NORMS USED FOR {cc}. Flagged: norms unknown, ATLAS to research {cc}.")
    if not ok:
        print("\n  BUILD FAILED VERIFICATION. Do not send this file. Fix the plan or facts and build the next _vN.")
        return 1
    print("\n  PASS. Next: look at the page image, run the HR panel (10_PLAYBOOKS/cv-panel.md), then 07_OPS/cv_gate.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
