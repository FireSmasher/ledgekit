#!/usr/bin/env python3
"""country_norms_check.py: fail a built CV that breaks the norms of the posting's country.

Every CV that goes to a country is checked against Ledge/02_ENGINE/country_norms/<CC>.json
(explained in install/COUNTRY-NORMS-SCHEMA.md). A missing norms file is a FAIL: nothing is sent
to a country Ledge has no norms for.

Run it
  python3 07_OPS/country_norms_check.py GB 05_OUTPUT/example/cv.pdf
  python3 07_OPS/country_norms_check.py GB 05_OUTPUT/example/cv.build.json
  python3 07_OPS/country_norms_check.py GB cv.pdf --build cv.build.json

Exit codes: 0 pass (WARN lines allowed), 1 at least one FAIL, 2 the check could not run
(unreadable input, no facts.json, pdfplumber missing for a PDF). 2 is never a pass.

What it checks: norms status, photo, date of birth, marital status, gender, nationality and work
permit lines, address detail, page count (the stricter of the norms and config style.cv_pages),
paper size, CV language, section order, date format, summary, interests, Europass, references,
salary on the CV, signature, grades, font size, tables, file format and size, PDF metadata, long dashes.
Variants in the norms file (cv_language, employer_type, seniority) are applied first.

INPUT 1: the PDF. Needs pdfplumber (02_ENGINE requirements). Pages, paper, images (any image is
read as a photo), smallest font, tables, metadata and text come from the rendered file.

INPUT 2: the build JSON. build.py writes it beside the PDF as <name>.build.json. When a PDF is given
and that file exists, it is read too. Shape (only cv_language and sections are required):
  {
    "pdf": "cv.pdf",                    the PDF, relative to this file (optional)
    "country_code": "GB",               must match the code on the command line (optional)
    "cv_language": "en",                ISO 639-1 code the CV is written in
    "posting_language": "en",           language of the posting (optional)
    "employer_type": "corporate",       startup, corporate, public, academic (optional)
    "career_stage": "graduate",         student, graduate, experienced (optional, else read from facts)
    "document_name": "CV",
    "paper": "A4", "pages": 1,          required when no PDF is given
    "europass": false,
    "layout": {"columns": 1, "tables_or_text_boxes": false, "font_pt_min": 9.0},
    "shown": {"photo": false, "date_of_birth": false, "nationality": false,
              "work_permit_line": false, "marital_status": false, "gender": false,
              "address": "city_country", "salary": false, "signature": false,
              "date_and_place": false, "referees": []},
    "sections": [{"name": "contact", "text": ["Jane Doe", "Exampletown, Exampleland"]},
                 {"name": "experience", "text": ["Product Analyst Intern, Example GmbH, Jan 2026 to Jul 2026"]}]
  }
  Section names are the ones in the norms schema (contact, summary, education, experience, ...),
  in the order printed. Text holds every printed line, dates exactly as printed.
  The checker never trusts "shown" alone: it also reads the text (and the PDF) for each item, and an
  item counts as shown when either says so. When the PDF and the build JSON disagree on pages or
  paper, that is a FAIL.

WIRE-UP CONTRACT FOR cv_gate (the ops_gates owner calls it)
  import country_norms_check as cnc               (07_OPS is on sys.path already)
  rep = cnc.check(cc, cv_path)                    cv_path: the PDF or the build JSON
  rep.ok        True only when no FAIL line and the check ran
  rep.fails     list of FAIL lines;  rep.warns  list of WARN lines;  rep.lines  everything, in order
  check() raises CannotRun (exit 2 case) for unreadable input; cv_gate treats that as a FAIL.
  Missing norms for the country is not raised: it is a FAIL line and rep.ok is False.
  cc is the posting's country, not the owner's. Call it for every CV, home country included.
  Optional keywords: build=<path to build JSON>, facts=<dict>, config=<dict> (tests pass these).
  From a shell: exit code 0 pass, 1 fail, 2 could not run.

Standard library plus pdfplumber for PDFs. It never writes a file.
"""
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgecfg  # noqa: E402

PAPER_PT = {"A4": (595.28, 841.89), "Letter": (612.0, 792.0)}
EARLY = {"student", "graduate"}

