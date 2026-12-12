"""Transfer a challenge between fictional groups, never an automatic ruling."""
from .analysis import _delay, unmet_comparison
from .ledger import CONTROL_GROUP, UNKNOWN, compare, digest, subject


def _rows(report, group):
    def matches(row):
        return (row["district"], row["service"], row["call"]) == group

    plans = report["plans"]
    return tuple(next(row for row in plans[p]["groups"] if matches(row)) for p in ("A", "B"))


def _pair(a, b):
    return {
        **unmet_comparison(a, b), "reference_untimed": a["untimed"],
        "support": b["needed"], "unknown": b["unknown"], "untimed": b["untimed"],
        "unassigned": b["unassigned"], "P90_change": _delay(b["need_p90"], a["need_p90"]),
        "answered_mean_lower": (UNKNOWN if UNKNOWN in (a["mean_minutes"], b["mean_minutes"])
                                else b["mean_minutes"] < a["mean_minutes"]),
    }


def _match(row):
    if (row["unknown"] or row["untimed"] or row["reference_unknown"]
            or row["reference_untimed"] or row["answered_mean_lower"] == UNKNOWN):
        return "INSUFFICIENT_EVIDENCE"
    if row["answered_mean_lower"] and row["unassigned"] and row["unserved_change"] > 0:
        return "CHALLENGE_REPRODUCED"
    return "NO_MATCH"


def _control(report):
    # Neither service under appeal belongs to this able-to-call stratum.
    left, right = _rows(report, CONTROL_GROUP)
    comparison = _pair(left, right)
    # Hand count for the unchanged reference: 30 at 8 minutes, 10 at 14.
    expected = (40, 40, 9.5, 14)
    observed = (left["needed"], left["timed"], left["mean_minutes"], left["need_p90"])
    bins_digest = report["control_histogram_digest"]
    expected_bins = [[8, 30], [14, 10]]
    passed = (bins_digest == digest([expected_bins, expected_bins])
              and left == right and observed == expected and _match(comparison) == "NO_MATCH")
    return {"subject": list(CONTROL_GROUP), "input_digest": digest([left, right, bins_digest]),
            "finding": "NO_MATCH" if passed else "CONTROL_FAILED", **comparison}


def replay(case="station"):
    """Apply the precedent to one of the built-in comparisons."""
    return _replay_report(compare(case))


def _replay_report(report):
    case = report["case"]
    district, service, call = group = subject(case)
    other = (district, "MEDICAL" if service == "FIRE" else "FIRE", call)
    target = _pair(*_rows(report, group))
    companion = _pair(*_rows(report, other))
    control = _control(report)
    finding = _match(target)
    if control["finding"] == "CONTROL_FAILED":
        finding = "CONTROL_FAILED"
    elif finding == _match(companion) == "CHALLENGE_REPRODUCED":
        finding = "BOTH_SERVICES_REPRODUCED"
    advice = {"BOTH_SERVICES_REPRODUCED": "UPHOLD", "CHALLENGE_REPRODUCED": "UPHOLD"}
    if target["unknown"] or target["reference_unknown"]:
        advice["INSUFFICIENT_EVIDENCE"] = "DEFER"
    evidence = {"version": 1, "case": case, "subject": list(group),
                "precedent": "STATION-SECOND-SERVICE-v1",
                "input_digest": report["digest"], "target": target,
                "other": {"subject": list(other), "finding": _match(companion), **companion},
                "control": control,
                "finding": finding}
    return {**evidence, "claim": "MODEL ASSUMPTION", "evidence_digest": digest(evidence),
            "authority": "HUMAN_REVIEW_REQUIRED",
            "proposed_change": advice.get(finding)}


def missing_reason(target):
    if target["unknown"] or target["reference_unknown"]:
        return "Some outcomes are unknown. Request evidence before a decision."
    if target["untimed"] or target["reference_untimed"]:
        return "All outcomes are known. Some qualified responses lack wait times."
    for plan, field in (("A", "reference_unserved_range"), ("B", "unserved_range")):
        if target["support"] and target[field][0] == target["support"]:
            return (f"In plan {plan}, all {target['support']} obligations are confirmed unserved. "
                    "There is no answered mean to compare.")
    return "There are too few timed responses to compare answered means."
