#!/usr/bin/env python3
"""Tests for dossier.py. Offline, no model, never touches a real Ledge.

Each test builds a temp LEDGE_HOME (tempfile, so set TMPDIR to a scratch folder) holding the kit's
dossier template, the EXAMPLE facts copied to facts.json, a small config with a EUR floor, and the
EXAMPLE dossier (dossier.example.json). Only the first test prints a real PDF (with a Chromium
browser or weasyprint, skipped when neither is installed); the others point LEDGE_CHROME at a stand-in
program that prints nothing, so they run in a second.

Run:  python3 -B -m unittest test_dossier -v      (from Ledge/02_ENGINE)
"""
import contextlib
import copy
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT_LEDGE = HERE.parent
import dossier  # noqa: E402

SAMPLE = json.loads((HERE / "dossier.example.json").read_text(encoding="utf-8"))
SLUG = SAMPLE["slug"]
CONFIG = {"owner": {"name": "Jane Doe", "preferred_name": "Jane", "own_email": "jane.doe@example.com"},
          "system_name": "Example Ledge", "submit_mode": "park",
          "salary": {"currency": "EUR", "floor": 50000, "target": 55000}}


def can_print():
    if dossier.find_browser():
        return True
    try:
        import weasyprint  # noqa: F401
        return True
    except ImportError:
        return False


