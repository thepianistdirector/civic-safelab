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
