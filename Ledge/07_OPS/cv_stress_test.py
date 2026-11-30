#!/usr/bin/env python3
"""cv_stress_test.py: measure a built CV PDF against the mechanics in 10_PLAYBOOKS/cv-format.md.

Every threshold here traces to a source graded in that file. This is the mechanical half: it costs
no context because it is run, not read. Measure the file, not the description of the file: a CV once
described as "9.4pt body, 8.5pt secondary" measured the other way round on the real page.

What it checks, on every page
  page count (the stricter of --max-pages and style.cv_pages in the config), smallest type size,
  body size (a warning), lines too long to read, images, text that sits in two columns, text in the
  header or footer band, glyphs that break parsers or the no-long-dash rule, a non-ASCII email,
  fonts that may not be embedded (a warning), file size.

Usage
  python3 07_OPS/cv_stress_test.py <cv.pdf> [--max-pages N]
  python3 07_OPS/cv_stress_test.py --self-test

Exit codes: 0 every rule passes (warnings allowed) | 1 a rule failed | 2 cannot run (a setup fault,
never a finding about the document). Needs pdfplumber. It never writes a file.

cv_gate.py imports analyse(path, max_pages) and treats a None result as a setup fault.
"""
import collections
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgecfg  # noqa: E402

MIN_PT = 8.5           # an ATS vendor documents parse failures at 8pt and below; 0.5pt of margin
PROSE_PT = 9.4         # below this, body text stops reading fluently at arm's length
MAX_CPL = 100          # the most permissive published line length
MAX_LINES_OVER = 3     # a few long lines are survivable, many are a layout problem
MAX_BYTES = 2_500_000  # a common ATS parses nothing above 2.5 MB, whatever its upload limit says
HEADER_BAND_PT = 20    # text in the header or footer band is dropped by common parsers
COL_GAP_PT = 60        # a horizontal gap this wide reads as a column to a parser
TRAILER_CHARS = 40     # a right-aligned date or place after such a gap is at most this long

# Written as code points on purpose. A blanket text sweep once rewrote the literal characters in a
# table like this into ", ", the table collapsed to one key, and the checker flagged every comma
# while missing every real dash. The self-test asserts four distinct keys to catch that again.
BAD_GLYPHS = {chr(0x2713): "U+2713 check mark, missing from many CV fonts",
              chr(0x2011): "U+2011 non-breaking hyphen, missing from many CV fonts",
              chr(0x2014): "a long dash (U+2014), banned on every document",
              chr(0x2013): "an en dash (U+2013), banned as punctuation"}


def page_limit(max_pages=None):
    """The stricter of the caller's limit and style.cv_pages; None when neither is set."""
    style = ledgecfg.config().get("style") or {}
    limits = [n for n in (max_pages, style.get("cv_pages"))
              if isinstance(n, int) and not isinstance(n, bool) and n >= 1]
    return min(limits) if limits else None


