"""Black-box offline exchange and recovery with an untrusted proposal."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ExchangeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.d = self.root / "private"
        self.run_cli("start", self.d)

    def run_cli(self, *args, stdin="", error=False):
        result = subprocess.run([sys.executable, "-m", "civic_review.exchange", *args],
                                input=stdin, capture_output=True, text=True, timeout=8)
        if error:
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertFalse(result.stdout)
            self.assertNotIn("secret", result.stderr)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def apply(self, proposal):
        diff = self.run_cli("preview", self.d, stdin=proposal)
        return self.run_cli("apply", self.d, "--confirm", diff["confirmation"], stdin=proposal)

    def test_correction_and_replay(self):
        bundle = self.root / "shared"
        self.run_cli("export", self.d, bundle, "--section", "appeal")
        self.assertEqual({p.name for p in bundle.iterdir()},
                         {"REVIEW.md", "report.json", "proposal.json"})
        report = json.loads((bundle / "report.json").read_text())
        self.assertEqual(report["evidence"]["gap"], 10)
        self.assertNotIn("history", report)
        self.assertNotIn("privacy_objections_C", report["evidence"])
        proposal = (bundle / "proposal.json").read_text()
        self.assertIn("UPHOLD", proposal)
        corrected = self.apply(proposal)
        self.assertEqual(corrected["current"]["disposition"], "UPHOLD_APPEAL")
        self.run_cli("preview", self.d, stdin=proposal, error=True)
        restore = self.run_cli("propose", self.d, "RESTORE")
        self.assertEqual(self.apply(json.dumps(restore))["current"]["disposition"], "OPEN")
        self.assertEqual(self.run_cli("show", self.d)["revision"], 2)
        self.run_cli("preview", self.d, stdin=proposal, error=True)
        self.run_cli("export", self.d, bundle, error=True)

    def test_stale_return_and_changed_diff(self):
        old = json.dumps(self.run_cli("propose", self.d, "PRIVACY"))
        diff = self.run_cli("preview", self.d, stdin=old)
        manual = json.dumps(self.run_cli("propose", self.d, "TEXT_ONLY"))
        self.run_cli("apply", self.d, "--confirm", diff["confirmation"], stdin=manual, error=True)
        self.apply(manual)
        self.assertIn("stale", self.run_cli("preview", self.d, stdin=old, error=True))
        new = self.apply(json.dumps(self.run_cli("propose", self.d, "PRIVACY")))
        self.assertEqual(new["current"]["format"], "TEXT_ONLY")
        self.assertEqual(new["current"]["disposition"], "PRIVACY_REVIEW")

    def test_selection_does_not_expose_exact_data(self):
        for name in ("privacy", "appeal", "equity"):
            folder = self.root / name
            self.run_cli("export", self.d, folder, "--section", name)
            wire = (folder / "report.json").read_text()
            self.assertNotRegex(wire, 'waits|mean_minutes|input_digest|history|20.5|21.5|20.75')
            if name == "privacy":
                self.assertNotIn("unserved", wire)
                self.assertNotIn("gap", wire)
                self.assertIn("INSUFFICIENT EVIDENCE", wire)

    def test_unsafe_input_and_damaged_history(self):
        for value in ('{"change":"secret"}', '["secret"]', "{" * 1200,
                      '{"version":1,"version":1}', "secret" * 2000):
            self.run_cli("preview", self.d, stdin=value, error=True)
        self.run_cli("start", self.d, error=True)
        self.assertEqual(self.run_cli("show", self.d)["revision"], 0)
        self.apply(json.dumps(self.run_cli("propose", self.d, "DEFER")))
        first = self.d / "000.json"
        first.write_text("secret")
        self.run_cli("show", self.d, error=True)
        self.assertEqual(first.read_text(), "secret")

    def test_repeat_options_are_refused_and_sidecars_are_ignored(self):
        self.run_cli("start", self.root / "other", "--case", "incomplete",
                     "--case", "station", error=True)
        self.run_cli("export", self.d, self.root / "out", "--section", "privacy",
                     "--section=appeal", error=True)
        (self.d / "._000.json").write_text("sidecar")
        self.assertEqual(self.run_cli("show", self.d)["revision"], 0)

    def test_export_never_manufactures_a_change(self):
        from civic_review.appeals import new
        from civic_review.exchange import package
        for case, action, section in (("station", "UPHOLD", "appeal"),
                                      ("incomplete", "DEFER", "equity"),
                                      ("station", "PRIVACY", "privacy")):
            docket = dict(new(case), history=[action])
            files = package(docket, section)
            self.assertIsNone(json.loads(files["proposal.json"])["change"])
            self.assertIn("current_disposition", json.loads(files["report.json"]))
        full = dict(new(), history=["UPHOLD", "DEFER"] * 32)
        files = package(full, "appeal")
        self.assertIn("read-only", files["REVIEW.md"])
        self.assertIsNone(json.loads(files["proposal.json"]))

    def test_cli_preview_matches_python_and_is_bound_to_action(self):
        from civic_review.appeals import new, preview, suggest
        docket = new()
        for action in ("UPHOLD", "DEFER"):
            self.apply(json.dumps(self.run_cli("propose", self.d, action)))
            docket["history"].append(action)
        for action in ("RESTORE", "UPHOLD"):
            offer = suggest(docket, action)
            shown = self.run_cli("preview", self.d, stdin=json.dumps(offer))
            self.assertEqual(shown, preview(docket, offer))

    def test_only_equity_discloses_reference_uncertainty(self):
        from unittest.mock import patch
        from civic_review.appeals import new
        from civic_review.exchange import package
        from civic_review.ledger import fixture

        data = fixture()
        data["plans"]["A"]["groups"][0].update(unknown=5, waits=[[12, 35]])
        with patch("civic_review.ledger.fixture", return_value=data):
            docket = new()
            files = package(docket, "equity")
            evidence = json.loads(files["report.json"])["evidence"]
            self.assertEqual(evidence["reference_unserved_range"], [0, 5])
            self.assertEqual(evidence["unserved_change_range"], [5, 10])
            self.assertIn("unserved change range — [5, 10]", files["REVIEW.md"])
            for section in ("privacy", "appeal"):
                excerpt = package(docket, section)
                self.assertNotIn("reference_unserved_range", excerpt["report.json"])
                self.assertNotIn("unserved change range", excerpt["REVIEW.md"])
