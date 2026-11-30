#!/usr/bin/env python3
"""cv_render.py: draws a CV model as a PDF. One column, real text, every line placed by hand.

build.py makes the model from facts.json, the plan and the country norms, then calls render().
This file decides nothing about content: it draws what it is given, and it reports every change it
had to make (a margin narrowed, a line wrapped, a line cut) so nothing changes silently.

What makes the page strong (kept from many rounds of recruiter, ATS and layout panels):
  - One column, no tables, no text boxes, no images except a photo or signature the norms ask for.
    Parsers read two columns as one jumbled line.
  - Carlito (the letter widths of Calibri, free under the SIL Open Font License, in fonts/).
    Type is never shrunk to make content fit. Body 10.5 pt, headings 11 pt bold capitals over a
    thin rule, the name 14 pt bold. Nothing below the norms' font_pt_min.
  - Dates and places are right aligned on the entry's own line, with a real space before them so
    a parser reads "Example GmbH Jan 2026 to Jul 2026" and not "GmbHJan".
  - A firm's few-word descriptor sits after its name in grey ("Example GmbH | B2B software"):
    a recruiter who has never heard of the firm still knows what it does in one glance.
  - Lines do not wrap if a margin change can stop it: side margins go from 19 mm down to 15 mm
    first. A line that still does not fit wraps, and the build log says which one (a one-line
    bullet reads faster; shorten it in facts.json).
  - The page is filled, not padded: line pitch 12 to 13 pt and the gaps between entries and before
    headings grow together (up to 1.6 times) until the text ends exactly at the bottom margin.
    The text edges are measured from the rendered PDF and corrected until they sit within 0.03 mm
    of the margins.
  - If the page runs long, lines are cut in the plan's cut_order (weakest first) and every cut is
    printed. The line that answers the posting's top must-have is last in that order.
  - Clickable links look clickable: email and links in the owner's link colour with a small drawn
    north-east arrow. The arrow is vector lines, not a glyph, so text extractors and every ATS read the
    contact line unchanged.
  - PDF title is "<name> <document name>", author the owner, no keyword field: no hidden text.

Model (a dict):
  title, author, subject, lang ("en-GB"), paper ("A4" or "Letter"), max_pages, min_pt,
  link_rgb (r, g, b), name, photo (path or None),
  header: [ [(text, uri or None), ...], ... ]   each inner list is one line; a uri makes a link
  sections: [ {"key", "heading", "entries": [entry], "lines": [(label, text)]} ]
     entry: {"id", "org", "descriptor", "when", "title", "place", "subline", "one_line",
             "bullets": [(id, text)]}
  footer: [ [(text, None)] ]                     lines after the last section (place and date)
  signature: path or None                        drawn under the footer lines
  cut_order: [id, ...]                           bullet or entry ids
"""
import io
import os

from fpdf import FPDF

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "Carlito"
FONT_DIRS = [os.path.join(HERE, "fonts"), "/Library/Fonts", os.path.expanduser("~/Library/Fonts"),
             "/usr/share/fonts/truetype/crosextra", "/usr/share/fonts/crosextra"]
FACES = {"": "Carlito-Regular.ttf", "B": "Carlito-Bold.ttf", "I": "Carlito-Italic.ttf"}

NAVY, GREY, BLACK = (15, 39, 64), (0x44, 0x4B, 0x52), (0, 0, 0)
PT = 25.4 / 72.0                      # mm per point
PAPER_MM = {"A4": (210.0, 297.0), "Letter": (215.9, 279.4)}
TOP = BOTTOM = 19.0                   # mm, text edges
SIDE, SIDE_MIN = 19.0, 15.0           # mm
BODY, HEAD, NAME_PT = 10.5, 11.0, 14.0
PITCH_MIN, PITCH_MAX = 12.0, 13.0     # pt
GAP_ENTRY, GAP_HEAD, GAP_GROW_MAX = 6.0, 10.0, 1.6   # fill with content, not air
NAME_TO_CONTACT = 17.0                # pt, baseline to baseline
RULE_BELOW, AFTER_RULE = 3.0, 15.0    # pt: heading baseline to rule, rule to next baseline
ASC, DESC = 0.75, 0.25                # Carlito, share of the size above and below the baseline
BULLET, BULLET_X, TEXT_X = chr(0x2022), 0.8, 4.0   # mm from the left margin
DATE_GAP = 4.0                        # mm, least white space before a right-aligned date or place
ORG_SEP = " | "
HEADER_SEP = " | "
ARROW_GAP, ARROW_K, ARROW_LW = 0.7, 0.42, 0.22
PHOTO_W, PHOTO_H, PHOTO_GAP = 28.0, 35.0, 4.0   # mm
SIG_W, SIG_H = 40.0, 14.0                       # mm


