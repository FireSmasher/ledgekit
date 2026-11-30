#!/usr/bin/env python3
"""Tests for cv_gate.py, link_check.py and cv_stress_test.py. Offline, no model, never a real Ledge.

Each test builds a temp LEDGE_HOME (tempfile, so set TMPDIR to a scratch folder) with the kit's norms
schema and GB norms, the EXAMPLE facts copied to facts.json, and a config for the invented owner
Jane Doe. CV PDFs are drawn with fpdf2 (02_ENGINE requirements); without it the PDF tests skip.

Run:  python3 -B -m unittest test_cv_gate -v      (from Ledge/07_OPS)
"""
import hashlib
import io
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
import cv_gate as G  # noqa: E402
import cv_stress_test  # noqa: E402
import link_check  # noqa: E402

try:
    import fpdf  # noqa: F401
    HAVE_FPDF = True
except ImportError:
    HAVE_FPDF = False

EMAIL = "jane.doe@example.com"
LINKEDIN = "https://www.linkedin.com/in/jane-doe-example"
SUMMARY = ("Analyst with two internships in product analytics. I built the weekly report for the team "
           "and the model of demand, with the data from our partners, which was used by the sales team.")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cvgate-test-"))
        self.home = self.tmp / "Ledge"
        nd = self.home / "02_ENGINE" / "country_norms"
        nd.mkdir(parents=True)
        for f in ("_schema.json", "GB.json"):
            shutil.copy(KIT / "02_ENGINE" / "country_norms" / f, nd / f)
        (self.home / "00_ME").mkdir()
        (self.home / "01_PROFILE").mkdir()
        shutil.copy(KIT / "01_PROFILE" / "facts.example.json", self.home / "01_PROFILE" / "facts.json")
        self.cfg = {"owner": {"name": "Jane Doe", "own_email": EMAIL, "linkedin": LINKEDIN},
                    "submit_mode": "park", "style": {"cv_pages": 1, "no_em_dashes": True}}
        self.write_cfg()
        self.t = self.home / "05_OUTPUT" / "tailored"
        (self.t / "reviews").mkdir(parents=True)
        old = os.environ.get("LEDGE_HOME")
        os.environ["LEDGE_HOME"] = str(self.home)
        self.addCleanup(lambda: os.environ.__setitem__("LEDGE_HOME", old) if old is not None
                        else os.environ.pop("LEDGE_HOME", None))

    def write_cfg(self):
        (self.home / "00_ME" / "ledge.config.json").write_text(json.dumps(self.cfg))

    def judge(self, p, cc=None):
        with redirect_stderr(io.StringIO()):
            return G.judge(p, cc)

    def review(self, pdf, verdict="OK", country="GB", **kw):
        s = hashlib.sha256(Path(pdf).read_bytes()).hexdigest()
        r = {"verdict": verdict, "looked_at_image": True, "country": country,
             "reviewers": [{"role": "fast-scan-recruiter", "verdict": verdict}]}
        r.update(kw)
        (self.t / "reviews" / f"{s}.json").write_text(json.dumps(r))

    def make_pdf(self, path, links=True, extra=None, pt=10):
        from fpdf import FPDF
        pdf = FPDF(format="A4")
        pdf.set_title("Jane Doe CV")
        pdf.add_page()
        pdf.set_font("Helvetica", size=pt)
        pdf.multi_cell(0, 6, "Jane Doe", new_x="LMARGIN", new_y="NEXT")
        pdf.multi_cell(0, 6, "Exampletown, Exampleland", new_x="LMARGIN", new_y="NEXT")
        if links:
            pdf.cell(0, 6, EMAIL, link="mailto:" + EMAIL, new_x="LMARGIN", new_y="NEXT")
            pdf.cell(0, 6, "linkedin.com/in/jane-doe-example", link=LINKEDIN + "/", new_x="LMARGIN", new_y="NEXT")
        for line in ["SUMMARY", SUMMARY, "EDUCATION",
                     "BSc Business Analytics, Example University, Sep 2023 to Jun 2027",
                     "EXPERIENCE", "Product Analyst Intern, Example GmbH, Jan 2026 to Jul 2026",
                     "SKILLS", "SQL, Python"] + (extra or []):
            pdf.multi_cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        pdf.output(str(path))
        return Path(path)


