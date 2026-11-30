#!/usr/bin/env python3
"""letter.py: renders and checks one cover letter from 02_ENGINE/letter_entries/<slug>.json.

Nothing may appear in a letter that is not in 01_PROFILE/facts.json, the owner's config, or the posting.
The country of the posting decides the paper, the word cap, the date line and whether a letter is the habit
(02_ENGINE/country_norms/<CC>.json, field cover_letter).

Checks, before rendering (on the entry text):
  1. the letter order: found, duty (one or more), project (none or more), why, goal, availability
  2. the goal paragraph holds the owner's 5-year goal and the availability paragraph the facts line
  3. no banned words (facts.banned and the AI-tell list), no em or en dashes
  4. every number in the letter is one the facts, the posting role, the goal or the availability line hold
  5. at most min(style.letter_words_max, norms cover_letter.words_max) words
Checks, after rendering (on the PDF):
  6. exactly one page, nothing below 8.5pt, no images
  7. the owner's email and LinkedIn are clickable
  8. the date printed on the name line is the date this build meant to print
  9. the page is not more than 97 per cent full

USAGE
  python3 02_ENGINE/letter.py example-gmbh-data-analyst
  LETTER_DATE=2026-11-20 python3 02_ENGINE/letter.py <slug> --rebuild     # reproduce a letter already sent

Writes 05_OUTPUT/tailored/<First>_<Last>_Cover_Letter_<SLUG>_vN.pdf, never over an existing file, and one
line in 02_ENGINE/letter_log.tsv.

EXIT CODES
  0  built and every check passed
  1  a check failed. Do not send the file.
  2  could not run (bad slug, missing facts or norms, stale LETTER_DATE, or no letter is wanted here)
"""
import datetime
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "07_OPS"))
sys.path.insert(0, HERE)
import ledgecfg  # noqa: E402
import letters as G  # noqa: E402

MIN_PT = 8.5
NAVY = (16, 19, 23)
GREY = (74, 80, 88)
STALE_DAYS = 2
ORDER = re.compile(r"^found (duty )+(project )*why goal availability $")
DASHES = (chr(0x2014), chr(0x2013))
AI_TELLS = ["leverage", "robust", "seamless", "delve", "passionate about", "spearheaded", "holistic", "testament to",
            "deep dive", "streamline", "empower", "i am writing to apply", "i am excited", "synergy", "cutting edge"]
FONT_DIRS = [os.path.join(HERE, "fonts"), "/System/Library/Fonts/Supplemental", "/Library/Fonts"]
FONT_FILES = [("Carlito-Regular.ttf", "Carlito-Bold.ttf"), ("Arial.ttf", "Arial Bold.ttf")]


def _flat(s):
    """Line wraps, soft hyphens and hyphens become one space, so a wrapped banned term cannot hide."""
    return re.sub(r"[\s­\-]+", " ", s or "").strip().lower()


def letter_date():
    d = os.environ.get("LETTER_DATE")
    return datetime.date.fromisoformat(d) if d else datetime.date.today()


def guard_date(rebuild=False):
    """A LETTER_DATE left set in a shell backdates every later letter. Refuse it unless --rebuild says so."""
    d = letter_date()
    age = (datetime.date.today() - d).days
    if age > STALE_DAYS and not rebuild:
        print(f"CANNOT RUN: LETTER_DATE is {d.isoformat()}, {age} days old. A letter dated days before it arrives reads as recycled.")
        print("  Live build: unset LETTER_DATE.  Reproducing a letter already sent on that date: add --rebuild")
        sys.exit(2)
    return d


def date_text(d, cc, place=""):
    s = f"{d.strftime('%B')} {d.day}, {d.year}" if cc == "US" else f"{d.day} {d.strftime('%B')} {d.year}"
    return f"{place}, {s}" if place else s


def banned_terms(facts):
    b = facts.get("banned") or {}
    out = [str(x) for x in (b.get("never_appears") or []) + (b.get("never_about_self") or [])]
    out += [str(x.get("phrase", "")) for x in b.get("true_but_risky") or [] if isinstance(x, dict)]
    return [x for x in out + AI_TELLS if x.strip()]


