"""Check CS-002 policy declarations against the merged event boundary."""
import unittest
from unittest.mock import Mock
from pathlib import Path

from docs.privacy.rulebook import RULES, check, load

HERE = Path(__file__).resolve().parents[1] / "docs"
TIERS = {"raw_synthetic_baseline", "coarse_features", "event_only_fusion"}


class PrivacyContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = load(HERE / "privacy/privacy-policy-examples-v0.1.json")
        cls.event = load(HERE / "benchmarks/plaza-event-contract-v0.1.schema.json")

    def test_inherits_event_boundary(self):
        self.assertTrue(RULES["synthetic_only"])
        self.assertFalse(RULES["external_datasets_allowed"])
        self.assertEqual(set(RULES["policies"]), TIERS)
        for kind in ("prohibited_fields", "evaluator_only_fields"):
            self.assertLessEqual(set(self.event[kind]), set(RULES[kind]))
        for tier, rule in RULES["policies"].items():
            fields = set(rule["allowed_input_fields"])
            self.assertTrue(fields.isdisjoint(RULES["prohibited_fields"]))
            self.assertTrue(fields.isdisjoint(RULES["evaluator_only_fields"]))
            self.assertFalse(rule["allow_person_history"])
            self.assertEqual(rule["retention"], {"ticks": "UNSET", "bytes": "UNSET"})
            if tier == "event_only_fusion":
                self.assertEqual(fields, set(self.event["allowed_record_fields"]["event_candidate"]))
        for ceiling in RULES["thresholds"].values():
            self.assertEqual(ceiling["value"], "UNSET")
            self.assertTrue(ceiling["rationale_needed"])

    def test_valid_declarations_are_specifications_only(self):
        valid = self.examples["valid_cases"]
        self.assertEqual({v["policy"]["tier"] for v in valid}, TIERS)
        for case in valid:
            with self.subTest(case=case["case_id"]):
                self.assertEqual(check(case["policy"]), "SPEC_ONLY")

    def test_expected_refusals(self):
        cases = self.examples["invalid_cases"]
        self.assertGreaterEqual(len(cases), 12)
        for case in cases:
            with self.subTest(case=case["case_id"]):
                with self.assertRaises(ValueError) as failure:
                    check(case["policy"])
                self.assertEqual(str(failure.exception), case["reason"])

    def test_fail_closed_without_echo(self):
        base = self.examples["valid_cases"][0]["policy"]
        for key in base:
            for value in [None, True, 0, {}, [["secret"]], {"world_truth_id": "secret"}]:
                with self.subTest(key=key, value=value):
                    with self.assertRaises(ValueError) as failure:
                        check({**base, key: value})
                    self.assertNotIn("secret", str(failure.exception))
            with self.assertRaises(ValueError):
                check({k: v for k, v in base.items() if k != key})

    def test_duplicate_fields_and_cross_tier_injection(self):
        for case in self.examples["valid_cases"]:
            policy = case["policy"]
            for fields in [policy["read"] * 2, ["person_id"], ["Ground_Truth_Class"],
                           ["actor_handles"], ["unknown"], ["rtsp://example.invalid"]]:
                with self.assertRaises(ValueError):
                    check({**policy, "read": fields})

    def test_duplicate_keys_cannot_hide_a_value(self):
        path = Mock()
        path.read_text.return_value = '{"read":["person_id"],"read":["event_class"]}'
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            load(path)

    def test_document_records_decision_boundaries(self):
        doc = (HERE / "privacy/threat-model-v0.1.md").read_text()
        for name in [*TIERS, *RULES["adversaries"], *RULES["probes"], "UNSET"]:
            self.assertIn(name, doc)
