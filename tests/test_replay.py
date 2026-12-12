"""Replay the station challenge on a different fictional service group."""
import json
import subprocess
import sys
import unittest

from civic_review.appeals import challenge, new
from civic_review.exchange import package
from civic_review.operations import invoke


class ReplayTests(unittest.TestCase):
    def test_market_passes_p90_but_fails_accountability(self):
        report = invoke("challenge.replay", "market")
        self.assertEqual(report["subject"], ["MARKET", "MEDICAL", "UNABLE"])
        self.assertEqual(report["precedent"], "STATION-SECOND-SERVICE-v1")
        self.assertEqual(report["finding"], "CHALLENGE_REPRODUCED")
        self.assertEqual(report["target"]["P90_change"], -5)
        self.assertEqual(report["target"]["unserved_change"], 2)
        self.assertEqual(report["target"]["unassigned"], 2)
        self.assertEqual(report["target"]["support"], 40)
        self.assertEqual(report["proposed_change"], "UPHOLD")
        self.assertEqual(report["control"]["finding"], "NO_MATCH")
        self.assertEqual(challenge("market")["outcome"], "OPEN")

    def test_uncertain_returns_no_verdict(self):
        response = invoke("challenge.replay", "incomplete")
        self.assertEqual(response["finding"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(response["proposed_change"], "DEFER")
        self.assertEqual(response["target"]["unknown"], 5)
        self.assertEqual(response["target"]["unassigned"], 10)

    def test_rendered_material_never_mislabels_the_second_service(self):
        for section in ("appeal", "privacy", "equity"):
            files = package(new("market"), section)
            self.assertIn("MARKET", files["REVIEW.md"])
            self.assertIn("MEDICAL", files["REVIEW.md"])
            self.assertEqual(json.loads(files["report.json"])["subject"],
                             ["MARKET", "MEDICAL", "UNABLE"])
        self.assertEqual(invoke("privacy.review", "market")["service"], "MEDICAL")
        self.assertEqual(invoke("appeal.review", "market")["evidence"]["gap"], 2)

    def test_repeat_and_mutation(self):
        results = [invoke("challenge.replay", k) for k in ("station", "market", "incomplete")]
        self.assertEqual(len({r["evidence_digest"] for r in results}), 3)
        for name, report in zip(("station", "market", "incomplete"), results):
            out = subprocess.check_output([sys.executable, "-m", "civic_review",
                                           "challenge.replay", "--case", name], timeout=5)
            self.assertEqual(json.loads(out), report)
            self.assertEqual(report["authority"], "HUMAN_REVIEW_REQUIRED")
            self.assertNotIn("waits", report)

    def test_original_opening_proposal_remains_valid(self):
        self.assertEqual(invoke("appeal.propose")["proposal"]["base"],
                         "9e485e504af559b5b1ad66effd601eb85ba5e2a9833ba393ee979aec4a5a17f6")

    def test_failed_control_blocks_advice(self):
        from unittest.mock import patch
        with patch("civic_review.precedent._match", return_value="CHALLENGE_REPRODUCED"):
            self.assertEqual(invoke("challenge.replay")["finding"], "CONTROL_FAILED")
            self.assertIsNone(invoke("appeal.propose")["proposal"])
            self.assertIn("control", invoke("appeal.propose")["reason"])
            self.assertIsNone(json.loads(package(new(), "appeal")["proposal.json"]))

    def test_second_gap_is_evidence_not_a_broken_control(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def two_gaps(plan, group, case):
            row = _group(plan, group, case)
            if plan == "B" and group == ("STATION", "MEDICAL", "UNABLE"):
                row.update(waits=[[8, 30]], unassigned=10, unserved=10)
            return row

        with patch("civic_review.ledger._group", two_gaps):
            result = invoke("challenge.replay")
            self.assertEqual(result["finding"], "BOTH_SERVICES_REPRODUCED")
            self.assertEqual(result["control"]["finding"], "NO_MATCH")
            self.assertEqual(result["other"]["unserved_change"], 10)
            self.assertEqual(invoke("appeal.propose")["proposal"]["change"], "UPHOLD")
            self.assertEqual(challenge()["evidence"]["other_obligation"], "UNMET(10)")

    def test_changed_control_histogram_stops_all_automatic_proposals(self):
        from unittest.mock import patch
        from civic_review.precedent import _control_row
        intact = _control_row()
        altered = dict(intact, waits=[[8, 30]], unserved=10, unassigned=10)
        with patch("civic_review.precedent._control_row",
                   side_effect=[intact, altered] * 8):
            result = invoke("challenge.replay")
            self.assertEqual(result["finding"], "CONTROL_FAILED")
            self.assertIsNone(result["proposed_change"])
            self.assertIsNone(invoke("appeal.propose")["proposal"])
            for section in ("appeal", "privacy", "equity"):
                files = package(new(), section)
                self.assertIn("control failed", files["REVIEW.md"])
                self.assertIsNone(json.loads(files["proposal.json"]))