class DossierTest(unittest.TestCase):
    def setUp(self):
        self.old_env = {k: os.environ.get(k) for k in ("LEDGE_HOME", "LEDGE_CHROME")}
        root = Path(tempfile.mkdtemp(prefix="dossier-test-"))
        self.home = root / "Ledge"
        for d in ("00_ME", "01_PROFILE", "02_ENGINE", "07_OPS"):
            (self.home / d).mkdir(parents=True)
        shutil.copy(KIT_LEDGE / "01_PROFILE" / "facts.example.json", self.home / "01_PROFILE" / "facts.json")
        (self.home / "00_ME" / "ledge.config.json").write_text(json.dumps(CONFIG), encoding="utf-8")
        self.folder = self.home / "05_OUTPUT" / "dossiers" / SLUG
        self.folder.mkdir(parents=True)
        # A stand-in browser that runs and prints nothing.
        self.noop = root / "no-print-browser"
        self.noop.write_text("#!/bin/sh\nexit 0\n")
        self.noop.chmod(0o755)
        os.environ["LEDGE_HOME"] = str(self.home)
        os.environ["LEDGE_CHROME"] = str(self.noop)

    def tearDown(self):
        for k, v in self.old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def run_pack(self, pack=None, slug=SLUG):
        if pack is not None:
            (self.folder / "dossier.json").write_text(json.dumps(pack), encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = dossier.main(["dossier.py", slug])
        return code, out.getvalue(), err.getvalue()

    def checks_for(self, pack):
        """Run the pack and return (exit code, checks block written back into dossier.json, printed text)."""
        code, out, err = self.run_pack(pack)
        written = json.loads((self.folder / "dossier.json").read_text(encoding="utf-8"))
        return code, written["checks"], out + err

    def sample(self):
        return copy.deepcopy(SAMPLE)

    # ---------------------------------------------------------------- the sample passes
    @unittest.skipUnless(can_print(), "no Chromium browser and no weasyprint on this computer")
    def test_sample_renders_html_and_pdf_and_every_check_passes(self):
        os.environ.pop("LEDGE_CHROME")
        code, checks, text = self.checks_for(self.sample())
        self.assertEqual(code, 0, text)
        self.assertTrue(all(checks.values()), checks)
        self.assertEqual(set(checks), {"facts_verified", "sources_resolve", "no_long_dashes", "banned_clear",
                                       "answer_lengths_fit", "floor_respected", "html_written", "pdf_written"})
        page = (self.folder / "dossier.html").read_text(encoding="utf-8")
        for heading in ("The company", "The role and the posting, line by line", "Who you will meet",
                        "Likely questions and how to answer", "Questions to ask them", "Pay", "Logistics", "Sources"):
            self.assertIn(heading, page)
        self.assertIn("Built a weekly product usage report", page)  # evidence text pulled from facts.json
        self.assertIn("56,000", page)
        self.assertIn("Example Ledge", page)  # system_name from config
        self.assertNotIn("{{", page)
        self.assertNotIn(chr(0x2014), page)
        self.assertNotRegex(page, r'(src|href)="(?!#|https?://)')  # self-contained: no local files pulled in
        self.assertNotIn("<script", page)
        self.assertEqual((self.folder / "dossier.pdf").read_bytes()[:5], b"%PDF-")

    def test_sample_content_checks_pass_without_a_browser(self):
        code, checks, text = self.checks_for(self.sample())
        self.assertEqual(code, 1)
        self.assertFalse(checks["pdf_written"])
        self.assertTrue(checks["html_written"])
        del checks["pdf_written"]
        self.assertTrue(all(checks.values()), text)

    # ---------------------------------------------------------------- facts
    def test_unverified_fact_fails(self):
        p = self.sample()
        p["opening_answer"]["facts_used"].append("exp.example-gmbh.3")  # verified false in the example facts
        code, checks, text = self.checks_for(p)
        self.assertFalse(checks["facts_verified"])
        self.assertIn("exp.example-gmbh.3", text)

    def test_unknown_fact_fails(self):
        p = self.sample()
        p["role"]["requirements"][3]["evidence"] = ["exp.invented.9"]
        self.assertFalse(self.checks_for(p)[1]["facts_verified"])

    def test_question_pointing_at_missing_card_fails(self):
        p = self.sample()
        p["likely_questions"][0]["card"] = "card-none"
        self.assertFalse(self.checks_for(p)[1]["facts_verified"])

    def test_fact_without_source_fails_even_when_flagged_verified(self):
        facts = json.loads((self.home / "01_PROFILE/facts.json").read_text())
        facts["experience"][0]["bullets"][0]["source"] = ""
        (self.home / "01_PROFILE/facts.json").write_text(json.dumps(facts))
        self.assertFalse(self.checks_for(self.sample())[1]["facts_verified"])

    def test_bullet_under_unverified_entry_fails(self):
        facts = json.loads((self.home / "01_PROFILE/facts.json").read_text())
        facts["experience"][0]["verified"] = False
        (self.home / "01_PROFILE/facts.json").write_text(json.dumps(facts))
        self.assertFalse(self.checks_for(self.sample())[1]["facts_verified"])

    # ---------------------------------------------------------------- sources
    def test_unknown_source_fails(self):
        p = self.sample()
        p["company"]["key_numbers"][0]["source"] = "s99"
        self.assertFalse(self.checks_for(p)[1]["sources_resolve"])

    def test_number_without_source_fails(self):
        p = self.sample()
        p["company"]["key_numbers"][0]["source"] = ""
        self.assertFalse(self.checks_for(p)[1]["sources_resolve"])

    def test_found_interviewer_without_source_fails(self):
        p = self.sample()
        p["interviewers"][0]["sources"] = []
        self.assertFalse(self.checks_for(p)[1]["sources_resolve"])

    def test_source_without_read_date_fails(self):
        p = self.sample()
        p["sources"][0]["accessed"] = ""
        self.assertFalse(self.checks_for(p)[1]["sources_resolve"])

    # ---------------------------------------------------------------- dashes and banned words
    def test_long_dash_fails_anywhere(self):
        for where in (("opening_answer", "text"), ("role", "posting_text"), ("after", "thank_you_draft")):
            p = self.sample()
            p[where[0]][where[1]] += " a " + chr(0x2014) + " b"
            self.assertFalse(self.checks_for(p)[1]["no_long_dashes"], where)
        p = self.sample()
        p["opening_answer"]["text"] += " a " + chr(0x2013) + " b"
        self.assertFalse(self.checks_for(p)[1]["no_long_dashes"], "en dash used as punctuation")

    def test_every_banned_term_fails_in_the_owners_words(self):
        facts = json.loads((self.home / "01_PROFILE/facts.json").read_text())
        b = facts["banned"]
        terms = b["never_appears"] + b["never_about_self"] + [x["phrase"] for x in b["true_but_risky"]]
        self.assertTrue(terms)
        for t in terms:
            p = self.sample()
            p["opening_answer"]["text"] += " " + t.upper()
            self.assertFalse(self.checks_for(p)[1]["banned_clear"], t)

    def test_banned_term_allowed_in_things_not_to_say_and_quoted_posting(self):
        p = self.sample()
        p["things_not_to_say"].append({"phrase": "I am passionate", "why": "banned word", "say_instead": "I like"})
        p["role"]["posting_text"] += "\nWe want passionate people."
        p["company"]["values_or_culture"].append("Be passionate")
        self.assertTrue(self.checks_for(p)[1]["banned_clear"])

    def test_banned_match_is_whole_word(self):
        p = self.sample()
        p["opening_answer"]["text"] += " I used ninjascript once."  # contains ninja, not the word ninja
        self.assertTrue(self.checks_for(p)[1]["banned_clear"])

    # ---------------------------------------------------------------- lengths
    def test_screen_caps_the_opening_answer_at_60_seconds(self):
        p = self.sample()
        p["interview"]["stage"] = "screen"
        p["interview"]["duration_minutes"] = 15
        p["opening_answer"]["seconds"] = 80
        self.assertFalse(self.checks_for(p)[1]["answer_lengths_fit"])

    def test_too_many_words_for_the_seconds_fails(self):
        p = self.sample()
        p["opening_answer"]["text"] = "word " * 300
        self.assertFalse(self.checks_for(p)[1]["answer_lengths_fit"])

    def test_outline_needs_three_to_five_points(self):
        p = self.sample()
        p["likely_questions"][0]["answer_outline"] = ["one", "two"]
        self.assertFalse(self.checks_for(p)[1]["answer_lengths_fit"])

    def test_four_evidence_cards_fail(self):
        p = self.sample()
        p["evidence_cards"].append(dict(p["evidence_cards"][0], id="card-four"))
        self.assertFalse(self.checks_for(p)[1]["answer_lengths_fit"])

    def test_long_thank_you_fails(self):
        p = self.sample()
        p["after"]["thank_you_draft"] = "thanks " * 120
        self.assertFalse(self.checks_for(p)[1]["answer_lengths_fit"])

    # ---------------------------------------------------------------- money
    def test_ask_below_floor_fails(self):
        p = self.sample()
        p["money"]["ask"] = 45000
        self.assertFalse(self.checks_for(p)[1]["floor_respected"])

    def test_currency_with_no_floor_fails(self):
        p = self.sample()
        p["money"]["currency"] = "USD"
        self.assertFalse(self.checks_for(p)[1]["floor_respected"])

    def test_per_market_floor_with_source_is_used(self):
        cfg = copy.deepcopy(CONFIG)
        cfg["salary"]["per_market"] = [{"country": "US", "currency": "USD", "period": "year", "floor": 70000,
                                        "target": 80000, "source": "EXAMPLE survey, read 2026-11-01"}]
        (self.home / "00_ME/ledge.config.json").write_text(json.dumps(cfg))
        p = self.sample()
        p["money"].update(currency="USD", floor=70000, ask=80000, ceiling=90000)
        self.assertTrue(self.checks_for(p)[1]["floor_respected"])
        p["money"]["ask"] = 65000
        self.assertFalse(self.checks_for(p)[1]["floor_respected"])

    # ---------------------------------------------------------------- input and safety
    def test_bad_slugs_are_refused(self):
        for slug in ("../x", "Upper", "", "a/b", "-lead", "a" * 90):
            self.assertEqual(self.run_pack(slug=slug)[0], 2, slug)

    def test_missing_pack_is_a_loud_error(self):
        code, _, err = self.run_pack(slug="no-such-pack")
        self.assertEqual(code, 2)
        self.assertIn("no-such-pack", err)

    def test_missing_facts_json_stops(self):
        bare = Path(tempfile.mkdtemp(prefix="dossier-test-nofacts-")) / "Ledge"
        (bare / "05_OUTPUT" / "dossiers" / SLUG).mkdir(parents=True)
        (bare / "05_OUTPUT" / "dossiers" / SLUG / "dossier.json").write_text(json.dumps(self.sample()))
        os.environ["LEDGE_HOME"] = str(bare)
        code, _, err = self.run_pack()
        self.assertEqual(code, 2)
        self.assertIn("facts.json", err)

    def test_wrong_schema_version_and_missing_basics_stop(self):
        p = self.sample()
        p["schema_version"] = 2
        self.assertEqual(self.run_pack(p)[0], 2)
        p = self.sample()
        p["company"]["name"] = ""
        self.assertEqual(self.run_pack(p)[0], 2)

    def test_slug_mismatch_stops(self):
        p = self.sample()
        p["slug"] = "another-pack"
        self.assertEqual(self.run_pack(p)[0], 2)

    def test_text_from_a_posting_is_escaped(self):
        p = self.sample()
        p["role"]["posting_text"] += "\n<script>alert(1)</script><img src=x onerror=alert(2)>"
        self.run_pack(p)
        page = (self.folder / "dossier.html").read_text(encoding="utf-8")
        self.assertNotIn("<script", page)
        self.assertNotIn("<img", page)
        self.assertIn("&lt;script&gt;", page)

    def test_an_old_pdf_never_counts_as_written(self):
        (self.folder / "dossier.pdf").write_bytes(b"%PDF-1.4 old")
        self.assertFalse(self.checks_for(self.sample())[1]["pdf_written"])

    def test_checks_written_by_hand_are_overwritten(self):
        p = self.sample()
        p["checks"] = {"facts_verified": True}
        p["opening_answer"]["facts_used"] = ["exp.invented.1"]
        self.assertFalse(self.checks_for(p)[1]["facts_verified"])


if __name__ == "__main__":
    unittest.main()
