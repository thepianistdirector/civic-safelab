"""The public exercise accepts only bounded synthetic aggregates."""
import itertools
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import review_counts as review

ROOT = Path(__file__).resolve().parents[1]


def cli(*args):
    return subprocess.run([sys.executable, str(ROOT / "tools/review_counts.py"), *args],
                          cwd=ROOT / "tests", capture_output=True, text=True, timeout=5)


class ReviewTests(unittest.TestCase):
    def test_information_loss_changes_the_answer(self):
        for rows in ([12, 18, 24, 29], [10, 10, 20, 20], [19, 19, 29, 29]):
            result = review.assess({"cell_occupancy_counts": rows})
            self.assertEqual(result["mean_bounds"], [15, 24])
            self.assertEqual(result["decisions"], [
                [15, "SUPPORTED"], [20, "INSUFFICIENT EVIDENCE"], [25, "RULED OUT"]])
            self.assertEqual(result["windows"], 4)
            self.assertEqual(result["budget"]["retained_input_fields"], [])
            self.assertNotIn("counts", result)
            self.assertNotIn("rows", result)

    def test_bounds_cover_every_pair_in_two_buckets(self):
        for a, b in itertools.product(range(10, 20), range(20, 30)):
            result = review.assess({"cell_occupancy_counts": [a, b]})
            self.assertEqual(result["mean_bounds"], [15, 24])
            self.assertLessEqual(15, (a + b) / 2)
            self.assertLessEqual((a + b) / 2, 24)

    def test_boundaries_and_denominator(self):
        result = review.assess({"cell_occupancy_counts": [0, 9, 10, 99]})
        self.assertEqual(result["mean_bounds"], [25, 34])
        empty = review.assess({"cell_occupancy_counts": []})
        self.assertIsNone(empty["mean_bounds"])
        self.assertEqual(empty["windows"], 0)
        self.assertEqual({answer for _, answer in empty["decisions"]}, {"INSUFFICIENT EVIDENCE"})

    def test_deny_before_aggregation(self):
        good = {"cell_occupancy_counts": [12]}
        with patch.object(review, "summarize", side_effect=AssertionError):
            for field in ("actor_id", "World_Truth_ID", "location", "lat", "device_id",
                          "synthetic_grid_frame", "cell_motion_energy", "other"):
                with self.assertRaises(ValueError):
                    review.assess({**good, field: "secret"})
            for rows in ([True], [-1], [100], [1] * 17, [1.5], ["12"], [None],
                         [{"actor_id": 1}], [[12]], {}, None, "12"):
                with self.assertRaises(ValueError):
                    review.assess({"cell_occupancy_counts": rows})

    def test_policy_drift_stops_review(self):
        with patch.dict(review.RULES["policies"]["coarse_features"], allowed_input_fields=[]):
            with self.assertRaises(ValueError):
                review.assess({"cell_occupancy_counts": [12]})

    def test_cli_replays_and_redacts(self):
        one = cli("--json")
        self.assertEqual(one.returncode, 0, one.stderr)
        self.assertEqual(one.stdout, cli("--json").stdout)
        r = json.loads(one.stdout)
        self.assertEqual(r["mean_bounds"], [15, 24])
        self.assertEqual(r["sampling_interval"], "NOT ESTIMATED")
        self.assertEqual(len(r["fixture_sha256"]), 64)
        self.assertIn("INSUFFICIENT EVIDENCE", cli().stdout)
        for case in ("forbidden", "over-budget"):
            fail = cli("--case", case, "--json")
            self.assertEqual(fail.returncode, 2)
            self.assertEqual(json.loads(fail.stdout)["status"], "REFUSED")
            self.assertNotIn("canary", fail.stdout + fail.stderr)
            self.assertNotIn("mean_bounds", fail.stdout)
        self.assertNotIn("canary", cli("--case", "canary").stderr)

    def test_offline_report_and_refusal(self):
        result = cli("--html")
        self.assertEqual(result.returncode, 0)
        self.assertIn("<title>", result.stdout)
        self.assertIn("INSUFFICIENT EVIDENCE", result.stdout)
        self.assertIn("19.5 ± 4.5", result.stdout)
        self.assertIn('scope="row"', result.stdout)
        self.assertNotRegex(result.stdout, r"https?:|<script|<form|<iframe|canary")
        self.assertIn("No windows", cli("--html", "--case", "empty").stdout)
        failed = cli("--html", "--case", "forbidden")
        self.assertEqual(failed.returncode, 2)
        self.assertIn("REFUSED", failed.stdout)
        self.assertNotRegex(failed.stdout, "canary|<table|SUPPORTED")

    def test_repeated_case_is_ambiguous(self):
        result = cli("--case", "forbidden", "--case", "worked")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)
