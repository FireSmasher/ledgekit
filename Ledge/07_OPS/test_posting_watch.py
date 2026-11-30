#!/usr/bin/env python3
"""Tests for posting_watch.py. A stub fetcher, no network, temp LEDGER and PARKED files.
Every company, slug and job id here is invented.
Run: python3 -B 07_OPS/test_posting_watch.py"""
import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posting_watch as pw  # noqa: E402

REAL_ASHBY = pw.ashby_posting

ASHBY_LIVE = "jobs.ashbyhq.com/exampleco/e6c8713c-611b-45cf-bfb2-0a66bc1316db"
ASHBY_GONE = "jobs.ashbyhq.com/exampleco/11111111-2222-3333-4444-555555555555"
LEDGER = "\n".join([
    "# header",
    "\t".join(["Example Co", "Junior Analyst", "2026-11-03", "OPEN", "2026-11-03", "NO", "Ashby (%s); success page" % ASHBY_LIVE]),
    "\t".join(["Example Co", "Old role", "2026-10-01", "OPEN", "2026-10-01", "NO", "Ashby (%s); success page" % ASHBY_GONE]),
    "\t".join(["Example Bank", "Ops Associate", "2026-10-19", "OPEN", "2026-10-19", "NO",
               "Greenhouse EU (job-boards.eu.greenhouse.io/examplebank/jobs/4998476101); confirmation"]),
    "\t".join(["Nolink GmbH", "Intern", "2026-10-02", "OPEN", "2026-10-02", "NO", ""]),
    "\t".join(["Done AG", "Analyst", "2026-09-01", "REJECTED", "2026-09-10", "NO", "Ashby (jobs.ashbyhq.com/done/x)"]),
    "\t".join(["Pager Example", "Role", "2026-10-05", "OPEN", "2026-10-05", "NO", "careers.pager.example/jobs/123"]),
])
PARKED = "\n".join([
    "# PARKED",
    "\t".join(["Example Labs", "Ops Intern", "https://jobs.lever.co/examplelabs/9bc0554e-72c5-4746-9c43-454fb8fd3ace/apply",
               "captcha", "2026-11-09", "PARKED"]),
    "\t".join(["Gone Example", "X", "https://a.example/x", "acct", "2026-10-01", "PARKED"]),
    "\t".join(["Gone Example", "X", "https://a.example/x", "acct", "2026-10-02", "SUBMITTED"]),  # last row wins: not parked
])


def stub(url):
    pw.CALLS.append(url)
    if url == "https://api.ashbyhq.com/posting-api/job-board/exampleco":
        return 200, url, json.dumps({"jobs": [{"id": "e6c8713c-611b-45cf-bfb2-0a66bc1316db"}]})
    if url.startswith("https://boards-api.eu.greenhouse.io/v1/boards/examplebank/jobs/4998476101"):
        return 404, url, "not found"
    if url == "https://job-boards.eu.greenhouse.io/examplebank/jobs/4998476101":
        return 200, "https://job-boards.eu.greenhouse.io/examplebank?error=true", "<html>board</html>"
    if url.startswith("https://boards-api.greenhouse.io/v1/boards/acme/jobs/777"):
        return 404, url, "not found"
    if url == "https://job-boards.greenhouse.io/acme/jobs/777":  # API says 404, the page still has the form
        return 200, url, "<form><input type=file name=resume></form> First Name Submit application " + "y " * 300
    if url.startswith("https://api.lever.co/v0/postings/examplelabs/"):
        return 200, url, "{}"
    if url == "https://careers.pager.example/jobs/123":
        return 200, url, "<html>" + "x " * 300 + "</html>"  # long page, no form, no death notice
    return 0, url, "URLError: stub has no such url"


