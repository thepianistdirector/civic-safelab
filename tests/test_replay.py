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

    def test_actual_control_runs_through_ledger_without_mocks(self):
        from civic_review.ledger import _compare_fixture, fixture
        from civic_review.precedent import _replay_report
        for plan, patch in (("B", dict(waits=[[8, 30]], unserved=10, unassigned=10)),
                            ("A", dict(waits=[[7, 30], [14, 10]]))):
            with self.subTest(plan=plan):
                data = fixture()
                report = _compare_fixture(data)
                self.assertEqual(_replay_report(report), invoke("challenge.replay"))
                row = next(r for r in data["plans"][plan]["groups"]
                           if (r["district"], r["service"], r["call"]) ==
                           ("STATION", "MEDICAL", "ABLE"))
                row.update(patch)
                result = _replay_report(_compare_fixture(data))
                self.assertNotEqual(report["digest"], result["input_digest"])
                self.assertEqual(result["finding"], "CONTROL_FAILED")
                self.assertEqual(result["control"]["finding"], "CONTROL_FAILED")
                self.assertIsNone(result["proposed_change"])

    def test_missing_time_is_not_an_unknown_outcome(self):
        from unittest.mock import patch
        from civic_review.ledger import _group
        for plan in ("A", "B"):
            def untimed(name, group, case):
                row = _group(name, group, case)
                if name == plan and group == ("STATION", "FIRE", "UNABLE"):
                    row.update(waits=[[12, 39]], untimed=1, unserved=0, unassigned=0)
                return row

            with self.subTest(plan=plan), patch("civic_review.ledger._group", untimed):
                result = invoke("challenge.replay")
                self.assertEqual(result["finding"], "INSUFFICIENT_EVIDENCE")
                self.assertIsNone(result["proposed_change"])
                response = invoke("appeal.propose")
                self.assertIsNone(response["proposal"])
                self.assertIn("wait times", response["reason"])
                self.assertNotIn("unknown", response["reason"])
                for section in ("appeal", "equity", "privacy"):
                    files = package(new(), section)
                    self.assertIsNone(json.loads(files["proposal.json"]))
                    if section == "privacy":
                        self.assertIn("Insufficient evidence", files["REVIEW.md"])
                        self.assertNotIn("wait times", files["REVIEW.md"])
                    else:
                        self.assertIn("wait times", files["REVIEW.md"])
                    self.assertNotIn("DEFER", files["REVIEW.md"])

    def test_equal_answered_means_do_not_favour_a(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def tie(plan, group, case):
            row = _group(plan, group, case)
            if plan == "A" and group == ("STATION", "FIRE", "UNABLE"):
                row.update(waits=[[18, 40]])
            return row

        with patch("civic_review.ledger._group", tie):
            self.assertEqual(challenge()["flawed_suggestion"]["plan"], "ABSTAIN")

    def test_unknown_reference_can_reverse_the_market_difference(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def uncertain(plan, group, case):
            row = _group(plan, group, case)
            if plan == "A" and group == ("MARKET", "MEDICAL", "UNABLE"):
                row.update(waits=[[12, 35]], unknown=5)
            return row

        with patch("civic_review.ledger._group", uncertain):
            result = invoke("challenge.replay", "market")
            self.assertEqual(result["finding"], "INSUFFICIENT_EVIDENCE")
            self.assertEqual(result["proposed_change"], "DEFER")
            self.assertEqual(result["target"]["unserved_change"], 2)
            self.assertEqual(result["target"]["unserved_change_range"], [-3, 2])
            self.assertEqual(result["other"]["unserved_change_range"], [0, 0])
            files = package(new("market"), "equity")
            self.assertEqual(json.loads(files["report.json"])["evidence"]
                             ["unserved_change_range"], [-3, 2])

    def test_actual_control_detects_equal_summaries_with_different_bins(self):
        from civic_review.ledger import _compare_fixture, fixture
        from civic_review.precedent import _replay_report

        clean = _compare_fixture(fixture())
        expected = _replay_report(clean)["control"]["input_digest"]
        for changed in ("A", "B", "AB"):
            with self.subTest(changed=changed):
                data = fixture()
                for plan in changed:
                    group = next(r for r in data["plans"][plan]["groups"]
                                 if (r["district"], r["service"], r["call"]) ==
                                 ("STATION", "MEDICAL", "ABLE"))
                    group["waits"] = [[7, 15], [9, 15], [14, 10]]
                report = _compare_fixture(data)
                self.assertEqual(clean["plans"], report["plans"])
                result = _replay_report(report)
                self.assertEqual(result["finding"], "CONTROL_FAILED")
                self.assertNotEqual(result["control"]["input_digest"], expected)
                self.assertIsNone(result["proposed_change"])

    def test_failed_source_control_stops_every_export(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def changed(plan, group, case):
            row = _group(plan, group, case)
            if plan == "B" and group == ("STATION", "MEDICAL", "ABLE"):
                row["waits"] = [[7, 15], [9, 15], [14, 10]]
            return row

        with patch("civic_review.ledger._group", changed):
            self.assertIsNone(invoke("appeal.propose")["proposal"])
            for section in ("appeal", "equity", "privacy"):
                with self.subTest(section=section):
                    files = package(new(), section)
                    self.assertIsNone(json.loads(files["proposal.json"]))
                    self.assertIn("control failed", files["REVIEW.md"])
                    self.assertIn("read-only", files["REVIEW.md"])
                    self.assertNotIn("Edit only", files["REVIEW.md"])

    def test_no_answer_is_different_from_missing_outcomes(self):
        from unittest.mock import patch
        from civic_review.ledger import _group

        def unanswered(plan, group, case):
            row = _group(plan, group, case)
            if plan == "B" and group == ("STATION", "FIRE", "UNABLE"):
                row.update(waits=[], unserved=40, unassigned=40)
            return row

        with patch("civic_review.ledger._group", unanswered):
            response = invoke("appeal.propose")
            self.assertIsNone(response["proposal"])
            self.assertIn("all 40 obligations are confirmed unserved", response["reason"])
            self.assertNotIn("unknown", response["reason"])
            self.assertIn(response["reason"], package(new(), "equity")["REVIEW.md"])