def verified_corpus(facts, cfg, L):
    """Every string a number in the letter may come from."""
    parts = [L["role"], L["company"], G.goal_for(cfg, L["track"])]

    def walk(v):
        if isinstance(v, dict):
            if v.get("verified") is False:
                return
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, (str, int, float)) and not isinstance(v, bool):
            parts.append(str(v))
    walk({k: v for k, v in facts.items() if k not in ("banned", "references", "_about")})
    return "\n".join(parts)


def word_cap(cfg, norms):
    caps = [(cfg.get("style") or {}).get("letter_words_max"), (norms.get("cover_letter") or {}).get("words_max")]
    caps = [c for c in caps if isinstance(c, int) and c > 0]
    return min(caps) if caps else 400


def precheck(L, facts, cfg, norms):
    """(ok, messages) on the entry text, before anything is rendered."""
    msgs, ok = [], True

    def res(passed, good, bad):
        nonlocal ok
        ok = ok and passed
        msgs.append(("PASS  " + good) if passed else ("FAIL  " + bad))

    paras = L["paras"]
    kinds = "".join(f"{p.get('kind')} " for p in paras if isinstance(p, dict))
    res(len(kinds.split()) == len(paras) and bool(ORDER.match(kinds)), "letter order: found, duties, projects, why, goal, availability",
        f"letter order is [{kinds.strip()}]; it must be found, duty (1 or more), project (0 or more), why, goal, availability")
    by = {}
    for p in paras:
        if isinstance(p, dict):
            by.setdefault(p.get("kind"), []).append(str(p.get("text", "")))
    goal = G.goal_for(cfg, L["track"])
    avail = G.tokens(facts, cfg, L["track"])["AVAIL"]
    res(any(goal in t for t in by.get("goal", [])), "the 5-year goal is stated as the config words it",
        "the goal paragraph does not hold config goals.five_year (write @GOAL)")
    res(any(avail in t for t in by.get("availability", [])), "availability is the facts line, once",
        "the availability paragraph does not hold the facts line (write @AVAIL)")
    body = "\n".join([L["greeting"]] + [str(p.get("text", "")) for p in paras if isinstance(p, dict)] + [L["close"]])
    flat = _flat(body)
    hits = [b for b in banned_terms(facts) if re.search(r"(?<!\w)" + re.escape(_flat(b)) + r"(?!\w)", flat)]
    res(not hits, "no banned words", f"banned words: {hits}")
    res(not any(d in body for d in DASHES) and " - " not in body, "no em or en dashes", "a long dash or a spaced hyphen used as a dash")
    corpus = verified_corpus(facts, cfg, L)
    # The found paragraph is the owner's own account of how they met the role (a date, an event); it is
    # confirmed with the owner, not with facts.json. Every other number must come from a verified line.
    claims = "\n".join(str(p.get("text", "")) for p in paras if isinstance(p, dict) and p.get("kind") != "found")
    nums = sorted({n for n in re.findall(r"\d+(?:[.,]\d+)*", claims) if n not in corpus})
    res(not nums, "every number outside the found paragraph is in the verified facts", f"numbers with no verified source: {nums}")
    n, cap = len(re.findall(r"\b[\w'.]+\b", body)), word_cap(cfg, norms)
    res(n <= cap, f"{n} words, cap {cap}", f"{n} words, over the cap of {cap}")
    return ok, msgs


def fonts():
    for d in FONT_DIRS:
        for reg, bold in FONT_FILES:
            if os.path.isfile(os.path.join(d, reg)) and os.path.isfile(os.path.join(d, bold)):
                return os.path.join(d, reg), os.path.join(d, bold)
    raise FileNotFoundError("no font found. Put Carlito-Regular.ttf and Carlito-Bold.ttf in 02_ENGINE/fonts/ "
                            "(free, SIL Open Font Licence).")


def hex_rgb(h):
    h = str(h or "#1155CC").lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if re.fullmatch(r"[0-9a-fA-F]{6}", h) else (17, 85, 204)