class CannotRun(Exception):
    pass


def font_dir():
    cands = ([os.environ["CARLITO_DIR"]] if os.environ.get("CARLITO_DIR") else []) + FONT_DIRS
    for d in cands:
        if all(os.path.exists(os.path.join(d, f)) for f in FACES.values()):
            return d
    raise CannotRun("Carlito not found in " + ", ".join(cands) + ". It ships in 02_ENGINE/fonts/; set CARLITO_DIR "
                    "if you moved it. The engine does not swap in another font: it would render a different document.")


class Page:
    def __init__(self, m):
        self.m = m
        self.w, self.h = PAPER_MM[m.get("paper", "A4")]

    def new_pdf(self):
        pdf = FPDF(orientation="P", unit="mm", format=(self.w, self.h))
        pdf.set_auto_page_break(False)
        pdf.set_margins(0, 0, 0)
        d = font_dir()
        for style, f in FACES.items():
            pdf.add_font(FONT, style, os.path.join(d, f))
        pdf.set_title(self.m["title"])
        pdf.set_author(self.m.get("author", ""))
        pdf.set_subject(self.m.get("subject", "CV"))
        pdf.set_creator(self.m.get("author", ""))
        pdf.set_lang(self.m.get("lang", "en"))
        return pdf


def width(pdf, text, style="", size=BODY):
    pdf.set_font(FONT, style, size)
    return pdf.get_string_width(text)


def wrap(pdf, text, maxw, style=""):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and width(pdf, t, style) > maxw:
            out.append(cur)
            cur = w
        else:
            cur = t
    return out + ([cur] if cur else [])


# ------------------------------------------------------------------ rows
def rows_for(m, pdf, side, page_w, log, wrap_ok=True):
    """[(kind, advance, payload)] top to bottom. advance names a spacing rule, or a number of points."""
    avail = page_w - 2 * side
    head_avail = avail - ((PHOTO_W + PHOTO_GAP) if m.get("photo") else 0.0)
    R = [("name", "first", m["name"])]
    for i, segs in enumerate(m.get("header") or []):
        for line in split_header(pdf, segs, head_avail):
            R.append(("header", "n2c" if len(R) == 1 else "line", line))
    if m.get("photo"):
        est = ASC * NAME_PT + sum(NAME_TO_CONTACT if a == "n2c" else PITCH_MAX for _, a, _ in R[1:])
        pad = max(0.0, (PHOTO_H / PT) - est - GAP_HEAD)
        R.append(("pad", pad, None))
    for s in m["sections"]:
        R.append(("heading", "head", s["heading"]))
        first = True
        for e in s.get("entries") or []:
            adv = "afterhead" if first else "entry"
            first = False
            if e.get("one_line"):
                R.append(("oneline", adv, e))
                if e.get("subline") or (e.get("place") and not e.get("when")):
                    R.append(("subline", "line", e))
            else:
                R.append(("org", adv, e))
                if e.get("title") or e.get("place"):
                    R.append(("title", "line", e))
            for bid, text in e.get("bullets") or []:
                parts = [text] if not wrap_ok or TEXT_X + width(pdf, text) <= avail else wrap(pdf, text, avail - TEXT_X)
                if len(parts) > 1:
                    log.append(f"WRAPPED: {bid} runs {len(parts)} lines (a one-line bullet reads faster; shorten it in facts.json)")
                R.append(("bullet", "line", (bid, parts[0])))
                R += [("cont", "line", (bid, p)) for p in parts[1:]]
        for label, text in s.get("lines") or []:
            adv = "afterhead" if first else "line"
            first = False
            lw = width(pdf, label, "B") if label else 0.0
            parts = [text] if not wrap_ok or lw + width(pdf, text) <= avail else wrap(pdf, text, avail - lw)
            R.append(("skill", adv, (label, parts[0])))
            R += [("skillcont", "line", ("", p, lw)) for p in parts[1:]]
    for i, segs in enumerate(m.get("footer") or []):
        R.append(("header", "head" if i == 0 else "line", segs))
    if m.get("signature"):
        R.append(("signature", SIG_H / PT + PITCH_MIN, None))
    return R