class T(unittest.TestCase):
    def setUp(self):
        pw.CALLS = []
        # Ashby's own posting endpoint, stubbed: the 1111 posting no longer exists, any other unlisted one does
        pw.ashby_posting = lambda slug, jid, post=None: not jid.startswith("11111111")
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self.ledger, self.parked = d / "LEDGER.tsv", d / "PARKED.tsv"
        self.ledger.write_text(LEDGER)
        self.parked.write_text(PARKED)
        self.now = datetime(2026, 11, 9, 7, 30)

    def tearDown(self):
        pw.ashby_posting = REAL_ASHBY
        self.tmp.cleanup()

    def go(self, previous=None):
        res = pw.run(fetch=stub, now=self.now, previous=previous, pace=0, ledger=self.ledger, parked=self.parked)
        return res, {(r["company"], r["role"]): r for r in res["rows"]}

    def test_statuses(self):
        res, by = self.go()
        self.assertEqual(by[("Example Co", "Junior Analyst")]["status"], "live")
        self.assertEqual(by[("Example Co", "Old role")]["status"], "gone")
        self.assertEqual(by[("Example Bank", "Ops Associate")]["status"], "gone")
        self.assertEqual(by[("Example Labs", "Ops Intern")]["status"], "live")
        self.assertEqual(by[("Pager Example", "Role")]["status"], "unknown")  # UNKNOWN IS NOT LIVE

    def test_no_url_is_unknown_and_not_fetched(self):
        _, by = self.go()
        r = by[("Nolink GmbH", "Intern")]
        self.assertEqual((r["status"], r["reason"], r["url"]), ("unknown", "no apply URL on record", ""))

    def test_only_open_and_still_parked(self):
        _, by = self.go()
        self.assertNotIn(("Done AG", "Analyst"), by)
        self.assertNotIn(("Gone Example", "X"), by)
        self.assertEqual(by[("Example Labs", "Ops Intern")]["kind"], "parked")

    def test_fields_and_days(self):
        _, by = self.go()
        r = by[("Example Co", "Old role")]
        for k in ("company", "role", "applied", "url", "ats", "status", "checked", "since", "reason", "days_waiting"):
            self.assertIn(k, r)
        self.assertEqual(r["days_waiting"], 39)
        self.assertEqual(r["since"], "2026-11-09")
        self.assertNotIn("suggest", r)

    def test_suggest_after_two_gone_and_since_kept(self):
        first, _ = self.go()
        _, by = self.go(previous=first)  # same day again: still one strike
        self.assertEqual(by[("Example Co", "Old role")]["gone_runs"], 1)
        self.assertNotIn("suggest", by[("Example Co", "Old role")])
        first["rows"][1]["since"] = "2026-11-08"  # pretend the first gone was a day earlier
        first["rows"][1]["checked"] = "2026-11-08 07:30"
        _, by = self.go(previous=first)
        r = by[("Example Co", "Old role")]
        self.assertEqual(r["gone_runs"], 2)
        self.assertEqual(r["suggest"], "posting gone, likely closed")
        self.assertEqual(r["since"], "2026-11-08")

    def test_ashby_board_fetched_once_per_url(self):
        self.go()
        self.assertEqual(sum(u.endswith("/job-board/exampleco") for u in pw.CALLS), 2)  # two postings, two checks

    def test_never_touches_record(self):
        self.go()
        self.assertEqual(self.ledger.read_text(), LEDGER)
        self.assertEqual(self.parked.read_text(), PARKED)

    def test_ashby_unlisted_is_live_not_gone(self):
        st, why, _ = pw.check("https://jobs.ashbyhq.com/exampleco/22222222-2222-3333-4444-555555555555", stub)
        self.assertEqual((st, why), ("live", "unlisted but still open on Ashby"))

    def test_ashby_endpoint_parsing(self):
        f = REAL_ASHBY
        self.assertFalse(f("y", "j", post=lambda s, j: '{"data":{"jobPosting":null}}'))
        self.assertTrue(f("y", "j", post=lambda s, j: '{"data":{"jobPosting":{"id":"j","isListed":false}}}'))
        self.assertIsNone(f("y", "j", post=lambda s, j: '{"errors":[{"message":"x"}]}'))
        self.assertIsNone(f("y", "j", post=lambda s, j: 'not json'))
        self.assertIsNone(f("y", "j", post=lambda s, j: '[1, 2]'))

    def test_api_gone_not_confirmed_by_page_is_unknown(self):
        # a gone from one method only is not a gone
        st, why, _ = pw.check("https://job-boards.greenhouse.io/acme/jobs/777", stub)
        self.assertEqual(st, "unknown")
        self.assertIn("page does not confirm", why)

    def test_api_gone_confirmed_by_page(self):
        st, why, _ = pw.check("https://job-boards.eu.greenhouse.io/examplebank/jobs/4998476101", stub)
        self.assertEqual(st, "gone")
        self.assertIn("confirmed", why)

    def test_company_file_link_only_for_a_single_open_role(self):
        d = Path(self.tmp.name) / "companies"
        d.mkdir()
        (d / "Twin.md").write_text("apply https://jobs.ashbyhq.com/twin/33333333-2222-3333-4444-555555555555")
        old = pw.COMPANIES
        pw.COMPANIES = d
        try:
            led = d / "L.tsv"
            row = lambda r: "\t".join(["Twin", r, "2026-10-01", "OPEN", "2026-10-01", "NO", ""])  # noqa: E731
            led.write_text(row("A"))
            self.assertTrue(pw.targets(led, d / "none.tsv")[0]["url"])
            led.write_text(row("A") + "\n" + row("B"))
            self.assertEqual([t["url"] for t in pw.targets(led, d / "none.tsv")], ["", ""])
            self.assertEqual(pw.company_file_url("../Twin"), "")  # a company name never climbs out of the folder
        finally:
            pw.COMPANIES = old

    def test_private_url_refused(self):
        for u in ("http://127.0.0.1/x", "http://localhost:8000/", "http://10.1.2.3/jobs/1", "http://192.168.0.5/a",
                  "http://169.254.169.254/latest", "http://[::1]/x", "file:///etc/hosts", "ftp://jobs.example.com/1",
                  "http://printer.local/x"):
            self.assertEqual(pw.check(u, stub)[0], "unknown", u)
            self.assertIn("private", pw.check(u, stub)[1], u)
        self.assertFalse(pw.is_private_url("https://jobs.example.com/1", resolve=False))

    def test_url_extraction(self):
        self.assertEqual(pw.first_url("Ashby (jobs.ashbyhq.com/exampleco/abc); success"), "https://jobs.ashbyhq.com/exampleco/abc")
        self.assertEqual(pw.first_url("Google Form from jane@example.com email"), "")

    def test_unknown_flag_checks_nothing(self):
        self.assertEqual(pw.main(["--help"]), 2)
        self.assertEqual(pw.CALLS, [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