class NoPdfTest(Base):
    """Rules decided before any PDF is opened."""

    def put(self, rel, body=b"%PDF-1.4 x"):
        p = self.home / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body)
        return p

    def test_missing_file_is_setup_fault(self):
        self.assertEqual(self.judge(self.t / "Jane_Doe_CV_X_v1.pdf")[0], 2)

    def test_cover_letter_not_judged(self):
        self.assertEqual(self.judge(self.put("05_OUTPUT/tailored/Jane_Doe_Cover_Letter_X_v1.pdf"))[0], 0)

    def test_cv_named_with_letter_word_is_still_judged(self):
        code, why = self.judge(self.put("05_OUTPUT/Jane_Doe_CV_Letterbox_v1.pdf"))
        self.assertEqual(code, 1, why)

    def test_cv_outside_tailored_refused(self):
        code, why = self.judge(self.put("05_OUTPUT/Jane_Doe_CV_X_v1.pdf"))
        self.assertEqual(code, 1)
        self.assertIn("outside", why[0])

    def test_cv_outside_ledge_refused(self):
        p = self.tmp / "Jane_Doe_CV_X_v1.pdf"
        p.write_bytes(b"%PDF x")
        self.assertEqual(self.judge(p)[0], 1)

    def test_wrong_owner_name_refused(self):
        self.assertEqual(self.judge(self.put("05_OUTPUT/tailored/John_Roe_CV_X_v1.pdf"))[0], 1)

    def test_record_without_version_refused(self):
        self.assertEqual(self.judge(self.put("05_OUTPUT/tailored/Jane_Doe_CV_X.pdf"))[0], 1)

    def test_not_pdf_refused(self):
        self.assertEqual(self.judge(self.put("05_OUTPUT/tailored/Jane_Doe_CV_X_v1.docx"))[0], 1)

    def test_send_copy_with_version_in_name_refused(self):
        self.put("05_OUTPUT/tailored/Jane_Doe_CV_X_v1.pdf")
        self.assertEqual(self.judge(self.put("05_OUTPUT/tailored/send_X/Jane_Doe_CV_X_v1.pdf"))[0], 1)

    def test_send_copy_must_match_newest_build(self):
        self.put("05_OUTPUT/tailored/Jane_Doe_CV_X_v1.pdf", b"%PDF old")
        self.put("05_OUTPUT/tailored/Jane_Doe_CV_X_v2.pdf", b"%PDF new")
        code, why = self.judge(self.put("05_OUTPUT/tailored/send_X/Jane_Doe_CV_X.pdf", b"%PDF old"))
        self.assertEqual(code, 1)
        self.assertIn("byte-identical", why[0])

    def test_send_copy_without_build_refused(self):
        self.assertEqual(self.judge(self.put("05_OUTPUT/tailored/send_X/Jane_Doe_CV_X.pdf"))[0], 1)

    def test_example_config_is_setup_fault(self):
        (self.home / "00_ME" / "ledge.config.json").rename(self.home / "00_ME" / "ledge.config.example.json")
        self.assertEqual(self.judge(self.put("05_OUTPUT/tailored/Jane_Doe_CV_X_v1.pdf"))[0], 2)

    def test_broken_review_is_setup_fault(self):
        p = self.put("05_OUTPUT/tailored/Jane_Doe_CV_X_v1.pdf")
        s = hashlib.sha256(p.read_bytes()).hexdigest()
        (self.t / "reviews" / f"{s}.json").write_text("{not json")
        self.assertEqual(self.judge(p)[0], 2)

    def test_banned_words_whole_word_and_case(self):
        facts = {"banned": {"never_appears": ["Fortune 500", "SQL"]}}
        self.assertEqual(G.banned_hits("Worked with fortune   500 clients", facts), ["Fortune 500"])
        self.assertEqual(G.banned_hits("MySQLite only", facts), [])
        self.assertTrue(G.banned_hits("Atlas Hunt, built on Ledge by Saulog Enterprises", {}),
                        "the system credit must never pass on a CV")

    def test_stress_table_did_not_collapse(self):
        self.assertEqual(len(cv_stress_test.BAD_GLYPHS), 4)
        self.assertTrue(all(ord(k) > 127 for k in cv_stress_test.BAD_GLYPHS))

    def test_linkedin_forms_match(self):
        goal = link_check._profile(LINKEDIN)
        for u in ("http://linkedin.com/in/jane-doe-example/", "https://de.linkedin.com/in/Jane-Doe-Example"):
            self.assertEqual(link_check._profile(u), goal, u)
        self.assertIsNone(link_check._profile("https://evil.example/linkedin.com/in/jane-doe-example"))