def split_header(pdf, segs, avail):
    """One header line, split at its separators into as few lines as fit."""
    if seg_width(pdf, segs) <= avail:
        return [segs]
    lines, cur = [], []
    for s in segs:
        if s[0] == HEADER_SEP:
            continue
        trial = cur + ([(HEADER_SEP, None)] if cur else []) + [s]
        if cur and seg_width(pdf, trial) > avail:
            lines.append(cur)
            cur = [s]
        else:
            cur = trial
    return lines + ([cur] if cur else [])


def seg_width(pdf, segs):
    return sum(width(pdf, t) + ((ARROW_GAP + ARROW_K * BODY * PT) if u else 0.0) for t, u in segs)


def row_width(pdf, kind, x):
    if kind == "name":
        return width(pdf, x, "B", NAME_PT)
    if kind == "header":
        return seg_width(pdf, x)
    if kind == "heading":
        return width(pdf, x, "B", HEAD)
    if kind in ("org", "oneline"):
        w = width(pdf, x["org"], "B")
        if kind == "oneline":
            w += width(pdf, ", ") + width(pdf, x.get("title", ""), "I") if x.get("title") else 0.0
        elif x.get("descriptor"):
            w += width(pdf, ORG_SEP + x["descriptor"])
        return w + (DATE_GAP + width(pdf, x["when"]) if x.get("when") else 0.0)
    if kind == "subline":
        return width(pdf, x.get("subline", "")) + (DATE_GAP + width(pdf, x["place"]) if x.get("place") else 0.0)
    if kind == "title":
        w = width(pdf, x["title"], "I") if x.get("title") else 0.0
        return w + ((DATE_GAP if x.get("title") else 0.0) + width(pdf, x["place"]) if x.get("place") else 0.0)
    if kind in ("bullet", "cont"):
        return TEXT_X + width(pdf, x[1])
    if kind == "skill":
        return width(pdf, x[0], "B") + width(pdf, x[1])
    if kind == "skillcont":
        return x[2] + width(pdf, x[1])
    return 0.0


def label(x):
    if isinstance(x, dict):
        return x.get("org", "")
    if isinstance(x, (list, tuple)):
        return "".join(p[0] if isinstance(p, tuple) else str(p) for p in x)
    return str(x or "")


def fit_problems(pdf, R, side, page_w, photo):
    out = []
    for k, _, x in R:
        avail = page_w - 2 * side - ((PHOTO_W + PHOTO_GAP) if photo and k in ("name", "header") else 0.0)
        w = row_width(pdf, k, x)
        if w > avail + 1e-6:
            out.append((k, label(x), w, avail))
    return out


# ------------------------------------------------------------------ vertical solve
def adv_table(p, ge, gh):
    return {"first": 0.0, "n2c": NAME_TO_CONTACT, "line": p, "entry": p + ge, "head": p + gh,
            "afterhead": RULE_BELOW + AFTER_RULE, "pagetop": 0.0}


def advances(R, p, ge, gh):
    t = adv_table(p, ge, gh)
    return [a if isinstance(a, (int, float)) else t[a] for _, a, _ in R]


def first_size(R):
    return NAME_PT if R and R[0][0] == "name" else (HEAD if R and R[0][0] == "heading" else BODY)


