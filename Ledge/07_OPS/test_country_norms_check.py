#!/usr/bin/env python3
"""Tests for country_norms_check.py. Offline, no model, never touches a real Ledge.

Each test builds a temp LEDGE_HOME (tempfile, so set TMPDIR to a scratch folder) holding the kit's
norms schema, the EXAMPLE facts copied to facts.json, and two norms files: GB (the worked example in
install/COUNTRY-NORMS-SCHEMA.md) and QZ (an invented country that expects photo, date of birth,
signature, MM/YYYY dates and US Letter paper).

Run:  python3 -B -m unittest test_country_norms_check -v      (from Ledge/07_OPS)
"""
import copy
import io
import json
import os
import shutil
import struct
import tempfile
import unittest
import zlib
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT_LEDGE = HERE.parent
os.environ.setdefault("LEDGE_HOME", str(KIT_LEDGE))  # replaced per test below before any call
import country_norms_check as cnc  # noqa: E402

GB = {
    "country_code": "GB", "country_name": "United Kingdom", "last_reviewed": "2099-01-01",
    "review_after_days": 7, "status": "partial", "document_name": "CV",
    "cv_language": {"expected": ["en"], "english_ok": "yes"},
    "length": {"max_pages": 2, "max_pages_early_career": 2, "preferred_pages": 1, "full_pages_only": True},
    "paper": "A4", "photo": "never", "date_of_birth": "never", "nationality_line": "omit",
    "work_permit_line": "one_line_header", "marital_status": "never", "gender": "never",
    "address_detail": "city_country", "date_format": "MMM YYYY",
    "section_order": ["contact", "summary", "education", "experience", "skills", "interests"],
    "education_first_early_career": True, "summary": "optional", "europass": "neutral",
    "references": "omit",
    "salary": {"on_cv": False, "on_form": "common"},
    "cover_letter": {"habit": "expected", "words_max": 400},
    "signature": {"cv": "no", "letter": "no", "date_and_place_on_cv": False},
    "grades": {"show": "include", "rule": "real grade and scale"},
    "hobbies": "optional",
    "layout": {"one_column": True, "no_tables_or_text_boxes": True, "font_pt_min": 9, "file_format": "pdf", "max_file_mb": 2},
    "sources": [{"title": "EXAMPLE source", "url": "https://example.com", "accessed": "2026-11-25", "supports": ["photo"]}],
}
QZ = dict(copy.deepcopy(GB), country_code="QZ", country_name="Examplestan", status="verified",
          cv_language={"expected": ["de"], "english_ok": "if_posting_in_english"},
          paper="Letter", photo="expected", date_of_birth="expected", date_format="MM/YYYY",
          signature={"cv": "expected", "letter": "expected", "date_and_place_on_cv": True},
          section_order=["contact", "experience", "education", "skills"], education_first_early_career=False,
          variants=[{"when": {"cv_language": "en"}, "overrides": {"photo": "optional", "date_of_birth": "omit",
                                                                "signature": {"cv": "no", "letter": "no"}},
                     "note": "EXAMPLE English CV variant"}])

EN_TEXT = ("Analyst with two internships in product analytics. I built the weekly report for the team "
           "and the model of demand, with the data from our partners, which was used by the sales team.")