def out_path(facts, slug):
    ident = facts.get("identity") or {}
    stem = re.sub(r"[^A-Za-z0-9]+", "_", f"{ident.get('first_name', '')} {ident.get('last_name', '')}").strip("_") or "Owner"
    folder = ledgecfg.path("05_OUTPUT", "tailored")
    n = 1
    while (folder / f"{stem}_Cover_Letter_{slug}_v{n}.pdf").exists():
        n += 1
    return folder / f"{stem}_Cover_Letter_{slug}_v{n}.pdf"


def contact(facts):
    ident = facts.get("identity") or {}
    c, a = ident.get("contact") or {}, ident.get("address") or {}
    place = ", ".join(x for x in (a.get("city"), a.get("country")) if x)
    return [x for x in (c.get("email"), c.get("phone"), place, c.get("linkedin")) if x]


def build(L, facts, cfg, norms, slug, when):
    from fpdf import FPDF
    reg, bold = fonts()
    link = hex_rgb((cfg.get("style") or {}).get("link_colour"))
    cc = norms["country_code"]
    ident = facts.get("identity") or {}
    name = ident.get("cv_name") or ident.get("full_legal_name", "")
    pdf = FPDF(orientation="P", unit="mm", format="Letter" if norms.get("paper") == "Letter" else "A4")
    pdf.add_font("Body", "", reg)
    pdf.add_font("Body", "B", bold)
    pdf.set_title(f"{name} cover letter, {L['company']}")
    pdf.set_author(name)
    pdf.set_subject(L["role"])
    pdf.set_lang(L.get("language", "en"))
    pdf.set_auto_page_break(auto=False)
    pdf.set_margins(14, 12, 14)
    pdf.add_page()
    W = pdf.w - pdf.l_margin - pdf.r_margin

    def sf(style, size):
        if size < MIN_PT:
            raise ValueError(f"refusing to render at {size}pt, below {MIN_PT}pt")
        pdf.set_font("Body", style, size)

    place = (facts.get("signature") or {}).get("place_for_dating", "") if (norms.get("cover_letter") or {}).get("date_and_place") else ""
    y = pdf.get_y()
    sf("B", 17)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 7.4, name, new_x="LMARGIN", new_y="NEXT")
    y_after = pdf.get_y()
    sf("", 8.6)
    pdf.set_text_color(*GREY)
    pdf.set_xy(pdf.l_margin, y)
    pdf.cell(W, 7.4, date_text(when, cc, place), align="R")
    pdf.set_xy(pdf.l_margin, y_after)
    sf("", 9.4)
    pdf.cell(0, 4, L["role"].upper(), new_x="LMARGIN", new_y="NEXT")
    sf("", 8.6)
    for i, part in enumerate(contact(facts)):
        if i:
            pdf.write(3.8, "  |  ")
        uri = f"mailto:{part}" if "@" in part else part if part.startswith("http") else None
        if uri:
            pdf.set_text_color(*link)
            pdf.write(3.8, part, uri)
            pdf.set_text_color(*GREY)
        else:
            pdf.write(3.8, part)
    pdf.ln(3.8)
    pdf.ln(3)
    sf("", 9.4)
    pdf.set_text_color(0, 0, 0)
    for text, gap in [(L["greeting"], 2.4)] + [(p["text"], 2.4) for p in L["paras"]] + [(L["close"], 1.2)]:
        pdf.multi_cell(W, 4.4, text, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(gap)
    sf("B", 9.4)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 4.4, name, new_x="LMARGIN", new_y="NEXT")
    p = out_path(facts, slug)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = bytes(pdf.output())
    with open(p, "xb") as f:   # x: never over an existing file
        f.write(data)
    return p


