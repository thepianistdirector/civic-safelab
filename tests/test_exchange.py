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