@unittest.skipUnless(HAVE_FPDF, "fpdf2 is not installed")
class PdfTest(Base):
    def good(self, slug="Example_GmbH", v=1):
        p = self.make_pdf(self.t / f"Jane_Doe_CV_{slug}_v{v}.pdf")
        self.review(p)
        return p

    def test_good_record_passes(self):
        code, why = self.judge(self.good())
        self.assertEqual(code, 0, why)

    def test_good_send_copy_passes(self):
        p = self.good()
        send = self.t / "send_Example_GmbH" / "Jane_Doe_CV_Example_GmbH.pdf"
        send.parent.mkdir()
        send.write_bytes(p.read_bytes())
        code, why = self.judge(send)
        self.assertEqual(code, 0, why)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(G.main(["--all"]), 0)

    def test_hard_linked_send_copy_refused(self):
        p = self.good()
        send = self.t / "send_Example_GmbH" / "Jane_Doe_CV_Example_GmbH.pdf"
        send.parent.mkdir()
        os.link(p, send)
        code, why = self.judge(send)
        self.assertEqual(code, 1)
        self.assertIn("hard links", why[0])

    def test_changed_file_needs_new_review(self):
        p = self.good()
        self.make_pdf(p, extra=["One more line"])
        code, why = self.judge(p)
        self.assertEqual(code, 1)
        self.assertIn("not reviewed", why[0])

    def test_panel_fix_refused(self):
        p = self.good()
        self.review(p, verdict="FIX")
        self.assertEqual(self.judge(p)[0], 1)

    def test_panel_must_look(self):
        p = self.good()
        self.review(p, looked_at_image=False)
        self.assertEqual(self.judge(p)[0], 1)

    def test_no_country_refused(self):
        p = self.good()
        self.review(p, country="")
        code, why = self.judge(p)
        self.assertEqual(code, 1)
        self.assertTrue(any("no posting country" in w for w in why), why)
        self.assertEqual(self.judge(p, "GB")[0], 0)

    def test_country_disagreement_refused(self):
        p = self.good()
        self.assertEqual(self.judge(p, "US")[0], 1)

    def test_country_without_norms_refused(self):
        p = self.good()
        self.review(p, country="QZ")
        code, why = self.judge(p)
        self.assertEqual(code, 1)
        self.assertTrue(any("NO CV NORMS FOR QZ" in w for w in why), why)

    def test_missing_links_refused(self):
        p = self.make_pdf(self.t / "Jane_Doe_CV_X_v1.pdf", links=False)
        self.review(p)
        code, why = self.judge(p)
        self.assertEqual(code, 1)
        self.assertTrue(any("clickable email" in w for w in why), why)

    def test_no_linkedin_on_record_checks_email_only(self):
        self.cfg["owner"]["linkedin"] = ""
        self.write_cfg()
        facts = json.loads((self.home / "01_PROFILE" / "facts.json").read_text())
        facts["identity"]["contact"]["linkedin"] = ""
        (self.home / "01_PROFILE" / "facts.json").write_text(json.dumps(facts))
        self.assertEqual(self.judge(self.good())[0], 0)

    def test_banned_word_refused(self):
        p = self.make_pdf(self.t / "Jane_Doe_CV_X_v1.pdf", extra=["Built dashboards in Tableau"])
        self.review(p)
        code, why = self.judge(p)
        self.assertEqual(code, 1)
        self.assertTrue(any("Tableau" in w for w in why), why)

    def test_small_type_refused(self):
        p = self.make_pdf(self.t / "Jane_Doe_CV_X_v1.pdf", pt=7)
        self.review(p)
        code, why = self.judge(p)
        self.assertEqual(code, 1)
        self.assertTrue(any("8.5pt" in w for w in why), why)

    def test_all_reports_refusal(self):
        p = self.make_pdf(self.t / "Jane_Doe_CV_X_v1.pdf", links=False)
        self.review(p)
        send = self.t / "send_X" / "Jane_Doe_CV_X.pdf"
        send.parent.mkdir()
        send.write_bytes(p.read_bytes())
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(G.main(["--all"]), 1)

    def test_link_check_cli(self):
        p = self.good()
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(link_check.main([str(p)]), 0)
            self.assertEqual(link_check.main([str(self.tmp / "nope.pdf")]), 2)

    def test_stress_page_limit_from_config(self):
        from fpdf import FPDF
        pdf = FPDF(format="A4")
        pdf.set_font("Helvetica", size=10)
        for _ in range(2):
            pdf.add_page()
            pdf.multi_cell(0, 6, SUMMARY, new_x="LMARGIN", new_y="NEXT")
        p = self.tmp / "two.pdf"
        pdf.output(str(p))
        with redirect_stderr(io.StringIO()):
            _, fails, _ = cv_stress_test.analyse(str(p))
        self.assertTrue(any("2 pages" in f for f in fails), fails)


if __name__ == "__main__":
    unittest.main()
