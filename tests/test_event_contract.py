"""Contract tests for CS-001: fictional-plaza event and benign-confounder specification.

Standard-library only. Validates docs/benchmarks/plaza-event-contract-v0.1.md,
its machine-readable schema, and wholly synthetic valid/invalid examples.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
BENCHMARKS_DIR = ROOT / "docs" / "benchmarks"
DOC_PATH = BENCHMARKS_DIR / "plaza-event-contract-v0.1.md"
SCHEMA_PATH = BENCHMARKS_DIR / "plaza-event-contract-v0.1.schema.json"
EXAMPLES_PATH = BENCHMARKS_DIR / "plaza-event-examples-v0.1.json"

REQUIRED_HEADINGS = (
    "## 1. Scope and non-goals",
    "## 2. Event episode records",
    "## 3. Observable physical criteria",
    "## 4. Benign confounders and no-event exposure",
    "## 5. UNKNOWN and abstention",
    "## 6. Overlap and matching rules",
    "## 7. Base-rate assumptions",
    "## 8. Error-cost categories",
    "## 9. Invalid cases",
    "## 10. Evaluator-only fields",
    "## 11. Unresolved decisions",
)


def _is_member(value: Any, allowed: set[str]) -> bool:
    """Enum membership that fails closed on non-string (including unhashable) values."""
    return isinstance(value, str) and value in allowed


def validate_record(record: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    """Validate an event episode or candidate record against the CS-001 contract."""
    errors: list[str] = []
    if not isinstance(record, dict):
        return ["record must be a JSON object"]

    prohibited_fields = {f.lower() for f in schema["prohibited_fields"]}
    prohibited_labels = set(schema["prohibited_label_categories"])
    evaluator_only_fields = {f.lower() for f in schema["evaluator_only_fields"]}
    allowed_classes = set(schema["allowed_event_classes"])
    allowed_abstention = set(schema["allowed_abstention_reasons"])
    allowed_confounders = set(schema["allowed_confounder_types"])
    allowed_partitions = {"development", "selection", "confirmation"}
    record_kind = record.get("record_kind")

    if not _is_member(record_kind, {"event_episode", "event_candidate"}):
        errors.append(f"invalid record_kind: {record_kind!r}")

    # Check prohibited fields at any nesting depth.
    def scan_keys(obj: Any, prefix: str = "") -> None:
        if isinstance(obj, dict):
            for key, value in obj.items():
                key_lower = key.lower()
                if key_lower in prohibited_fields:
                    errors.append(f"prohibited field present: {prefix}{key}")
                if record_kind == "event_candidate" and key_lower in evaluator_only_fields:
                    errors.append(f"evaluator-only field leaked into candidate: {prefix}{key}")
                scan_keys(value, f"{prefix}{key}.")
        elif isinstance(obj, list):
            for idx, item in enumerate(obj):
                scan_keys(item, f"{prefix}[{idx}].")

    scan_keys(record)

    # Strict allowlists with exact field names: undeclared fields fail closed at the top level and inside region.
    allowed_fields = schema["allowed_record_fields"].get(record_kind, []) if isinstance(record_kind, str) else []
    for key in record:
        if key not in allowed_fields and key.lower() not in prohibited_fields:
            errors.append(f"undeclared field: {key}")
    if isinstance(record.get("region"), dict):
        for key in record["region"]:
            if key not in schema["allowed_region_fields"] and key.lower() not in prohibited_fields:
                errors.append(f"undeclared field: region.{key}")

    # Check required common fields.
    for field in ("record_id", "event_class", "start_tick", "end_tick", "tick_duration_seconds", "region"):
        if field not in record:
            errors.append(f"missing required field: {field}")

    record_id = record.get("record_id")
    if "record_id" in record and (not isinstance(record_id, str) or not record_id.strip()):
        errors.append("record_id must be a non-empty string")

    event_class = record.get("event_class")
    if _is_member(event_class, prohibited_labels):
        errors.append(f"prohibited event class: {event_class!r}")
    elif not _is_member(event_class, allowed_classes):
        errors.append(f"unsupported event_class: {event_class!r}")

    start_tick = record.get("start_tick")
    end_tick = record.get("end_tick")
    if type(start_tick) is not int or start_tick < 0:
        errors.append("start_tick must be a non-negative integer")
    if type(end_tick) is not int or (type(start_tick) is int and end_tick <= start_tick):
        errors.append("end_tick must be an integer strictly greater than start_tick")

    tick_dur = record.get("tick_duration_seconds")
    if not isinstance(tick_dur, (int, float)) or isinstance(tick_dur, bool) or tick_dur <= 0:
        errors.append("tick_duration_seconds must be a positive number")

    region = record.get("region")
    if isinstance(region, dict):
        frame_id = region.get("frame_id")
        if not isinstance(frame_id, str) or not frame_id.strip():
            errors.append("region.frame_id must be a non-empty string")
        if region.get("units") != "metres":
            errors.append("region.units must be 'metres'")
        bounds = region.get("bounds_m")
        if (
            not isinstance(bounds, list)
            or len(bounds) != 4
            or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in bounds)
        ):
            errors.append("region.bounds_m must be [x_min, y_min, x_max, y_max] numbers")
        elif bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
            errors.append("region.bounds_m must satisfy x_max > x_min and y_max > y_min")
        if "uncertainty_m" in region:
            unc = region["uncertainty_m"]
            if isinstance(unc, bool) or not isinstance(unc, (int, float)) or unc < 0:
                errors.append("region.uncertainty_m must be a non-negative number")
    else:
        errors.append("region must be an object")

    if event_class == "UNKNOWN":
        reason = record.get("abstention_reason")
        if not _is_member(reason, allowed_abstention):
            errors.append(f"UNKNOWN record requires valid abstention_reason, got {reason!r}")
    elif "abstention_reason" in record and not _is_member(record["abstention_reason"], allowed_abstention):
        errors.append(f"unsupported abstention_reason: {record['abstention_reason']!r}")

    if record_kind == "event_candidate":
        conf = record.get("confidence")
        if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not (0.0 <= conf <= 1.0):
            errors.append("event_candidate.confidence must be in [0.0, 1.0]")
        if not isinstance(record.get("evidence_channel"), str) or not record["evidence_channel"].strip():
            errors.append("event_candidate.evidence_channel must be a non-empty string")
        if "review_needed" in record and not isinstance(record["review_needed"], bool):
            errors.append("event_candidate.review_needed must be a boolean")

    if record_kind == "event_episode":
        for ev_field in ("world_truth_id", "partition_role", "generation_explanation"):
            if not isinstance(record.get(ev_field), str) or not record[ev_field].strip():
                errors.append(f"event_episode missing evaluator-only field: {ev_field}")
        if not _is_member(record.get("partition_role"), allowed_partitions):
            errors.append(f"invalid partition_role: {record.get('partition_role')!r}")
        handles = record.get("actor_handles")
        if "actor_handles" in record and (
            not isinstance(handles, list) or not all(isinstance(h, str) and h.strip() for h in handles)
        ):
            errors.append("event_episode.actor_handles must be a list of non-empty strings")
        if "confounder_type" in record:
            if event_class != "NO_EVENT":
                errors.append("confounder_type is only permitted on NO_EVENT episodes")
            if not _is_member(record["confounder_type"], allowed_confounders):
                errors.append(f"unsupported confounder_type: {record['confounder_type']!r}")

    return errors


class EventContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.doc_text = DOC_PATH.read_text(encoding="utf-8")
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.examples = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))

    def test_contract_document_has_all_required_sections(self) -> None:
        for heading in REQUIRED_HEADINGS:
            self.assertIn(heading, self.doc_text, f"missing required section: {heading}")
        self.assertIn("UNSET", self.doc_text, "unresolved thresholds must be explicitly marked UNSET")

    def test_schema_declares_synthetic_only_and_unset_thresholds(self) -> None:
        self.assertEqual(self.schema["schemaVersion"], 1)
        self.assertEqual(self.schema["contractId"], "plaza-event-contract-v0.1")
        self.assertTrue(self.schema["synthetic_only"])
        self.assertIn("UNKNOWN", self.schema["allowed_event_classes"])
        self.assertIn("NO_EVENT", self.schema["allowed_event_classes"])
        for name, entry in self.schema["thresholds"].items():
            self.assertEqual(
                entry["value"],
                "UNSET",
                f"threshold {name} must remain UNSET until justified and maintainer-reviewed",
            )
            self.assertTrue(entry.get("rationale_needed"), f"threshold {name} must state rationale needed")

    def test_valid_synthetic_examples_pass_validation(self) -> None:
        valid_cases = self.examples["valid_cases"]
        self.assertGreaterEqual(len(valid_cases), 5)
        seen_classes = set()
        for case in valid_cases:
            errors = validate_record(case["record"], self.schema)
            self.assertEqual(errors, [], f"valid case {case['case_id']} failed: {errors}")
            seen_classes.add(case["record"]["event_class"])
        self.assertTrue({"FALL", "COLLISION", "CROWD_PRESSURE", "ACOUSTIC_IMPULSE", "NO_EVENT", "UNKNOWN"}.issubset(seen_classes))

    def test_invalid_cases_are_rejected_for_expected_reasons(self) -> None:
        invalid_cases = self.examples["invalid_cases"]
        self.assertGreaterEqual(len(invalid_cases), 18)
        for case in invalid_cases:
            errors = validate_record(case["record"], self.schema)
            self.assertTrue(errors, f"invalid case {case['case_id']} was unexpectedly accepted")
            expected_substring = case["expected_error_substring"]
            self.assertTrue(
                any(expected_substring in err for err in errors),
                f"invalid case {case['case_id']} errors {errors!r} did not include {expected_substring!r}",
            )


if __name__ == "__main__":
    unittest.main()