def good_build():
    return {
        "cv_language": "en", "posting_language": "en", "career_stage": "student",
        "document_name": "CV", "paper": "A4", "pages": 1,
        "layout": {"columns": 1, "tables_or_text_boxes": False, "font_pt_min": 9.5},
        "shown": {"photo": False, "date_of_birth": False, "address": "city_country"},
        "sections": [
            {"name": "contact", "text": ["Jane Doe", "Exampletown, Exampleland", "jane.doe@example.com"]},
            {"name": "summary", "text": [EN_TEXT]},
            {"name": "education", "text": ["BSc Business Analytics, Example University, Sep 2023 to Jun 2027"]},
            {"name": "experience", "text": ["Product Analyst Intern, Example GmbH, Jan 2026 to Jul 2026"]},
            {"name": "skills", "text": ["SQL, Python"]},
        ],
    }


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cnc-test-"))
        self.home = self.tmp / "Ledge"
        (self.home / "02_ENGINE" / "country_norms").mkdir(parents=True)
        (self.home / "01_PROFILE").mkdir()
        (self.home / "00_ME").mkdir()
        shutil.copy(KIT_LEDGE / "02_ENGINE/country_norms/_schema.json", self.home / "02_ENGINE/country_norms/_schema.json")
        shutil.copy(KIT_LEDGE / "01_PROFILE/facts.example.json", self.home / "01_PROFILE/facts.json")
        for n in (GB, QZ):
            (self.home / "02_ENGINE/country_norms" / f"{n['country_code']}.json").write_text(json.dumps(n))
        (self.home / "00_ME/ledge.config.json").write_text(json.dumps({"style": {"cv_pages": 1}}))
        self.old = os.environ.get("LEDGE_HOME")
        os.environ["LEDGE_HOME"] = str(self.home)

    def tearDown(self):
        os.environ["LEDGE_HOME"] = self.old or ""
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_build(self, cc, build, name="cv.build.json"):
        p = self.tmp / name
        p.write_text(json.dumps(build))
        with redirect_stderr(io.StringIO()):
            return cnc.check(cc, p)

    def assertFailHas(self, rep, needle):
        self.assertFalse(rep.ok, rep.lines)
        self.assertTrue(any(needle in f for f in rep.fails), f"no FAIL containing {needle!r}: {rep.fails}")


