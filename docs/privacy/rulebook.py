"""Validate field inventories only. No observation, execution or export API."""
import json
from pathlib import Path


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)


RULES = load(Path(__file__).with_name("privacy-policy-v0.1.schema.json"))


def check(policy):
    """Accept only closed, non-executable synthetic development declarations."""
    if type(policy) is not dict or policy.keys() != set(RULES["declaration_fields"]):
        raise ValueError("invalid declaration")
    tier = policy["tier"]
    if type(tier) is not str or tier not in RULES["policies"]:
        raise ValueError("unknown tier")
    rule = RULES["policies"][tier]
    if policy["disposal"] != RULES["disposal"]:
        raise ValueError("disposal required")
    for key in ("read", "retain", "export"):
        fields = policy[key]
        if type(fields) is not list or any(type(f) is not str for f in fields):
            raise ValueError("invalid inventory")
        if len(fields) != len(set(fields)):
            raise ValueError("duplicate field")
        for field in fields:
            if field.casefold() in RULES["evaluator_only_fields"]:
                raise ValueError("evaluator-only")
            if field.casefold() in RULES["prohibited_fields"]:
                raise ValueError("prohibited")
    if not policy["read"] or set(policy["read"]) - set(rule["allowed_input_fields"]):
        raise ValueError("undeclared input")
    if policy["retain"]:
        raise ValueError("retention blocked")
    allowed = set(rule["export_allowlist"]) & set(RULES["minimal_export_allowed_artifacts"])
    if set(policy["export"]) - allowed:
        raise ValueError("undeclared export")
    return "SPEC_ONLY"


if __name__ == "__main__":
    cases = load(Path(__file__).with_name("privacy-policy-examples-v0.1.json"))
    for case in cases["valid_cases"]:
        print(case["case_id"], check(case["policy"]))
    for case in cases["invalid_cases"]:
        try:
            check(case["policy"])
        except ValueError as exc:
            if str(exc) != case["reason"]:
                raise
            print(case["case_id"], "REFUSED", exc)
        else:
            raise SystemExit("expected refusal missing")