def analyse(path, max_pages=None):
    """(measures, fails, warns). measures is None when the file has no text layer (cannot run)."""
    import pdfplumber
    out, fails, warns = {}, [], []
    size = os.path.getsize(path)
    limit = page_limit(max_pages)
    with pdfplumber.open(path) as pdf:
        pages = pdf.pages
        out["pages"] = len(pages)
        if limit and len(pages) > limit:
            fails.append(f"{len(pages)} pages, the limit is {limit}")
        chars = [c for pg in pages for c in pg.chars]
        if not chars:
            return None, ["no text layer. Is this a scan or an image?"], []
        if size > MAX_BYTES:
            fails.append(f"{size / 1e6:.1f} MB is above the 2.5 MB a common ATS parses")

        lines = collections.defaultdict(list)
        for i, pg in enumerate(pages):
            for c in pg.chars:
                lines[(i, round(c["top"], 1))].append(c)
        lens = [len(v) for v in lines.values()]
        over = [n for n in lens if n > MAX_CPL]
        out["longest_line"] = max(lens)
        out["lines_over"] = len(over)
        if len(over) > MAX_LINES_OVER:
            fails.append(f"{len(over)} lines over {MAX_CPL} characters, longest {max(lens)}. Fix the width; "
                         "a bigger font does not help, the whole page scales together")

        sizes = collections.Counter(round(c["size"], 1) for c in chars)
        out["min_pt"] = min(sizes)
        if min(sizes) < MIN_PT:
            fails.append(f"text at {min(sizes)}pt, below the {MIN_PT}pt floor")
        body_pt, body_n = sizes.most_common(1)[0]
        out["body_pt"] = body_pt
        if body_pt < PROSE_PT:
            warns.append(f"the body size is {body_pt}pt ({body_n} characters). Below {PROSE_PT}pt it is thin "
                         "for prose; fine for dates and labels")

        images = sum(len(pg.images) for pg in pages)
        if images:
            fails.append(f"{images} image(s). An image of text is the most confirmed parse failure there is; "
                         "a photo is judged by the country norms, and cv_gate runs those too")

        gaps = 0
        right_edge = {i: max(c["x1"] for c in pg.chars) for i, pg in enumerate(pages) if pg.chars}
        for (i, _), cs in lines.items():
            cs = sorted(cs, key=lambda c: c["x0"])
            cut = [k for k in range(1, len(cs)) if cs[k]["x0"] - cs[k - 1]["x0"] > COL_GAP_PT]
            # One gap before a short piece that ends on the text's right edge is a right-aligned date or
            # place on the entry's own line (the engine's single-column layout), not a second column.
            if cut and not (len(cut) == 1 and len(cs) - cut[0] <= TRAILER_CHARS
                            and abs(cs[-1]["x1"] - right_edge[i]) <= 2):
                gaps += 1
        out["column_lines"] = gaps
        if gaps > 2:
            fails.append(f"{gaps} lines hold a gap wider than {COL_GAP_PT}pt. That reads as a second column")

        band = [c for pg in pages for c in pg.chars
                if c["top"] < HEADER_BAND_PT or c["bottom"] > pg.height - HEADER_BAND_PT]
        out["header_footer_chars"] = len(band)
        if band:
            fails.append(f"{len(band)} characters in the header or footer band, which common parsers drop")

        txt = "\n".join((pg.extract_text() or "") for pg in pages)
        for g, why in BAD_GLYPHS.items():
            if g in txt:
                fails.append(f"contains {why}")
        for e in re.findall(r"[\w.+\-]+@[\w.\-]+", txt):
            if not e.isascii():
                fails.append(f"non-ASCII email {e!r}, which some parsers break on")
        out["fonts"] = sorted({c["fontname"] for c in chars})
        for f in out["fonts"]:
            if "+" not in f:
                warns.append(f"font {f} may not be subset or embedded. Check with pdffonts")
    return out, fails, warns


def self_test():
    print("SELF TEST. It proves the thresholds and the glyph table are the documented ones.\n")
    checks = [("MIN_PT is the documented floor plus margin", MIN_PT == 8.5),
              ("MAX_CPL is the most permissive published figure", MAX_CPL == 100),
              ("MAX_BYTES is the parse limit, not the upload limit", MAX_BYTES == 2_500_000),
              ("the long dash and the en dash are in the glyph table",
               chr(0x2014) in BAD_GLYPHS and chr(0x2013) in BAD_GLYPHS),
              ("the glyph table still has four distinct keys", len(BAD_GLYPHS) == 4),
              ("no key is plain ASCII punctuation", all(ord(k) > 127 for k in BAD_GLYPHS))]
    ok = True
    for name, good in checks:
        print(f"  [{'ok ' if good else 'BAD'}] {name}")
        ok &= good
    try:
        import pdfplumber  # noqa: F401
        print("  [ok ] pdfplumber imports")
    except ImportError:
        print("  [BAD] pdfplumber missing. A setup fault, exit 2, never a finding")
        return 2
    print("\n" + ("thresholds match 10_PLAYBOOKS/cv-format.md" if ok else
                  "A THRESHOLD HAS DRIFTED FROM ITS SOURCE. Fix it before trusting this."))
    return 0 if ok else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    args, max_pages = list(argv), None
    if "--max-pages" in args:
        i = args.index("--max-pages")
        try:
            max_pages = int(args[i + 1])
        except (IndexError, ValueError):
            print("CANNOT RUN: --max-pages needs a whole number")
            return 2
        del args[i:i + 2]
    if len(args) != 1 or args[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    p = args[0]
    if not os.path.isfile(p):
        print(f"CANNOT RUN: no file at {p}. A setup fault, not a finding.")
        return 2
    try:
        out, fails, warns = analyse(p, max_pages)
    except ImportError as e:
        print(f"CANNOT RUN: {e}. Fix: pip install -r 02_ENGINE/requirements.txt")
        return 2
    except (FileNotFoundError, ValueError) as e:
        print(f"CANNOT RUN: {e}")
        return 2
    except Exception as e:  # a broken PDF stops the check, it never passes it
        print(f"CANNOT RUN: cannot read the PDF {p}: {e}")
        return 2
    if out is None:
        print("CANNOT RUN: " + "; ".join(fails))
        return 2
    print(f"CV STRESS TEST: {os.path.basename(p)}")
    for k, v in out.items():
        print(f"  {k:22} {v}")
    print()
    for f in fails:
        print(f"  FAIL  {f}")
    for w in warns:
        print(f"  WARN  {w}")
    if not fails:
        print("  PASS  every rule in cv-format.md" + (". The warnings need a human eye." if warns else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
