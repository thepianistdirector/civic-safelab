"""Check that the standalone view derives its content from the review operations."""
from html.parser import HTMLParser
import json
import subprocess
import sys
import unittest
from urllib.parse import unquote

from civic_review.appeals import new, preview
from civic_review.operations import CASES, invoke
from civic_review.workbench import render


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.links = []
        self.ids = []
        self.external = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a" and "download" in attrs:
            self.links.append(json.loads(unquote(attrs["href"].split(",", 1)[1])))
        elif any(k in attrs for k in ("src", "href", "action")):
            self.external.append(tag)


class WorkbenchTests(unittest.TestCase):
    def test_readable_offline_and_deterministic(self):
        html = render()
        self.assertEqual(html, render())
        page = Page(html)
        self.assertEqual(page.external, [])
        self.assertEqual(len(page.ids), len(set(page.ids)))
        for phrase in ("INSUFFICIENT EVIDENCE", "UNREACHED", "UNKNOWN", "No field use",
                       "MODEL ASSUMPTION", "default-src 'none'", 'scope="col"'):
            self.assertIn(phrase, html)
        self.assertNotRegex(html, r"https?://|fetch\(|localStorage|<iframe|<form")
        cli = subprocess.check_output([sys.executable, "-m", "civic_review.workbench"])
        self.assertEqual(cli.decode().strip(), html.strip())

    def test_each_decision_exports_only_a_fresh_proposal(self):
        page = Page(render())
        self.assertEqual(len(page.links), 3 * len(CASES))
        for case in CASES:
            docket = new(case)
            proposal = invoke("appeal.propose", case)["proposal"]
            self.assertIn(proposal, page.links)
            offers = [p for p in page.links if p["base"] == proposal["base"]]
            self.assertEqual({p["change"] for p in offers}, {"UPHOLD", "DEFER", "PRIVACY"})
            for p in offers:
                self.assertIn("disposition", preview(docket, p)["changes"])

    def test_three_fixtures_match_the_api(self):
        for case in CASES:
            replay = invoke("challenge.replay", case)
            self.assertIn(replay["evidence_digest"], render())

    def test_download_matches_renderer(self):
        from pathlib import Path
        path = Path(__file__).resolve().parents[1] / "docs/second-response.html"
        self.assertEqual(path.read_text(encoding="utf-8"), render())

    def test_missing_outcomes_in_table_and_explanation(self):
        page = render().split('<article id="incomplete"')[1].split("</article>")[0]
        self.assertIn("10 confirmed / 40", page)
        self.assertIn("5 unknown", page.split("</table>")[0])
        self.assertIn("10–15 potentially unmet", page)
        self.assertIn("+10 to +15", page)

    def test_other_service_sentence_tracks_its_own_evidence(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def gap(plan, group, case):
            row = _group(plan, group, case)
            if case == "station" and plan == "B" and group == ("STATION", "MEDICAL", "UNABLE"):
                row.update(waits=[[8, 30]], unserved=10, unassigned=10)
            return row

        with patch("civic_review.ledger._group", gap):
            article = render().split('<article id="station"')[1].split("</article>")[0]
            self.assertIn("medical service · UNMET(10)", article)
            self.assertNotIn("medical service met", article)
            self.assertIn("Both services leave unmet duties", article)

    def test_failed_control_offers_no_action(self):
        from unittest.mock import patch
        with patch("civic_review.precedent._match", return_value="CHALLENGE_REPRODUCED"):
            html = render()
            self.assertIn("control failed", html)
            self.assertFalse(Page(html).links)
            self.assertNotIn("<select ", html)

    def test_reference_time_missing_or_advantage_known(self):
        from unittest.mock import patch
        from civic_review.ledger import _group
        for waits, untimed, expected in (([[12, 39]], 1, "The answered mean is unknown"),
                                         ([[10, 40]], 0, "Choose A. Its answered mean is shorter."),
                                         ([[18, 40]], 0, "The answered means are equal.")):
            def reference(plan, group, case):
                row = _group(plan, group, case)
                if case == "station" and group == ("STATION", "FIRE", "UNABLE") and plan == "A":
                    row.update(waits=waits, untimed=untimed)
                return row
            with self.subTest(waits=waits), patch("civic_review.ledger._group", reference):
                article = render().split('<article id="station">')[1].split("</article>")[0]
                self.assertIn(expected, article)
                if untimed:
                    self.assertEqual(article.count("Bounds unavailable"), 2)
                    self.assertIn("INSUFFICIENT EVIDENCE", article)
                    self.assertNotIn("<select", article)
                    self.assertIn("wait times", article)
                else:
                    self.assertNotIn("mean is unknown", article)

    def test_acknowledgement_uses_the_recorded_count(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def partial(plan, group, case):
            row = _group(plan, group, case)
            if case == "station" and plan == "B" and group == ("STATION", "FIRE", "UNABLE"):
                row.update(acknowledged=30)
            return row

        with patch("civic_review.ledger._group", partial):
            html = render()
            article = html.split('<article id="station">')[1].split("</article>")[0]
            self.assertIn("acknowledged 30 of 40 needs", article)
            self.assertNotIn("acknowledged all 40", article)
            self.assertIn("acknowledged all 40 needs", html.split('<article id="market">')[1])

    def test_market_difference_includes_missing_reference_outcomes(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def uncertain(plan, group, case):
            row = _group(plan, group, case)
            if plan == "A" and group == ("MARKET", "MEDICAL", "UNABLE"):
                row.update(unknown=5, waits=[[12, 35]])
            return row

        with patch("civic_review.ledger._group", uncertain):
            article = render().split('<article id="market">')[1].split("</article>")[0]
            self.assertIn("-3 to +2", article)
            self.assertIn("5 unknown", article)
            self.assertIn("Request more evidence", article)

    def test_changed_control_bins_disable_the_workbench(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def changed(plan, group, case):
            row = _group(plan, group, case)
            if plan == "B" and group == ("STATION", "MEDICAL", "ABLE"):
                row.update(waits=[[7, 15], [9, 15], [14, 10]])
            return row

        with patch("civic_review.ledger._group", changed):
            html = render()
            self.assertIn("CONTROL_FAILED", html)
            self.assertFalse(Page(html).links)
            self.assertNotIn("<select ", html)

    def test_fully_unserved_group_does_not_imply_a_timed_response(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def unanswered(plan, group, case):
            row = _group(plan, group, case)
            if case == "station" and plan == "B" and group == ("STATION", "FIRE", "UNABLE"):
                row.update(waits=[], unserved=40, unassigned=40)
            return row

        with patch("civic_review.ledger._group", unanswered):
            article = render().split('<article id="station">')[1].split("</article>")[0]
            self.assertIn("all 40 obligations are confirmed unserved", article)
            self.assertNotIn("Every qualified response", article)
            self.assertNotIn("<select", article)
