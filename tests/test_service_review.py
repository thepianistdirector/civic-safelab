"""Check release decisions and the difference between delay and unmet need."""
import json
import unittest

from civic_review.analysis import equity_report, privacy_review, released_mean
from civic_review.ledger import fixture


class ComparisonTests(unittest.TestCase):
    def test_both_decisions_with_an_unchanged_question(self):
        report = privacy_review()
        fine, strict = report["policies"]
        self.assertEqual(fine["bounds"], [20.5, 21.5])
        self.assertEqual(fine["decision"], "SUPPORTED")
        self.assertEqual(strict["bounds"], [15, 24])
        self.assertEqual(strict["decision"], "INSUFFICIENT EVIDENCE")
        self.assertEqual(fine["windows"], strict["windows"])
        self.assertEqual(strict["windows"], 40)
        for key in ("waits", "mean_minutes", "served_p90", "need_p90"):
            self.assertNotIn('"' + key + '"', json.dumps(report))
        self.assertEqual(report["sampling_interval"], "NOT ESTIMATED")

    def test_two_compatible_histograms_disagree_about_twenty(self):
        for low, high in ((10, 20), (19, 29)):
            row = fixture()["plans"]["A"]["groups"][0]
            row.update(waits=[[low, 20], [high, 20]])
            self.assertEqual(released_mean(row, 10)["bounds"], [15, 24])

    def test_unknown_and_denied_are_distinct(self):
        row = fixture("incomplete")["plans"]["B"]["groups"][0]
        self.assertIsNone(released_mean(row, 10)["bounds"])
        for width in (True, 0, 5, 10.0, "10"):
            with self.assertRaises(ValueError):
                released_mean(row, width)
        with self.assertRaises(ValueError):
            released_mean({**row, "name": "private"}, 10)

    def test_benefit_and_harm_are_never_netted(self):
        report = equity_report()
        self.assertEqual(len(report["comparisons"]), 16)
        b, c = [r for r in report["comparisons"]
                if r["district"] == "STATION" and r["service"] == "FIRE"
                and r["call"] == "UNABLE"]
        self.assertEqual((b["plan"], b["unserved_change"]), ("B", 10))
        self.assertEqual(b["served_p90_change"], -5)
        self.assertEqual(b["need_p90_change"], "UNREACHED")
        self.assertEqual(b["false_referrals_change"], 2)
        self.assertEqual(b["harms_change"], 1)
        self.assertEqual((c["plan"], c["need_p90_change"]), ("C", -13))
        self.assertEqual(c["privacy_objections_change"], 4)
        self.assertNotIn("winner", report)

    def test_keep_doubt_in_the_denominator(self):
        b = equity_report("incomplete")["comparisons"][0]
        self.assertEqual(b["unserved_range"], [10, 15])
        self.assertEqual(b["served_p90_change"], "UNKNOWN")
        self.assertEqual(b["need_p90_change"], "UNREACHED")
        self.assertEqual(b["needed"], 40)

    def test_cli_matches_callable_operations(self):
        import subprocess
        import sys
        from civic_review.operations import invoke

        for name in ("service.compare", "equity.report", "privacy.review"):
            out = subprocess.check_output([sys.executable, "-m", "civic_review", name,
                                           "--case", "incomplete"], timeout=5)
            self.assertEqual(json.loads(out), invoke(name, "incomplete"))
        with self.assertRaises(ValueError):
            invoke("service.compare", {"device": "private"})
        with self.assertRaises(ValueError):
            invoke("write")

    def test_reached_from_unreached_is_not_missing_data(self):
        from civic_review.analysis import _delay
        self.assertEqual(_delay(24, "UNREACHED"), "NEWLY_REACHED")
        self.assertEqual(_delay(24, "UNKNOWN"), "UNKNOWN")

    def test_case_cannot_be_overridden(self):
        import subprocess
        import sys
        result = subprocess.run([sys.executable, "-m", "civic_review", "equity.report",
                                 "--case", "incomplete", "--case=station"], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)

    def test_unmet_change_bounds_include_both_plans(self):
        from unittest.mock import patch

        for baseline, candidate, bounds in ((5, 0, [-3, 2]), (0, 3, [2, 5]),
                                            (5, 3, [-3, 5]), (0, 0, [2, 2])):
            with self.subTest(baseline=baseline, candidate=candidate):
                data = fixture()
                a, b = (data["plans"][p]["groups"][0] for p in ("A", "B"))
                a.update(unknown=baseline, waits=[[12, 40 - baseline]])
                b.update(unknown=candidate, waits=[[12, 38 - candidate]],
                         unserved=2, unassigned=2)
                with patch("civic_review.ledger.fixture", return_value=data):
                    row = equity_report()["comparisons"][0]
                self.assertEqual(row["unserved_change"], 2)
                self.assertEqual(row["reference_unknown"], baseline)
                self.assertEqual(row["reference_unserved_range"], [0, baseline])
                self.assertEqual(row["unserved_range"], [2, 2 + candidate])
                self.assertEqual(row["unserved_change_range"], bounds)