def solve(R, avail_pt, stretch=True):
    """(pitch, entry gap, heading gap, growth) that fills avail_pt exactly, or None if it cannot fit."""
    n_line = sum(1 for r in R if r[1] == "line")
    n_e = sum(1 for r in R if r[1] == "entry")
    n_h = sum(1 for r in R if r[1] == "head")
    fixed = ASC * first_size(R) + DESC * BODY + sum(advances(R, 0.0, 0.0, 0.0))
    n_p, gaps = n_line + n_e + n_h, GAP_ENTRY * n_e + GAP_HEAD * n_h
    if n_p == 0:
        return (PITCH_MAX, GAP_ENTRY, GAP_HEAD, 1.0) if fixed <= avail_pt else None
    p = (avail_pt - fixed - gaps) / n_p
    if p < PITCH_MIN - 1e-9:
        return None
    if not stretch:
        return min(p, (PITCH_MIN + PITCH_MAX) / 2), GAP_ENTRY, GAP_HEAD, 1.0
    if p <= PITCH_MAX:
        return p, GAP_ENTRY, GAP_HEAD, 1.0
    k = min((avail_pt - fixed - PITCH_MAX * n_p) / gaps, GAP_GROW_MAX) if gaps else 1.0
    return PITCH_MAX, GAP_ENTRY * k, GAP_HEAD * k, k


def paginate(R, avail_pt, max_pages):
    """Split rows into pages. Page 1 is filled to its bottom margin; later pages are top aligned."""
    pages, rest = [], list(R)
    while rest:
        if solve(rest, avail_pt) is not None:
            pages.append(rest)
            break
        k = len(rest)
        while k > 1 and solve(rest[:k], avail_pt) is None:
            k -= 1
        # never end a page on a heading, an entry's first lines, or mid-bullet
        while k > 1 and (rest[k - 1][0] in ("heading", "org", "oneline", "title", "subline")
                         or rest[k][0] in ("cont", "skillcont", "title", "subline")):
            k -= 1
        pages.append(rest[:k])
        nxt = rest[k:]
        if nxt:
            nxt = [(nxt[0][0], "pagetop", nxt[0][2])] + nxt[1:]
        rest = nxt
        if len(pages) > max_pages:
            return None
    return pages if len(pages) <= max_pages else None


# ------------------------------------------------------------------ drawing
def put(pdf, x, y, s, style, size, col):
    pdf.set_font(FONT, style, size)
    pdf.set_text_color(*col)
    pdf.text(x, y, s)
    return pdf.get_string_width(s)


def put_r(pdf, xr, y, s, style, size, col):
    pdf.set_font(FONT, style, size)
    pdf.set_text_color(*col)
    w = pdf.get_string_width(s)
    pdf.text(xr - w, y, s)
    return w


def link_arrow(pdf, x, y, rgb):
    a = ARROW_K * BODY * PT
    x0, y0 = x, y - 0.08 * BODY * PT
    x1, y1 = x0 + a, y0 - a
    h = a * 0.5
    pdf.set_draw_color(*rgb)
    pdf.set_line_width(ARROW_LW)
    pdf.line(x0, y0, x1, y1)
    pdf.line(x1 - h, y1, x1, y1)
    pdf.line(x1, y1, x1, y1 + h)
    return a


