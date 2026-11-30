#!/usr/bin/env python3
"""pdfview.py: page images and parser text of a PDF, with the CV engine's own packages only.

No Homebrew and no other PDF tools. pdfplumber (already a CV engine package) reads the text with pdfminer.six,
the same open-source text extractor many application systems are built on, and draws pages with
pypdfium2 (Google's PDFium, which pdfplumber installs with itself).

  python3 02_ENGINE/pdfview.py text <pdf>          the text as a parser reads it, in page layout
  python3 02_ENGINE/pdfview.py png <pdf> [dpi]     <pdf stem>-1.png, -2.png ... next to the PDF (dpi 100)
  python3 02_ENGINE/pdfview.py --self-test

Use `text` wherever a playbook says "the PDF text, as a parser sees it". The CV panel's ATS skim reads
only this output.
"""
import os
import sys
import tempfile


def layout_text(pdf):
    import pdfplumber
    with pdfplumber.open(pdf) as doc:
        return "\f".join((page.extract_text(layout=True) or "") for page in doc.pages)


def page_images(pdf, dpi=100):
    """Write <stem>-N.png beside the PDF. Returns the list of paths."""
    import pypdfium2 as pdfium
    base = os.path.splitext(str(pdf))[0]
    doc = pdfium.PdfDocument(str(pdf))
    width = len(str(len(doc)))
    out = []
    try:
        for i in range(len(doc)):
            img = doc[i].render(scale=dpi / 72).to_pil()
            path = f"{base}-{str(i + 1).zfill(width)}.png"
            img.save(path)
            out.append(path)
    finally:
        doc.close()
    return out


def self_test():
    from fpdf import FPDF
    d = tempfile.mkdtemp(prefix="pdfview-")
    pdf = os.path.join(d, "test.pdf")
    f = FPDF()
    f.add_page()
    f.set_font("Helvetica", size=12)
    f.cell(0, 10, "Jane Doe  Operations Analyst")
    f.output(pdf)
    bad = 0
    text = layout_text(pdf)
    ok = "Jane Doe" in text and "Operations Analyst" in text
    bad += not ok
    print("  [%s] layout text reads the line back" % ("ok " if ok else "BAD"))
    pngs = page_images(pdf)
    ok = len(pngs) == 1 and os.path.getsize(pngs[0]) > 1000 and pngs[0].endswith("test-1.png")
    bad += not ok
    print("  [%s] one page image written: %s" % ("ok " if ok else "BAD", pngs))
    print("FAIL" if bad else "PASS")
    return 1 if bad else 0


def main(argv):
    if argv[:1] == ["--self-test"]:
        return self_test()
    if len(argv) < 2 or argv[0] not in ("text", "png"):
        print(__doc__)
        return 2
    if not os.path.isfile(argv[1]):
        print(f"CANNOT RUN: no file at {argv[1]}")
        return 2
    if argv[0] == "text":
        sys.stdout.write(layout_text(argv[1]) + "\n")
    else:
        for p in page_images(argv[1], int(argv[2]) if len(argv) > 2 else 100):
            print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