MONTHS = [
    # en, de, fr, es, it, nl, pt
    "january february march april may june july august september october november december",
    "januar februar maerz april mai juni juli august september oktober november dezember",
    "janvier fevrier mars avril mai juin juillet aout septembre octobre novembre decembre",
    "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
    "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre",
    "januari februari maart april mei juni juli augustus september oktober november december",
    "janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro",
]
FULL_MONTHS = {m for line in MONTHS for m in line.split()} | {"märz", "février", "août", "décembre", "março"}
ABBR_MONTHS = {m[:3] for m in FULL_MONTHS} | {"sept", "mär", "fév", "déc"}
ENGLISH_MONTHS = MONTHS[0].split()

HEADINGS = {
    "summary": "summary|profile|professional summary|personal statement|about me|profil|kurzprofil|resumen|perfil|profiel|profilo",
    "education": "education|academic background|ausbildung|bildung|bildungsweg|studium|formation|formación|educación|opleiding|istruzione|formazione|formação|educação",
    "experience": "experience|work experience|professional experience|employment|berufserfahrung|praxiserfahrung|expérience|expérience professionnelle|experiencia|experiencia profesional|werkervaring|ervaring|esperienza|esperienze professionali|experiência|experiência profissional",
    "projects": "projects|projekte|projets|proyectos|projecten|progetti|projetos",
    "leadership": "leadership|leadership and activities|activities|extracurricular activities|engagement|ehrenamt",
    "skills": "skills|technical skills|kenntnisse|fähigkeiten|compétences|habilidades|competencias|vaardigheden|competenze|competências",
    "languages": "languages|sprachen|langues|idiomas|talen|lingue|línguas",
    "certifications": "certifications|certificates|zertifikate|certificats|certificaciones|certificaten|certificazioni|certificações",
    "interests": "interests|hobbies|interessen|centres d'intérêt|intereses|interesses|hobby's|interessi",
    "references": "references|referees|referenzen|références|referencias|referenties|referenze|referências",
}
HEADING_OF = {h: sec for sec, alts in HEADINGS.items() for h in alts.split("|")}

STOPWORDS = {
    "en": "the and of with for from was our to at by which",
    "de": "und der die das mit für von bei eine ist im zur zum",
    "fr": "et les des du pour avec dans sur une est aux chez",
    "es": "y los las del para con una por el como",
    "it": "il gli della delle per nel degli di è",
    "nl": "het een en van voor met bij aan op ook naar",
    "pt": "os das dos com em uma do da não na",
}
STOPWORDS = {k: set(v.split()) for k, v in STOPWORDS.items()}

LABELS = {
    "date_of_birth": r"date of birth|born on|\bd\.?o\.?b\b|geburtsdatum|geboren am|date de naissance|\bnée? le\b|fecha de nacimiento|geboortedatum|data di nascita|data de nascimento|\bage\s*:\s*\d{2}\b|\b\d{2} years old\b",
    "marital_status": r"marital status|familienstand|situation de famille|estado civil|burgerlijke staat|stato civile|\bmarried\b|\bverheiratet\b|\bmariée?\b",
    "gender": r"\b(gender|sex|geschlecht|sexe|sexo|geslacht|sesso)\s*:",
    "nationality": r"\b(nationality|citizenship|staatsangehörigkeit|nationalité|nacionalidad|nationaliteit|nazionalità|nacionalidade)\b",
    "salary": r"\bsalary\b|expected (pay|compensation)|gehaltsvorstellung|\bgehalt\b|prétentions salariales|\bsalaire\b|pretensión salarial|\bsalario\b|salarisindicatie|\bretribuzione\b|pretensão salarial",
}
LONG_DASHES = (chr(0x2014), chr(0x2013))


class CannotRun(Exception):
    """The check could not run. Exit code 2, never a pass."""


class Report:
    def __init__(self, cc):
        self.cc, self.lines, self.fails, self.warns = cc, [], [], []

    def fail(self, msg):
        self.fails.append(msg)
        self.lines.append("FAIL  " + msg)

    def warn(self, msg):
        self.warns.append(msg)
        self.lines.append("WARN  " + msg)

    def info(self, msg):
        self.lines.append("PASS  " + msg)

    @property
    def ok(self):
        return not self.fails


def norm(s):
    s = unicodedata.normalize("NFKC", str(s or "")).casefold()
    return re.sub(r"\s+", " ", s).strip()