def draw(pdf, m, pg, R, side, sol, y0):
    p, ge, gh, _ = sol
    L, RX = side, pg.w - side
    link = tuple(m.get("link_rgb") or (17, 85, 204))
    y = y0
    for (kind, _, x), a in zip(R, advances(R, p, ge, gh)):
        y += a * PT
        if kind == "name":
            put(pdf, L, y, x, "B", NAME_PT, NAVY)
        elif kind == "header":
            xx = L
            for t, uri in x:
                if uri:
                    w = put(pdf, xx, y, t, "", BODY, link)
                    aw = link_arrow(pdf, xx + w + ARROW_GAP, y, link)
                    pdf.link(xx, y - ASC * BODY * PT, w + ARROW_GAP + aw, BODY * PT, uri)
                    xx += w + ARROW_GAP + aw
                else:
                    xx += put(pdf, xx, y, t, "", BODY, BLACK)
        elif kind == "heading":
            put(pdf, L, y, x, "B", HEAD, NAVY)
            pdf.set_draw_color(*NAVY)
            pdf.set_line_width(0.4 * PT)
            pdf.line(L, y + RULE_BELOW * PT, RX, y + RULE_BELOW * PT)
        elif kind in ("org", "oneline"):
            xx = L + put(pdf, L, y, x["org"], "B", BODY, BLACK)
            if kind == "oneline":
                if x.get("title"):
                    xx += put(pdf, xx, y, ", ", "", BODY, BLACK)
                    put(pdf, xx, y, x["title"], "I", BODY, BLACK)
            elif x.get("descriptor"):
                xx += put(pdf, xx, y, ORG_SEP, "", BODY, BLACK)
                put(pdf, xx, y, x["descriptor"], "", BODY, GREY)
            if x.get("when"):
                put_r(pdf, RX, y, " " + x["when"], "", BODY, BLACK)
        elif kind == "subline":
            put(pdf, L, y, x.get("subline", ""), "", BODY, BLACK)
            if x.get("place"):
                put_r(pdf, RX, y, " " + x["place"], "", BODY, BLACK)
        elif kind == "title":
            if x.get("title"):
                put(pdf, L, y, x["title"], "I", BODY, BLACK)
            if x.get("place"):
                put_r(pdf, RX, y, " " + x["place"], "", BODY, BLACK)
        elif kind == "bullet":
            put(pdf, L + BULLET_X, y, BULLET, "", BODY, BLACK)
            put(pdf, L + TEXT_X, y, x[1], "", BODY, BLACK)
        elif kind == "cont":
            put(pdf, L + TEXT_X, y, x[1], "", BODY, BLACK)
        elif kind == "skill":
            xx = L + (put(pdf, L, y, x[0], "B", BODY, BLACK) if x[0] else 0.0)
            put(pdf, xx, y, x[1], "", BODY, BLACK)
        elif kind == "skillcont":
            put(pdf, L + x[2], y, x[1], "", BODY, BLACK)
        elif kind == "signature":
            pdf.image(m["signature"], x=L, y=y - SIG_H - 1.0, w=SIG_W, h=SIG_H, keep_aspect_ratio=True)


def measure(data):
    import pdfplumber
    with pdfplumber.open(io.BytesIO(data)) as doc:
        out = []
        for pg in doc.pages:
            ch = [c for c in pg.chars if c["text"].strip()]
            out.append((min(c["top"] for c in ch) * PT, (float(pg.height) - max(c["bottom"] for c in ch)) * PT))
        return out


def cut(m, i):
    """Remove bullet or entry id i from the model. True when something went."""
    for s in m["sections"]:
        for e in list(s.get("entries") or []):
            if e.get("id") == i:
                s["entries"].remove(e)
                return True
            for b in list(e.get("bullets") or []):
                if b[0] == i:
                    e["bullets"].remove(b)
                    return True
    return False


