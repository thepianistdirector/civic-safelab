"""Contract tests for CS-002: synthetic privacy threat model and policy manifest.

Standard-library only. Validates docs/privacy/threat-model-v0.1.md,
its machine-readable policy schema, and valid/invalid synthetic fixtures.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PRIVACY_DIR = ROOT / "docs" / "privacy"
DOC_PATH = PRIVACY_DIR / "threat-model-v0.1.md"
SCHEMA_PATH = PRIVACY_DIR / "privacy-policy-v0.1.schema.json"
EXAMPLES_PATH = PRIVACY_DIR / "privacy-policy-examples-v0.1.json"

REQUIRED_HEADINGS = (
    "## 1. Scope and claim boundary",
    "## 2. Trust boundaries and artifact lifecycle",
    "## 3. Sensing policy tiers and allowed feature inventories",
    "## 4. Retention and disposal contract",
    "## 5. Adversary models",
    "## 6. Registered synthetic privacy probes",
    "## 7. Prohibited data and stop rules",
    "## 8. Unresolved decisions (`UNSET`)",
)


def validate_privacy_case(case: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    kind = case.get("kind")
    payload = case.get("payload")
    if not isinstance(payload, dict):
        return ["payload must be a JSON object"]

    prohibited_fields = set(schema["prohibited_fields"])
    evaluator_only_fields = set(schema["evaluator_only_fields"])
    media_uri_prefixes = tuple(schema["prohibited_value_prefixes"])

    def scan(obj: Any, prefix: str = "") -> None:
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key.lower() in prohibited_fields:
                    errors.append(f"prohibited field present: {prefix}{key}")
                if kind == "observation" and key.lower() in evaluator_only_fields:
                    errors.append(f"evaluator-only field leaked into observation: {prefix}{key}")
                scan(value, f"{prefix}{key}.")
        elif isinstance(obj, list):
            for idx, item in enumerate(obj):
                scan(item, f"{prefix}[{idx}].")
        elif isinstance(obj, str) and obj.strip().lower().startswith(media_uri_prefixes):
            errors.append(f"real media URI value at {prefix.rstrip('.')}")

    scan(payload)

    if kind == "observation":
        tier = case.get("policy_tier")
        policies = schema["policies"]
        if tier not in policies:
            errors.append(f"unknown policy_tier: {tier!r}")
            return errors
        allowed = set(policies[tier]["allowed_input_fields"])
        for key in payload:
            lowered = key.lower()
            if lowered not in prohibited_fields and lowered not in evaluator_only_fields and key not in allowed:
                errors.append(f"field not allowed for policy {tier}: {key}")
        # EventCandidate inputs (event_only_fusion) carry no policy_tier field.
        if "policy_tier" in allowed and payload.get("policy_tier") != tier:
            errors.append("payload.policy_tier must match declared policy_tier")
    elif kind == "export_manifest":
        allowed_artifacts = set(schema["minimal_export_allowed_artifacts"])
        artifacts = payload.get("artifacts")
        if not isinstance(artifacts, list) or not artifacts:
            errors.append("export_manifest.artifacts must be a non-empty list")
        else:
            for art in artifacts:
                if art not in allowed_artifacts:
                    errors.append(f"artifact not in minimal export allowlist: {art}")
        if payload.get("temp_caches_disposed") is not True:
            errors.append("temp_caches_disposed must be true before export")
    else:
        errors.append(f"unknown privacy fixture kind: {kind!r}")

    return errors


class PrivacyContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.doc_text = DOC_PATH.read_text(encoding="utf-8")
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.examples = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))

    def test_threat_model_doc_has_all_required_sections(self) -> None:
        for heading in REQUIRED_HEADINGS:
            self.assertIn(heading, self.doc_text, f"missing required section: {heading}")
        self.assertIn("UNSET", self.doc_text)

    def test_schema_enforces_three_policies_and_unset_thresholds(self) -> None:
        self.assertEqual(self.schema["schemaVersion"], 1)
        self.assertTrue(self.schema["synthetic_only"])
        self.assertFalse(self.schema["external_datasets_allowed"])
        self.assertEqual(
            set(self.schema["policies"]),
            {"raw_synthetic_baseline", "coarse_features", "event_only_fusion"},
        )
        self.assertFalse(self.schema["policies"]["raw_synthetic_baseline"]["allow_minimal_export"])
        for name, entry in self.schema["thresholds"].items():
            self.assertEqual(entry["value"], "UNSET", f"threshold {name} must stay UNSET")

    def test_valid_privacy_cases_pass(self) -> None:
        for case in self.examples["valid_cases"]:
            errors = validate_privacy_case(case, self.schema)
            self.assertEqual(errors, [], f"valid case {case['case_id']} failed: {errors}")

    def test_invalid_privacy_cases_fail_closed(self) -> None:
        self.assertGreaterEqual(len(self.examples["invalid_cases"]), 11)
        for case in self.examples["invalid_cases"]:
            errors = validate_privacy_case(case, self.schema)
            self.assertTrue(errors, f"invalid case {case['case_id']} was unexpectedly accepted")
            expected = case["expected_error_substring"]
            self.assertTrue(
                any(expected in err for err in errors),
                f"invalid case {case['case_id']} errors {errors!r} missing {expected!r}",
            )


if __name__ == "__main__":
    unittest.main()