def verify(path, facts, want_date):
    import pdfplumber
    msgs, ok = [], True

    def res(passed, good, bad):
        nonlocal ok
        ok = ok and passed
        msgs.append(("PASS  " + good) if passed else ("FAIL  " + bad))

    c = (facts.get("identity") or {}).get("contact") or {}
    email, linkedin = str(c.get("email", "")).lower(), str(c.get("linkedin", "")).lower().rstrip("/")
    with pdfplumber.open(path) as pdf:
        res(len(pdf.pages) == 1, "one page", f"{len(pdf.pages)} pages, must be exactly 1")
        pg = pdf.pages[0]
        small = sorted({round(ch["size"], 2) for ch in pg.chars if ch["size"] < MIN_PT - 0.05})
        res(not small, f"no text below {MIN_PT}pt", f"text below {MIN_PT}pt at {small}")
        res(not pg.images, "no images, all real text", f"{len(pg.images)} image(s)")
        uris = [str(h.get("uri", "")).lower().rstrip("/") for h in pg.hyperlinks]
        need = [x for x, v, u in (("email", email, f"mailto:{email}"), ("LinkedIn", linkedin, linkedin)) if not v or u not in uris]
        res(not need, "email and LinkedIn both clickable", f"not clickable: {', '.join(need)}")
        text = pg.extract_text() or ""
        hits = [b for b in banned_terms(facts) if _flat(b) in _flat(text)]
        res(not hits and not any(d in text for d in DASHES), "no banned words or dashes on the page", f"on the page: {hits or 'a dash'}")
        head = "\n".join(text.splitlines()[:3])
        res(want_date in head, f"dated {want_date} on the name line", f"the name line does not carry {want_date!r}")
        words = pg.extract_words()
        fill = max(w["bottom"] for w in words) / pg.height * 100 if words else 0
        res(fill <= 97, f"page {fill:.0f}% full", f"page {fill:.0f}% full, will overflow")
    return ok, msgs


def log_letter(slug, ok, path, when):
    line = "\t".join([datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), slug, "PASS" if ok else "FAIL",
                      path.name if path else "", str(path.stat().st_size) if path else "0", when.isoformat()])
    try:
        with open(ledgecfg.path("02_ENGINE", "letter_log.tsv"), "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError as e:
        print(f"  WARN  could not write the letter log: {e}")


def main(argv):
    rebuild = "--rebuild" in argv
    names = [a for a in argv if not a.startswith("-")]
    if not names:
        print("CANNOT RUN: give a slug.  python3 02_ENGINE/letter.py <slug> [--rebuild]")
        return 2
    slug = names[0]
    if ledgecfg.stopped():
        print(f"STOPPED: {ledgecfg.path(ledgecfg.STOP_NAME)} exists. Nothing is built until the owner moves it away.")
        return 2
    when = guard_date(rebuild)
    try:
        facts, cfg = ledgecfg.facts(), ledgecfg.config()
        L = G.load(slug, facts, cfg)
        norms = ledgecfg.country_norms(L["country"])
    except (ValueError, LookupError, FileNotFoundError) as e:
        print(f"CANNOT RUN: {e}")
        return 2
    habit = (norms.get("cover_letter") or {}).get("habit", "optional")
    if L.get("form_field") is not True and L.get("channel") != "email":
        if habit != "expected":
            print(f"NO LETTER: the form has no cover letter field and in {L['country']} a letter is {habit}. Nothing was built.")
            return 2
        print(f"  NOTE  no cover letter field, but in {L['country']} a letter is expected: attach it only where the form takes files.")
    ok, msgs = precheck(L, facts, cfg, norms)
    print("\n".join("  " + m for m in msgs))
    if not ok:
        log_letter(slug, False, None, when)
        print("\n  LETTER REFUSED before rendering. Fix the entry. Nothing was built.")
        return 1
    path = build(L, facts, cfg, norms, slug, when)
    place = (facts.get("signature") or {}).get("place_for_dating", "") if (norms.get("cover_letter") or {}).get("date_and_place") else ""
    ok, msgs = verify(path, facts, date_text(when, norms["country_code"], place))
    log_letter(slug, ok, path, when)
    print(f"Written: {path}  size={path.stat().st_size}")
    print("\n".join("  " + m for m in msgs))
    if not ok:
        print("\n  LETTER FAILED VERIFICATION. Do not send this file.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
