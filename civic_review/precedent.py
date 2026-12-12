"""Transfer a challenge between fictional groups, never an automatic ruling."""
from .analysis import equity_report
from .ledger import UNKNOWN, compare, digest, subject


def _inspect(report, equity, group):
    def matches(row):
        return (row["district"], row["service"], row["call"]) == group

    plans = report["plans"]
    a, b = (next(row for row in plans[p]["groups"] if matches(row)) for p in ("A", "B"))
    delta = next(row for row in equity["comparisons"] if row["plan"] == "B" and matches(row))
    return {
        "support": b["needed"], "unknown": b["unknown"], "untimed": b["untimed"],
        "unassigned": b["unassigned"], "P90_change": delta["need_p90_change"],
        "unserved_change": delta["unserved_change"],
        "answered_mean_lower": (UNKNOWN if UNKNOWN in (a["mean_minutes"], b["mean_minutes"])
                                else b["mean_minutes"] < a["mean_minutes"]),
    }


def _match(row):
    if row["unknown"] or row["untimed"] or row["answered_mean_lower"] == UNKNOWN:
        return "INSUFFICIENT_EVIDENCE"
    if row["answered_mean_lower"] and row["unassigned"] and row["unserved_change"] > 0:
        return "CHALLENGE_REPRODUCED"
    return "NO_MATCH"


def replay(case="station"):
    """Apply only the precedent's factual conditions to the second service."""
    district, service, call = group = subject(case)
    other = (district, "MEDICAL" if service == "FIRE" else "FIRE", call)
    report, equity = compare(case), equity_report(case)
    target = _inspect(report, equity, group)
    control = _inspect(report, equity, other)
    finding = _match(target)
    if _match(control) != "NO_MATCH":
        finding = "CONTROL_FAILED"
    evidence = {"version": 1, "case": case, "subject": list(group),
                "precedent": "STATION-SECOND-SERVICE-v1",
                "input_digest": report["digest"], "target": target,
                "control": {"subject": list(other), "finding": _match(control), **control},
                "finding": finding}
    return {**evidence, "claim": "MODEL ASSUMPTION", "evidence_digest": digest(evidence),
            "authority": "HUMAN_REVIEW_REQUIRED",
            "proposed_change": "UPHOLD" if finding == "CHALLENGE_REPRODUCED" else "DEFER"}