class BuildJsonTests(Base):
    def test_clean_gb_build_passes(self):
        rep = self.run_build("GB", good_build())
        self.assertTrue(rep.ok, rep.fails)

    def test_uk_alias_maps_to_gb(self):
        self.assertTrue(self.run_build("uk", good_build()).ok)

    def test_photo_fails_where_never(self):
        b = good_build(); b["shown"]["photo"] = True
        self.assertFailHas(self.run_build("GB", b), "photo")

    def test_dob_in_text_fails_even_when_shown_says_no(self):
        b = good_build(); b["sections"][0]["text"].append("12 April 1999")
        self.assertFailHas(self.run_build("GB", b), "date of birth")

    def test_dob_label_fails(self):
        b = good_build(); b["sections"][0]["text"].append("Date of birth: 1999")
        self.assertFailHas(self.run_build("GB", b), "date of birth")

    def test_config_cv_pages_is_stricter(self):
        b = good_build(); b["pages"] = 2
        self.assertFailHas(self.run_build("GB", b), "pages")

    def test_paper_letter_fails_in_a4_country(self):
        b = good_build(); b["paper"] = "Letter"
        self.assertFailHas(self.run_build("GB", b), "paper")

    def test_language_not_allowed(self):
        b = good_build(); b["cv_language"] = "fr"
        self.assertFailHas(self.run_build("GB", b), "CV is in fr")

    def test_declared_language_contradicted_by_text(self):
        b = good_build()
        b["sections"][1]["text"] = ["Ich bin Analystin und arbeite mit der Abteilung für die Planung, "
                                    "von der Idee bis zum Bericht, eine Arbeit die bei uns im Team und mit "
                                    "den Kunden zur Umsetzung kommt, und das ist der Plan."]
        self.assertFailHas(self.run_build("GB", b), "reads as de")

    def test_section_order(self):
        b = good_build(); b["sections"][2], b["sections"][3] = b["sections"][3], b["sections"][2]
        self.assertFailHas(self.run_build("GB", b), "section order")

    def test_date_format(self):
        b = good_build(); b["sections"][3]["text"] = ["Intern, Example GmbH, 01/2026 to 07/2026"]
        self.assertFailHas(self.run_build("GB", b), "dates not in MMM YYYY")

    def test_full_month_fails_mmm(self):
        b = good_build(); b["sections"][3]["text"] = ["Intern, Example GmbH, January 2026 to Jul 2026"]
        self.assertFailHas(self.run_build("GB", b), "January 2026")

    def test_street_address_fails(self):
        b = good_build(); b["sections"][0]["text"].append("1 Example Street")
        self.assertFailHas(self.run_build("GB", b), "street")

    def test_referee_named_where_omit(self):
        b = good_build(); b["sections"].append({"name": "references", "text": ["Alex Sample, Head of Product"]})
        self.assertFailHas(self.run_build("GB", b), "referees")

    def test_salary_line(self):
        b = good_build(); b["sections"][1]["text"].append("Salary expectation: 50,000 GBP")
        self.assertFailHas(self.run_build("GB", b), "salary")

    def test_nationality_where_omit(self):
        b = good_build(); b["sections"][0]["text"].append("Nationality: Examplish")
        self.assertFailHas(self.run_build("GB", b), "nationality")

    def test_long_dash(self):
        b = good_build(); b["sections"][4]["text"] = ["SQL " + chr(0x2014) + " Python"]
        self.assertFailHas(self.run_build("GB", b), "long dash")

    def test_two_columns(self):
        b = good_build(); b["layout"]["columns"] = 2
        self.assertFailHas(self.run_build("GB", b), "columns")

    def test_wrong_country_in_build(self):
        b = good_build(); b["country_code"] = "QZ"
        self.assertFailHas(self.run_build("GB", b), "built for QZ")

    def test_expected_items_missing_in_qz(self):
        b = good_build(); b["cv_language"] = "de"; b["posting_language"] = "de"; b["paper"] = "Letter"
        b["sections"] = [s for s in b["sections"] if s["name"] != "summary"]
        rep = self.run_build("QZ", b)
        for needle in ("a photo is missing", "date of birth or age is missing", "signed CV", "section order"):
            self.assertFailHas(rep, needle)

    def test_english_variant_applies_in_qz(self):
        b = good_build(); b["paper"] = "Letter"
        b["sections"] = [b["sections"][0], b["sections"][3], b["sections"][2], b["sections"][4]]
        b["sections"][1]["text"] = ["Intern, Example GmbH, 01/2026 to 07/2026. " + EN_TEXT]
        b["sections"][2]["text"] = ["BSc, Example University, 09/2023 to 06/2027"]
        rep = self.run_build("QZ", b)
        self.assertTrue(rep.ok, rep.fails)
        self.assertTrue(any("variant applied" in l for l in rep.lines))

    def test_english_not_allowed_when_posting_local(self):
        b = good_build(); b["posting_language"] = "de"
        self.assertFailHas(self.run_build("QZ", b), "CV is in en")

    def test_stub_fails_everything(self):
        (self.home / "02_ENGINE/country_norms/GB.json").write_text(json.dumps(dict(GB, status="stub")))
        self.assertFailHas(self.run_build("GB", good_build()), "stub")

    def test_missing_norms_is_a_fail_not_a_crash(self):
        self.assertFailHas(self.run_build("FR", good_build()), "NO CV NORMS FOR FR")

    def test_bad_input_cannot_run(self):
        p = self.tmp / "cv.build.json"; p.write_text("{not json")
        with self.assertRaises(cnc.CannotRun):
            cnc.check("GB", p)
        with self.assertRaises(cnc.CannotRun):
            cnc.check("GB", self.tmp / "cv.docx")

    def test_no_facts_cannot_run(self):
        (self.home / "01_PROFILE/facts.json").unlink()
        with self.assertRaises(cnc.CannotRun):
            self.run_build("GB", good_build())

    def test_cli_exit_codes(self):
        p = self.tmp / "cv.build.json"; p.write_text(json.dumps(good_build()))
        bad = good_build(); bad["shown"]["photo"] = True
        q = self.tmp / "bad.build.json"; q.write_text(json.dumps(bad))
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(cnc.main(["GB", str(p)]), 0)
            self.assertEqual(cnc.main(["GB", str(q)]), 1)
            self.assertEqual(cnc.main(["GB", str(self.tmp / "nope.pdf")]), 2)
            self.assertEqual(cnc.main(["GB"]), 2)


