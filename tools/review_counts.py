"""Review one hand-checkable development fixture. No external input or sensor API."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from docs.privacy.rulebook import RULES, check

FIELD = "cell_occupancy_counts"
QUESTIONS = (15, 20, 25)
CASES = {
    "worked": {FIELD: [12, 18, 24, 29]},
    "empty": {FIELD: []},
    "forbidden": {FIELD: [10], "actor_id": "canary"},
    "over-budget": {FIELD: [10] * 17},
}


class Arguments(argparse.ArgumentParser):
    def error(self, message):
        # Do not reflect user-supplied paths, values or option names.
        self.exit(2, "REFUSED · choose a built-in case and output format with --help\n")


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def summarize(buckets):
    """Use only inclusive endpoints. Keep comparisons exact until display."""
    n = len(buckets)
    lower = sum(lo for lo, _ in buckets)
    upper = sum(hi for _, hi in buckets)
    decisions = []
    for threshold in QUESTIONS:
        answer = "INSUFFICIENT EVIDENCE"
        if n and lower >= threshold * n:
            answer = "SUPPORTED"
        elif n and upper < threshold * n:
            answer = "RULED OUT"
        decisions.append([threshold, answer])
    return {
        "windows": n,
        "mean_bounds": [lower / n, upper / n] if n else None,
        "decisions": decisions,
        "sampling_interval": "NOT ESTIMATED",
        "status": "REVIEWED" if n else "NO WINDOWS",
    }


def assess(record):
    """Reduce the trusted fixture to buckets before answering any question."""
    budget = RULES["development_example"]
    if (budget["source"] != "MODEL ASSUMPTION" or budget["field"] != FIELD
            or budget["retained_fields"] or budget["export_fields"]
            or any(type(budget[k]) is not int for k in ("width", "max_count", "max_windows"))
            or not 2 <= budget["width"] <= 100 or budget["max_count"] != 99
            or not 1 <= budget["max_windows"] <= 16):
        raise ValueError("unreviewed exercise budget")
    check({"tier": "coarse_features", "read": [FIELD], "retain": [],
           "export": [], "disposal": "discard_after_window"})
    if type(record) is not dict or record.keys() != {FIELD}:
        raise ValueError("unexpected field inventory")
    rows = record[FIELD]
    if type(rows) is not list or len(rows) > budget["max_windows"]:
        raise ValueError("window budget exceeded or malformed")
    if any(type(x) is not int or not 0 <= x <= budget["max_count"] for x in rows):
        raise ValueError("expected bounded whole counts")
    width = budget["width"]
    lows = [x // width * width for x in rows]
    buckets = [(lo, min(lo + width - 1, budget["max_count"])) for lo in lows]
    return summarize(buckets) | {"budget": {
        "tier": "coarse_features", "field": FIELD, "bucket_width": width,
        "max_count": budget["max_count"], "max_windows": budget["max_windows"],
        "retained_input_fields": [], "exported_input_fields": [],
        "experiment_retention": RULES["policies"]["coarse_features"]["retention"],
    }}


def replay(name):
    # Fingerprints identify only the shipped, public fixtures, never arbitrary input.
    record = CASES[name]
    result = {
        "case": name, "fixture_sha256": digest(record), "policy_sha256": digest(RULES),
        "claim": "SOFTWARE MEASUREMENT", "scope": "synthetic development arithmetic",
        "question": "Is the mean count per window at least the indicated value?",
    }
    try:
        return result | assess(record)
    except ValueError as error:
        return result | {"status": "REFUSED", "reason": str(error)}


def explain(result):
    yield f"Civic SafeLab  /  {result['case']}  /  {result['claim']}"
    yield "Synthetic development exercise only. No experiment authorized."
    if result["status"] == "REFUSED":
        yield "REFUSED · " + result["reason"]
    else:
        b = result["budget"]
        yield f"Read {b['field']} · {result['windows']}/{b['max_windows']} windows"
        yield f"Bucket width {b['bucket_width']} · whole counts 0–{b['max_count']}"
        yield "Drop exact counts and order. Retain/export zero input fields."
        yield "Experiment retention limits (ticks and bytes) remain UNSET."
        if result["mean_bounds"]:
            lo, hi = result["mean_bounds"]
            yield f"Possible mean [{lo:g}, {hi:g}] · midpoint {(lo+hi)/2:g} ± {(hi-lo)/2:g}"
        else:
            yield "No windows. Mean undefined."
        yield "Bounds reflect rounding only. Sampling interval NOT ESTIMATED."
        yield result["question"]
        for threshold, answer in result["decisions"]:
            yield f"  {threshold}  {answer}"
    yield "Fixture SHA-256 " + result["fixture_sha256"]
    yield "Policy SHA-256  " + result["policy_sha256"]


def main():
    parser = Arguments(description=__doc__, allow_abbrev=False)
    parser.add_argument("--case", choices=CASES, action="append")
    formats = parser.add_mutually_exclusive_group()
    formats.add_argument("--json", action="store_true")
    formats.add_argument("--html", action="store_true")
    args = parser.parse_args()
    if args.case and len(args.case) != 1:
        parser.error("ambiguous fixture")
    result = replay(args.case[0] if args.case else "worked")
    if args.html:
        from tools.review_page import render
        print(render(result))
    elif args.json:
        print(json.dumps(result, sort_keys=True))
    else:
        print("\n".join(explain(result)))
    return 2 if result["status"] == "REFUSED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