def render(m, out_path, log):
    """Draw the model to out_path (never over an existing file). Returns a dict of what was drawn."""
    try:
        import pdfplumber  # noqa: F401
    except ImportError:
        raise CannotRun("pdfplumber is not installed, so the page cannot be measured or checked. "
                        "Fix: pip install -r 02_ENGINE/requirements.txt") from None
    pg = Page(m)
    pdf0 = pg.new_pdf()
    photo = m.get("photo")
    max_pages = max(1, int(m.get("max_pages") or 1))
    for s in m["sections"]:
        for e in s.get("entries") or []:
            if e.get("one_line") and row_width(pdf0, "oneline", e) > pg.w - 2 * SIDE:
                log.append(f"collision fixed: '{e['org']}' on one line runs into its date, so it prints as two lines")
                e["one_line"] = False
    side = SIDE
    # Narrow the side margins (19 mm down to 15 mm) only as far as it saves a wrapped or clipped line.
    best = None
    for k in range(int((SIDE - SIDE_MIN) / 0.5) + 1):
        s = round(SIDE - 0.5 * k, 1)
        n = len(fit_problems(pdf0, rows_for(m, pdf0, s, pg.w, [], wrap_ok=False), s, pg.w, photo))
        if best is None or n < best[0]:
            best = (n, s)
        if n == 0:
            break
    side = best[1]
    if side < SIDE:
        log.append(f"side margins {side:.1f} mm so every line stays on one line")
    R = rows_for(m, pdf0, side, pg.w, [])
    for e in [e for s in m["sections"] for e in (s.get("entries") or [])]:
        if e.get("descriptor") and row_width(pdf0, "org", e) > pg.w - 2 * side:
            log.append(f"descriptor dropped for '{e['org']}': the name, descriptor and date do not fit one line")
            e["descriptor"] = ""
    log_wrap = []
    R = rows_for(m, pdf0, side, pg.w, log_wrap)
    too_wide = fit_problems(pdf0, R, side, pg.w, photo)
    for kind, x, w, avail in too_wide:
        log.append(f"STILL TOO WIDE ({kind}): {w:.1f} of {avail:.1f} mm: {x[:70]}")
    avail_pt = (pg.h - TOP - BOTTOM) / PT
    pages = paginate(R, avail_pt, max_pages)
    cuts = list(m.get("cut_order") or [])
    while pages is None and cuts:
        i = cuts.pop(0)
        if cut(m, i):
            log.append(f"CUT (plan cut_order): {i}")
            R = rows_for(m, pdf0, side, pg.w, [])
            pages = paginate(R, avail_pt, max_pages)
    overflow = pages is None
    if overflow:
        log.append(f"OVERFLOW: the CV still runs past {max_pages} page(s) after every cut in cut_order")
        pages = [R]
    log += sorted(set(log_wrap))
    sols, y0s = [], []
    for n, rows in enumerate(pages):
        last = n == len(pages) - 1
        sol = solve(rows, avail_pt, stretch=not (last and n > 0)) or (PITCH_MIN, GAP_ENTRY, GAP_HEAD, 1.0)
        sols.append(sol)
        y0s.append(TOP + ASC * first_size(rows) * PT)
    extra = [0.0] * len(pages)
    for _ in range(4):
        pdf = pg.new_pdf()
        for n, rows in enumerate(pages):
            pdf.add_page()
            if n == 0 and photo:
                pdf.image(photo, x=pg.w - side - PHOTO_W, y=TOP, w=PHOTO_W, h=PHOTO_H, keep_aspect_ratio=True)
            draw(pdf, m, pg, rows, side, sols[n], y0s[n])
        data = bytes(pdf.output())
        edges = measure(data)
        done = True
        for n, (t, b) in enumerate(edges):
            dt, db = t - TOP, b - BOTTOM
            stretched = not (n == len(pages) - 1 and n > 0)
            if abs(dt) >= 0.03 or (stretched and abs(db) >= 0.03 and not overflow):
                done = False
                y0s[n] -= dt
                if stretched and not overflow:
                    extra[n] += (db + dt) / PT
                    sols[n] = solve(pages[n], avail_pt + extra[n]) or sols[n]
        if done:
            break
    with open(out_path, "xb") as f:
        f.write(data)
    for n, (p, ge, gh, k) in enumerate(sols):
        t, b = edges[n]
        log.append(f"page {n + 1}: pitch {p:.2f} pt, gaps {ge:.1f} and {gh:.1f} pt (x{k:.2f}); text edges top {t:.1f}, "
                   f"bottom {b:.1f} mm")
    if len(pages) == 1 and edges[0][1] > BOTTOM + 2.0:
        log.append(f"SHORT PAGE: gaps at their cap, bottom edge {edges[0][1]:.1f} mm. Add a posting-relevant line, never padding.")
    pieces = []   # every string drawn, one piece at a time, so build.py can read each back from the PDF
    for rows in pages:
        for kind, _, x in rows:
            if kind in ("name", "heading"):
                pieces.append(x)
            elif kind == "header":
                pieces += [t for t, _ in x if t != HEADER_SEP]
            elif kind in ("org", "oneline"):
                pieces += [x.get("org"), x.get("descriptor") if kind == "org" else x.get("title"), x.get("when")]
            elif kind in ("title", "subline"):
                pieces += [x.get("title") if kind == "title" else x.get("subline"), x.get("place")]
            elif kind in ("bullet", "cont", "skill", "skillcont"):
                pieces += [x[0] if kind == "skill" else "", x[1]]
    return {"pages": len(pages), "side_mm": side, "overflow": overflow, "too_wide": len(too_wide),
            "bytes": len(data), "pieces": [p for p in pieces if p and p.strip()], "edges": edges}