try:
    import fpdf  # noqa: F401
    import pdfplumber  # noqa: F401
    HAVE_PDF = True
except ImportError:
    HAVE_PDF = False


@unittest.skipUnless(HAVE_PDF, "fpdf2 and pdfplumber are needed for the PDF tests (02_ENGINE requirements)")
class PdfTests(Base):
    def make_pdf(self, name="cv.pdf", fmt="A4", pages=1, image=False, keywords="", lines=None):
        from fpdf import FPDF
        pdf = FPDF(format=fmt)
        pdf.set_title("Jane Doe CV")
        if keywords:
            pdf.set_keywords(keywords)
        lines = lines or ["Jane Doe", "Exampletown, Exampleland", "SUMMARY", EN_TEXT, "EDUCATION",
                          "BSc Business Analytics, Example University, Sep 2023 to Jun 2027",
                          "EXPERIENCE", "Product Analyst Intern, Example GmbH, Jan 2026 to Jul 2026",
                          "SKILLS", "SQL, Python"]
        for i in range(pages):
            pdf.add_page()
            pdf.set_font("Helvetica", size=10)
            for line in lines:
                pdf.multi_cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")
            if i and pages > 1:
                for _ in range(30):
                    pdf.multi_cell(0, 6, "More text for a full page.", new_x="LMARGIN", new_y="NEXT")
        if image:
            png = self.tmp / "dot.png"
            def chunk(kind, data):
                return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
            png.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
                            + chunk(b"IDAT", zlib.compress(b"\x00\xff\x00\x00")) + chunk(b"IEND", b""))
            pdf.image(str(png), x=170, y=10, w=20)
        out = self.tmp / name
        pdf.output(str(out))
        return out

    def check_pdf(self, p):
        with redirect_stderr(io.StringIO()):
            return cnc.check("GB", p)

    def test_clean_pdf_passes(self):
        rep = self.check_pdf(self.make_pdf())
        self.assertTrue(rep.ok, rep.fails)

    def test_letter_pdf_fails(self):
        self.assertFailHas(self.check_pdf(self.make_pdf(fmt="Letter")), "paper is Letter")

    def test_two_page_pdf_fails(self):
        self.assertFailHas(self.check_pdf(self.make_pdf(pages=2)), "2 pages")

    def test_image_counts_as_photo(self):
        self.assertFailHas(self.check_pdf(self.make_pdf(image=True)), "photo")

    def test_keywords_metadata_fails(self):
        self.assertFailHas(self.check_pdf(self.make_pdf(keywords="sql, python")), "keywords")

    def test_pdf_and_build_json_disagree(self):
        p = self.make_pdf()
        b = good_build(); b["pages"] = 1; b["paper"] = "Letter"
        (self.tmp / "cv.build.json").write_text(json.dumps(b))
        self.assertFailHas(self.check_pdf(p), "build JSON says Letter")

    def test_pdf_section_order_from_headings(self):
        p = self.make_pdf(lines=["Jane Doe", "Exampletown", "EXPERIENCE", "Intern, Example GmbH, Jan 2026",
                                 "SUMMARY", EN_TEXT, "EDUCATION", "BSc, Example University, Jun 2027"])
        self.assertFailHas(self.check_pdf(p), "section order")

    def test_pdf_without_pdfplumber_cannot_run(self):
        real = cnc.read_pdf
        def no_lib(p):
            raise cnc.CannotRun("pdfplumber is not installed")
        cnc.read_pdf = no_lib
        try:
            with self.assertRaises(cnc.CannotRun):
                self.check_pdf(self.make_pdf())
        finally:
            cnc.read_pdf = real


if __name__ == "__main__":
    unittest.main()
