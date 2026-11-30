#!/usr/bin/env python3
"""Tests for pick_fair_variant.py, tailor_variants.py and the letter checks. Offline, no model.

Run: python3 -B -m unittest 02_ENGINE/test_pick_fair_variant.py
Each run builds its own LEDGE_HOME in the system temp folder from the kit's example facts and norms; it never
reads or writes the owner's real Ledge folder.
"""
import copy
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "07_OPS"))
sys.path.insert(0, str(HERE))
import ledgecfg  # noqa: E402
import pick_fair_variant as P  # noqa: E402

CFG = {"tracks": [
    {"id": "A", "kind": "full-time", "countries": ["GB", "NL"], "role_families": ["data analytics", "business intelligence"]},
    {"id": "B", "kind": "internship", "countries": [], "role_families": ["product management"]},
    {"id": "C", "kind": "working-student", "countries": ["DE"], "role_families": ["marketing"]},
], "goals": {"five_year": {"A": "lead an analytics team at a software company.", "default": "grow into a senior role."}},
    "style": {"letter_words_max": 450, "link_colour": "#1155CC"}}


class PickTest(unittest.TestCase):
    def test_role_family_wins(self):
        self.assertEqual(P.pick(CFG, "Example GmbH", "Data Analyst")[0]["id"], "A")
        self.assertEqual(P.pick(CFG, "Example GmbH", "Associate Product Manager")[0]["id"], "B")

    def test_kind_in_title_breaks_a_tie(self):
        self.assertEqual(P.pick(CFG, "Example GmbH", "Werkstudent")[0]["id"], "C")
        self.assertEqual(P.pick(CFG, "Example GmbH", "Summer Intern")[0]["id"], "B")

    def test_country_filters_tracks(self):
        self.assertEqual(P.pick(CFG, "Example GmbH", "Marketing Analyst", country="GB")[0]["id"], "A")
        self.assertEqual(P.pick(CFG, "Example GmbH", "Marketing Analyst", country="uk")[0]["id"], "A")
        self.assertEqual(P.pick(CFG, "Example GmbH", "Marketing Working Student", country="DE")[0]["id"], "C")
        one = {"tracks": [CFG["tracks"][0]]}
        with self.assertRaises(ValueError):
            P.pick(one, "Example GmbH", "Data Analyst", country="US")

    def test_ad_counts_less_than_role(self):
        t, why = P.pick(CFG, "Example GmbH", "Analyst", "We do product management and data analytics with data.")
        self.assertEqual(t["id"], "A")
        self.assertIn("scores", why)

    def test_no_signal_takes_first_and_says_so(self):
        t, why = P.pick(CFG, "Zzqx", "Colleague", "")
        self.assertEqual(t["id"], "A")
        self.assertIn("Check it", why)

    def test_no_tracks_is_an_error(self):
        with self.assertRaises(ValueError):
            P.pick({}, "Example GmbH", "Data Analyst")

    def test_kind_words(self):
        for role, kind in (("Working Student Finance", "working-student"), ("Werkstudentin Controlling", "working-student"),
                           ("Praktikum Strategie", "internship"), ("Part-time Assistant", "part-time"),
                           ("Freelance Designer", "freelance"), ("Full-time Nurse", "full-time")):
            self.assertEqual(P.kind_of(role)[0], kind, role)
        self.assertEqual(P.kind_of("Analyst"), (None, ""))


class AvailTest(unittest.TestCase):
    FACTS = {"availability": {"verified": True, "source": "x", "lines": {
        "default": "Available full time from 1 July 2027", "part-time": "Available 20 hours a week"}}}

    def test_line_by_kind_else_default(self):
        self.assertEqual(P.avail_for(self.FACTS, "part-time")[1], "Available 20 hours a week")
        self.assertEqual(P.avail_for(self.FACTS, "internship")[:2], ("default", "Available full time from 1 July 2027"))

    def test_unverified_or_missing_refuses(self):
        f = copy.deepcopy(self.FACTS)
        f["availability"]["verified"] = False
        with self.assertRaises(ValueError):
            P.avail_for(f, "default")
        with self.assertRaises(ValueError):
            P.avail_for({"availability": {"verified": True, "lines": {}}}, "full-time")


class HomeCase(unittest.TestCase):
    """A fresh LEDGE_HOME with the example facts as facts.json and the kit's norms."""

    def setUp(self):
        self.old = os.environ.get("LEDGE_HOME")
        self.home = Path(tempfile.mkdtemp(prefix="ledge-tailor-test-")) / "Ledge"
        (self.home / "00_ME").mkdir(parents=True)
        (self.home / "01_PROFILE").mkdir()
        shutil.copytree(HERE / "country_norms", self.home / "02_ENGINE" / "country_norms")
        shutil.copytree(HERE / "entries", self.home / "02_ENGINE" / "entries")
        shutil.copytree(HERE / "letter_entries", self.home / "02_ENGINE" / "letter_entries")
        shutil.copy(HERE.parent / "01_PROFILE" / "facts.example.json", self.home / "01_PROFILE" / "facts.json")
        (self.home / "00_ME" / "ledge.config.json").write_text(json.dumps(CFG))
        os.environ["LEDGE_HOME"] = str(self.home)
        self.facts = ledgecfg.facts()

    def tearDown(self):
        if self.old is None:
            os.environ.pop("LEDGE_HOME", None)
        else:
            os.environ["LEDGE_HOME"] = self.old