def _load_json(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise CannotRun(f"cannot read {p}: {e}") from None


def read_pdf(p):
    try:
        import pdfplumber
    except ImportError:
        raise CannotRun("pdfplumber is not installed, so the PDF cannot be read and nothing was checked. "
                        "Fix: pip install -r 02_ENGINE/requirements.txt") from None
    try:
        with pdfplumber.open(p) as pdf:
            pages = pdf.pages
            last = pages[-1] if pages else None
            fill = (max((c["bottom"] for c in last.chars), default=0) / last.height) if last else 0
            return {
                "pages": len(pages),
                "sizes": sorted({(round(pg.width, 1), round(pg.height, 1)) for pg in pages}),
                "images": sum(len(pg.images) for pg in pages),
                "font_min": min((c["size"] for pg in pages for c in pg.chars), default=None),
                "tables": sum(len(pg.find_tables()) for pg in pages),
                "text": "\n".join((pg.extract_text() or "") for pg in pages),
                "meta": {k: str(v) for k, v in (pdf.metadata or {}).items()},
                "last_fill": fill,
                "mb": Path(p).stat().st_size / 1e6,
            }
    except CannotRun:
        raise
    except Exception as e:  # a broken PDF must stop the check, not pass it
        raise CannotRun(f"cannot read the PDF {p}: {e}") from None


def paper_of(size):
    w, h = sorted(size)
    for name, (pw, ph) in PAPER_PT.items():
        if abs(w - pw) <= 3 and abs(h - ph) <= 3:
            return name
    return f"{w:.0f}x{h:.0f}pt"


def sections_from_text(text):
    """[(section, [lines])] from PDF text: lines before the first heading are contact."""
    out = [("contact", [])]
    for line in text.splitlines():
        key = norm(line).rstrip(":").strip()
        if key in HEADING_OF:
            out.append((HEADING_OF[key], []))
        else:
            out[-1][1].append(line)
    return [s for s in out if s[0] != "contact" or s[1]]


def guess_language(text):
    words = re.findall(r"[^\W\d_]+", norm(text))
    counts = sorted(((sum(w in sw for w in words), lang) for lang, sw in STOPWORDS.items()), reverse=True)
    (top, lang), (second, _) = counts[0], counts[1]
    return lang if top >= 10 and top >= 1.5 * max(second, 1) else None


def date_tokens(text):
    """[(token, format names it fits)] for every month-and-year date in the text."""
    found = []
    for m in re.finditer(r"\b([^\W\d_]{3,10})\.?\s+(\d{4})\b", text):
        w = norm(m.group(1))
        fits = set()
        if w in ABBR_MONTHS:
            fits.add("MMM YYYY")
        if w in FULL_MONTHS:
            fits.add("MMMM YYYY")
        if fits:
            found.append((m.group(0), fits))
    numeric = [
        (r"(?<![\d./-])(\d{1,2})/(\d{4})(?![\d/])", "MM/YYYY", 1),
        (r"(?<![\d./-])(\d{1,2})\.(\d{4})(?![\d.])", "MM.YYYY", 1),
        (r"(?<![\d./-])(\d{4})-(\d{1,2})(?![\d-])", "YYYY-MM", 2),
        (r"(?<![\d./-])(\d{4})\.(\d{1,2})(?![\d.])", "YYYY.MM", 2),
    ]
    for rx, fmt, mg in numeric:
        for m in re.finditer(rx, text):
            month = m.group(mg)
            if 1 <= int(month) <= 12:
                found.append((m.group(0), {fmt} if len(month) == 2 else set()))
    return found


def dob_strings(dob):
    try:
        d = date.fromisoformat(str(dob))
    except ValueError:
        return []
    mon = ENGLISH_MONTHS[d.month - 1]
    return [norm(x) for x in (
        d.isoformat(), f"{d.day:02}.{d.month:02}.{d.year}", f"{d.day}.{d.month}.{d.year}",
        f"{d.day:02}/{d.month:02}/{d.year}", f"{d.month:02}/{d.day:02}/{d.year}",
        f"{d.day} {mon} {d.year}", f"{mon} {d.day}, {d.year}")]


def career_stage(facts):
    edu = facts.get("education") or []
    if any(str(e.get("status", "")).lower() == "expected" for e in edu):
        return "student"
    ends = []
    for e in edu:
        try:
            ends.append(date.fromisoformat(str(e.get("end", "")) + "-01"))
        except ValueError:
            pass
    if ends and (date.today() - max(ends)).days <= 730:
        return "graduate"
    return "experienced"


def apply_variants(norms, build, stage, rep):
    have = {"cv_language": build.get("cv_language"), "employer_type": build.get("employer_type"),
            "seniority": stage}
    out = dict(norms)
    for v in norms.get("variants") or []:
        when = v.get("when") or {}
        if when and all(str(have.get(k) or "").lower() == str(val).lower() for k, val in when.items()):
            out.update(v.get("overrides") or {})
            rep.info(f"variant applied: {v.get('note') or when}")
    return out


def include_rule(rep, field, rule, shown, facts_has, what):
    if rule in ("never", "omit") and shown:
        rep.fail(f"{what} is on the CV, and {rep.cc} norms say {rule}")
    elif rule == "expected" and not shown:
        extra = "" if facts_has else " Facts hold none: stop and ask the owner."
        rep.fail(f"{what} is missing, and {rep.cc} norms say expected.{extra}")
    elif rule == "include" and facts_has and not shown:
        rep.warn(f"{what} is in facts but not on the CV, and {rep.cc} norms say include")
    else:
        rep.info(f"{field} ({rule})")


def check(cc, cv_path, build=None, facts=None, config=None):
    cv_path = Path(cv_path)
    code = str(cc or "").strip().upper()
    code = ledgecfg.CC_ALIASES.get(code, code)
    rep = Report(code)
    try:
        norms = ledgecfg.country_norms(code)
    except (LookupError, ValueError) as e:
        rep.fail(str(e))
        return rep

    pdf_path, build_data = None, None
    if cv_path.suffix.lower() == ".pdf":
        pdf_path = cv_path
        side = Path(build) if build else cv_path.with_name(cv_path.stem + ".build.json")
        if build or side.is_file():
            build_data = _load_json(side)
    elif cv_path.suffix.lower() == ".json":
        build_data = _load_json(cv_path)
        if build_data.get("pdf"):
            pdf_path = (cv_path.parent / build_data["pdf"])
            if not pdf_path.is_file():
                raise CannotRun(f"the build JSON names {pdf_path}, which does not exist")
    else:
        raise CannotRun(f"{cv_path} is neither a .pdf nor a build .json")
    if pdf_path is not None and not pdf_path.is_file():
        raise CannotRun(f"{pdf_path} does not exist")
    if build_data is not None and not isinstance(build_data, dict):
        raise CannotRun("the build JSON must be an object")
    b = build_data or {}

    if facts is None:
        try:
            facts = ledgecfg.facts()
        except (FileNotFoundError, ValueError) as e:
            raise CannotRun(str(e)) from None
    if config is None:
        try:
            config = ledgecfg.config()
        except (FileNotFoundError, ValueError) as e:
            config = {}
            rep.warn(f"no config read ({e}); style.cv_pages not applied")
    ident = facts.get("identity") or {}
    pdf = read_pdf(pdf_path) if pdf_path else None

    if b.get("country_code") and ledgecfg.CC_ALIASES.get(str(b["country_code"]).upper(), str(b["country_code"]).upper()) != code:
        rep.fail(f"build JSON was built for {b['country_code']}, checked for {code}")

    # sections and text: from the build JSON when given, else from the PDF
    if build_data is not None:
        secs = b.get("sections")
        if not isinstance(secs, list) or not b.get("cv_language"):
            raise CannotRun("the build JSON needs cv_language and a sections list")
        sections = [(str(s.get("name", "")), [str(x) for x in (s.get("text") or [])]) for s in secs]
    else:
        sections = sections_from_text(pdf["text"])
    text = "\n".join(line for _, lines in sections for line in lines)
    if pdf:
        text += "\n" + pdf["text"]
    ntext = norm(text)
    contact = norm("\n".join(l for n, ls in sections if n == "contact" for l in ls))
    shown = b.get("shown") or {}

    stage = b.get("career_stage") or career_stage(facts)
    norms = apply_variants(norms, b, stage, rep)

    status = norms.get("status")
    if status == "stub":
        rep.fail(f"{code} norms are a stub. ATLAS must research {code} before any CV goes there")
    elif status == "partial":
        rep.warn(f"{code} norms are partial: some rules have no dated source yet")

    # pages
    length = norms.get("length") or {}
    limit = length.get("max_pages_early_career") if stage in EARLY and length.get("max_pages_early_career") else length.get("max_pages")
    style_pages = (config.get("style") or {}).get("cv_pages")
    if isinstance(style_pages, int) and not isinstance(style_pages, bool) and style_pages >= 1:
        limit = min(limit, style_pages) if limit else style_pages
    pages = pdf["pages"] if pdf else b.get("pages")
    if pdf and b.get("pages") is not None and b["pages"] != pdf["pages"]:
        rep.fail(f"build JSON says {b['pages']} pages, the PDF has {pdf['pages']}")
    if not isinstance(pages, int):
        rep.fail("page count unknown: give the PDF or pages in the build JSON")
    elif limit and pages > limit:
        rep.fail(f"{pages} pages, limit for {code} ({stage}) is {limit}")
    else:
        rep.info(f"{pages} page(s), limit {limit}")
    if pdf and length.get("full_pages_only") and pdf["pages"] > 1 and pdf["last_fill"] < 0.5:
        rep.fail(f"last page is {pdf['last_fill']:.0%} full; {code} reads a part page as unfinished")

    # paper
    want = norms.get("paper")
    papers = [paper_of(s) for s in pdf["sizes"]] if pdf else ([b["paper"]] if b.get("paper") else [])
    if pdf and b.get("paper") and set(papers) != {b["paper"]}:
        rep.fail(f"build JSON says {b['paper']}, the PDF pages are {', '.join(papers)}")
    if not papers:
        rep.fail("paper size unknown: give the PDF or paper in the build JSON")
    elif set(papers) != {want}:
        rep.fail(f"paper is {', '.join(papers)}, {code} expects {want}")
    else:
        rep.info(f"paper {want}")

    # language
    lang_rule = norms.get("cv_language") or {}
    expected = [str(x).lower() for x in lang_rule.get("expected") or []]
    english_ok = lang_rule.get("english_ok")
    posting = str(b.get("posting_language") or "").lower()
    allowed = set(expected)
    if english_ok == "yes" or (english_ok == "if_posting_in_english" and posting == "en"):
        allowed.add("en")
    if english_ok == "by_employer":
        allowed.add("en")
        rep.warn(f"English is accepted by some {code} employers only: check this posting")
    declared = str(b.get("cv_language") or "").lower()
    guessed = guess_language(text)
    lang = declared or guessed
    if declared and guessed and guessed != declared:
        rep.fail(f"build JSON says the CV is in {declared}, but the text reads as {guessed}")
    if not lang:
        rep.fail("CV language unknown: set cv_language in the build JSON")
    elif lang not in allowed:
        rep.fail(f"CV is in {lang}, {code} accepts {', '.join(sorted(allowed)) or 'nothing listed'}")
    else:
        rep.info(f"language {lang}")
        if posting and posting in allowed and posting != lang:
            rep.warn(f"the posting is in {posting} and the CV in {lang}")

    # date format
    fmt = norms.get("date_format")
    tokens = date_tokens(text)
    if fmt == "YYYY":
        bad = [t for t, _ in tokens]
    else:
        bad = [t for t, fits in tokens if fmt not in fits]
    if bad:
        rep.fail(f"dates not in {fmt}: {', '.join(sorted(set(bad)))}")
    else:
        rep.info(f"dates in {fmt} ({len(tokens)} found)")

    # section order
    order = list(norms.get("section_order") or [])
    if stage in EARLY and norms.get("education_first_early_career") and "education" in order and "experience" in order:
        if order.index("education") > order.index("experience"):
            order.remove("education")
            order.insert(order.index("experience"), "education")
    names = [n for n, _ in sections]
    unknown = [n for n in names if n not in order]
    if unknown:
        rep.warn(f"sections not in the {code} order list: {', '.join(unknown)}")
    seen = [n for n in names if n in order]
    if seen != sorted(seen, key=order.index):
        rep.fail(f"section order is {' > '.join(seen)}; {code} wants {' > '.join(n for n in order if n in seen)}")
    else:
        rep.info("section order")

    # personal items
    photo_path = (ident.get("photo") or {}).get("path") if isinstance(ident.get("photo"), dict) else ident.get("photo")
    include_rule(rep, "photo", norms.get("photo"), bool(shown.get("photo")) or bool(pdf and pdf["images"]),
                 bool(photo_path), "a photo" + (f" ({pdf['images']} image(s) in the PDF)" if pdf and pdf["images"] else ""))
    dob_hit = bool(re.search(LABELS["date_of_birth"], ntext)) or any(s in ntext for s in dob_strings(ident.get("date_of_birth")))
    include_rule(rep, "date of birth", norms.get("date_of_birth"), bool(shown.get("date_of_birth")) or dob_hit,
                 bool(ident.get("date_of_birth")), "a date of birth or age")
    include_rule(rep, "marital status", norms.get("marital_status"),
                 bool(shown.get("marital_status")) or bool(re.search(LABELS["marital_status"], ntext)),
                 bool(ident.get("marital_status")), "marital status")
    include_rule(rep, "gender", norms.get("gender"), bool(shown.get("gender")) or bool(re.search(LABELS["gender"], ntext)),
                 bool(ident.get("gender")), "gender")

    permits = [w for w in facts.get("work_authorisation") or [] if str(w.get("country", "")).upper() == code]
    permit_line = next((w.get("cv_line") for w in permits if w.get("cv_line")), "")
    permit_shown = bool(shown.get("work_permit_line")) or bool(permit_line and norm(permit_line) in ntext)
    nat_shown = bool(shown.get("nationality")) or bool(re.search(LABELS["nationality"], ntext))
    nat_rule = norms.get("nationality_line")
    if nat_rule in ("never", "omit") and nat_shown:
        rep.fail(f"a nationality line is on the CV, and {code} norms say {nat_rule}")
    elif nat_rule == "with_permit_only" and nat_shown and not permit_shown:
        rep.fail("a nationality is on the CV with no work permit line beside it")
    elif nat_rule == "include" and ident.get("nationalities") and not nat_shown:
        rep.warn(f"no nationality line, and {code} norms say include")
    else:
        rep.info(f"nationality line ({nat_rule})")
    wp_rule = norms.get("work_permit_line")
    if wp_rule in ("omit", "form_only") and permit_shown:
        rep.fail(f"a work permit line is on the CV, and {code} norms say {wp_rule}")
    elif wp_rule == "expected" and not permit_shown:
        rep.fail(f"no work permit line, {code} norms say expected" +
                 ("" if permit_line else f". Facts hold no cv_line for {code}: stop and ask the owner."))
    elif wp_rule == "one_line_header" and permit_line and not permit_shown:
        rep.warn(f"facts hold a {code} work permit line that is not on the CV")
    else:
        rep.info(f"work permit line ({wp_rule})")

    addr = ident.get("address") or {}
    street = norm(addr.get("street"))
    city = norm(addr.get("city"))
    level = shown.get("address")
    if street and street in ntext:
        level = "full"
    elif not level and city and city in contact:
        level = "city_country"
    rule = norms.get("address_detail")
    if rule == "city_country" and level == "full":
        rep.fail(f"a street address is on the CV, {code} wants city and country only")
    elif rule == "none" and level in ("full", "city_country"):
        rep.fail(f"an address is in the contact block, {code} wants none")
    else:
        rep.info(f"address detail ({rule})")

    include_rule(rep, "summary", norms.get("summary"), "summary" in names,
                 bool((facts.get("summary") or {}).get("text")), "a summary")
    include_rule(rep, "interests", norms.get("hobbies"), "interests" in names,
                 bool((facts.get("interests") or {}).get("text")), "an interests section")

    if norms.get("europass") == "avoid" and (b.get("europass") or "europass" in ntext):
        rep.fail(f"a Europass layout or mention, {code} norms say avoid")
    else:
        rep.info(f"europass ({norms.get('europass')})")

    refs = facts.get("references") or []
    named = {norm(r.get("name")) for r in refs if r.get("name") and norm(r.get("name")) in ntext}
    named |= {norm(x) for x in shown.get("referees") or []}
    ref_rule = norms.get("references")
    if ref_rule in ("omit", "on_request") and named:
        rep.fail(f"referees are named on the CV, {code} norms say {ref_rule}")
    elif named:
        ok_names = {norm(r.get("name")) for r in refs if r.get("consent_given") is True}
        no_consent = sorted(named - ok_names)
        if no_consent:
            rep.fail(f"referees named without consent in facts: {', '.join(no_consent)}")
        else:
            rep.info(f"references ({ref_rule})")
    else:
        rep.info(f"references ({ref_rule})")

    if not (norms.get("salary") or {}).get("on_cv") and (shown.get("salary") or re.search(LABELS["salary"], ntext)):
        rep.fail(f"a pay figure or salary line is on the CV, {code} norms keep pay off the CV")
    else:
        rep.info("salary")

    sig = norms.get("signature") or {}
    if sig.get("cv") == "expected" and not shown.get("signature"):
        rep.fail(f"{code} expects a signed CV and the build JSON does not show a signature" +
                 ("" if (facts.get("signature") or {}).get("image_path") else ". Facts hold no signature: stop and ask the owner."))
    elif sig.get("cv") == "no" and shown.get("signature"):
        rep.warn(f"a signature on the CV is not the habit in {code}")
    else:
        rep.info(f"signature ({sig.get('cv')})")
    if sig.get("date_and_place_on_cv") and not shown.get("date_and_place"):
        rep.warn(f"{code} habit is a place and date line on the CV")

    grades = norms.get("grades") or {}
    for e in facts.get("education") or []:
        g = e.get("grade") or {}
        for c in g.get("conversions") or []:
            if c.get("value") and not c.get("issued_by") and norm(c["value"]) in ntext:
                rep.fail(f"converted grade {c['value']} is on the CV but no official body issued it")
        as_written = norm(g.get("as_written"))
        if as_written and grades.get("show") == "omit" and as_written in ntext:
            rep.fail(f"a grade is on the CV, {code} norms say omit grades")
        if as_written and grades.get("show") == "expected" and as_written not in ntext:
            rep.fail(f"grade {g.get('as_written')} is missing, {code} norms say grades are expected")

    layout = norms.get("layout") or {}
    lb = b.get("layout") or {}
    if (lb.get("columns") or 1) > 1:
        rep.fail(f"{lb['columns']} columns; one column always")
    if layout.get("no_tables_or_text_boxes") and (lb.get("tables_or_text_boxes") or (pdf and pdf["tables"])):
        rep.fail(f"a table or text box on the CV; parsers in {code} drop their text")
    fmin = pdf["font_min"] if pdf and pdf["font_min"] is not None else lb.get("font_pt_min")
    if layout.get("font_pt_min") and fmin is not None and fmin < layout["font_pt_min"] - 0.05:
        rep.fail(f"text at {fmin:.1f}pt, {code} minimum is {layout['font_pt_min']}pt")
    if pdf:
        if layout.get("file_format") == "docx":
            rep.fail(f"{code} expects a .docx file, this is a PDF")
        if layout.get("max_file_mb") and pdf["mb"] > layout["max_file_mb"]:
            rep.fail(f"file is {pdf['mb']:.1f} MB, {code} limit is {layout['max_file_mb']} MB")
        meta = pdf["meta"]
        if meta.get("Keywords", "").strip():
            rep.fail("the PDF keywords field is filled; no keyword lists in PDF metadata")
        for k in ("Title", "Subject", "Author"):
            if len(re.split(r"[,;|]", meta.get(k, ""))) >= 4:
                rep.fail(f"the PDF {k} field reads as a keyword list")
        docname = norm(norms.get("document_name"))
        if docname and docname not in norm(meta.get("Title")):
            rep.warn(f"PDF title does not use the {code} document name \"{norms.get('document_name')}\"")
    if b.get("document_name") and norm(b["document_name"]) != norm(norms.get("document_name")):
        rep.warn(f"document is called {b['document_name']}, {code} calls it {norms.get('document_name')}")
    rep.info("layout")

    if any(d in text for d in LONG_DASHES):
        rep.fail("a long dash is on the CV")

    return rep


def main(argv):
    args = list(argv)
    build = None
    if "--build" in args:
        i = args.index("--build")
        if i + 1 >= len(args):
            print(__doc__.split("\n\n")[1])
            return 2
        build = args[i + 1]
        del args[i:i + 2]
    if len(args) != 2:
        print("usage: country_norms_check.py CC path/to/cv.pdf|cv.build.json [--build cv.build.json]")
        return 2
    try:
        rep = check(args[0], args[1], build=build)
    except CannotRun as e:
        print(f"\n  COUNTRY NORMS CHECK COULD NOT RUN: {e}\n  This is not a pass.")
        return 2
    print(f"country norms check, {rep.cc}, {args[1]}")
    for line in rep.lines:
        print("  " + line)
    print(f"\n  {'PASS' if rep.ok else 'FAIL'}: {len(rep.fails)} fail, {len(rep.warns)} warn")
    return 0 if rep.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