class TailorTest(HomeCase):
    def setUp(self):
        super().setUp()
        import tailor_variants as T
        self.T = T
        self.plan = json.loads((self.home / "02_ENGINE/entries/_template.json").read_text())

    def test_template_plan_passes(self):
        self.assertEqual(self.T.validate(self.plan, self.facts, CFG), [])

    def test_unverified_line_refused(self):
        self.plan["sections"]["experience"][0]["bullets"].append("exp.example-gmbh.3")
        self.assertTrue(any("not verified" in e for e in self.T.validate(self.plan, self.facts, CFG)))

    def test_unknown_id_and_text_refused(self):
        self.plan["sections"]["skills"].append("skill.made-up")
        self.plan["sections"]["experience"][0]["text"] = "new words"
        errs = self.T.validate(self.plan, self.facts, CFG)
        self.assertTrue(any("not an id" in e for e in errs))
        self.assertTrue(any("ids only" in e for e in errs))

    def test_duplicate_and_wrong_parent_refused(self):
        self.plan["sections"]["projects"][0]["bullets"].append("exp.example-gmbh.1")
        errs = self.T.validate(self.plan, self.facts, CFG)
        self.assertTrue(any("does not belong" in e for e in errs))
        self.assertTrue(any("twice" in e for e in errs))

    def test_education_never_cut(self):
        self.plan["sections"]["education"] = []
        self.assertIn("education is never cut", self.T.validate(self.plan, self.facts, CFG))

    def test_norms_decide_summary(self):
        self.plan["country"], self.plan["cv_language"] = "DE", "de"
        self.assertTrue(any("summary" in e for e in self.T.validate(self.plan, self.facts, CFG)))

    def test_missing_norms_refused(self):
        self.plan["country"] = "QQ"
        self.assertTrue(any("NO CV NORMS FOR QQ" in e for e in self.T.validate(self.plan, self.facts, CFG)))

    def test_auto_plan_is_valid_and_uses_only_verified_lines(self):
        ad = "We want weekly reporting in SQL and Python, and customer interviews."
        plan = self.T.auto_plan(self.facts, CFG, "Example GmbH", "Data Analyst", ad, "GB")
        self.assertEqual(plan["track"], "A")
        self.assertEqual(self.T.validate(plan, self.facts, CFG), [])
        ids = json.dumps(plan["sections"])
        self.assertNotIn("exp.example-gmbh.3", ids)
        self.assertEqual(plan["sections"]["experience"][0]["bullets"][0], "exp.example-gmbh.1")

    def test_resolve_has_text_and_norm_order(self):
        r = self.T.resolve(self.plan, self.facts)
        self.assertEqual(r["section_order"], ledgecfg.country_norms("GB")["section_order"])
        self.assertTrue(r["sections"]["experience"][0]["bullets"][0].startswith("Built a weekly"))
        self.assertTrue(r["availability"])


class LetterTest(HomeCase):
    def setUp(self):
        super().setUp()
        import letter as LT
        import letters as G
        self.LT, self.G = LT, G
        src = self.home / "02_ENGINE/letter_entries/_template.json"
        (self.home / "02_ENGINE/letter_entries/example.json").write_text(src.read_text())
        self.norms = ledgecfg.country_norms("GB")

    def check(self, L):
        return self.LT.precheck(L, self.facts, CFG, self.norms)

    def test_template_passes_precheck(self):
        ok, msgs = self.check(self.G.load("example", self.facts, CFG))
        self.assertTrue(ok, msgs)
        self.assertNotIn("_template", self.G.slugs())

    def test_tokens_resolve(self):
        L = self.G.load("example", self.facts, CFG)
        self.assertIn(CFG["goals"]["five_year"]["A"], L["paras"][-2]["text"])
        self.assertEqual(L["paras"][-1]["text"], self.facts["availability"]["lines"]["default"] + ".")

    def test_wrong_order_refused(self):
        L = self.G.load("example", self.facts, CFG)
        L["paras"] = [L["paras"][-1]] + L["paras"][:-1]
        self.assertFalse(self.check(L)[0])

    def test_invented_number_dash_and_banned_word_refused(self):
        for bad in ("I cut costs by 37 per cent.", "I worked hard " + chr(0x2014) + " always.", "I am passionate about data."):
            L = self.G.load("example", self.facts, CFG)
            L["paras"][1]["text"] += " " + bad
            self.assertFalse(self.check(L)[0], bad)

    def test_word_cap_is_the_lower_one(self):
        self.assertEqual(self.LT.word_cap(CFG, self.norms), min(450, self.norms["cover_letter"]["words_max"]))

    def test_missing_goal_stops(self):
        cfg = copy.deepcopy(CFG)
        cfg["goals"] = {}
        with self.assertRaises(ValueError):
            self.G.load("example", self.facts, cfg)

    def test_bad_slug_refused(self):
        for bad in ("../x", "_template", "A B", ""):
            with self.assertRaises((ValueError, FileNotFoundError)):
                self.G.load(bad, self.facts, CFG)

    def test_date_text(self):
        import datetime
        d = datetime.date(2026, 11, 27)
        self.assertEqual(self.LT.date_text(d, "US"), "November 27, 2026")
        self.assertEqual(self.LT.date_text(d, "DE", "Exampletown"), "Exampletown, 27 November 2026")


if __name__ == "__main__":
    unittest.main()
