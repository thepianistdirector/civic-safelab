"""Transfer a challenge between fictional groups, never an automatic ruling."""
from .analysis import _delay
from .ledger import UNKNOWN, compare, digest, measure, subject


def _inspect(report, group):
    def matches(row):
        return (row["district"], row["service"], row["call"]) == group

    plans = report["plans"]
    a, b = (next(row for row in plans[p]["groups"] if matches(row)) for p in ("A", "B"))
    return _pair(a, b)


def _pair(a, b):
    return {
        "support": b["needed"], "unknown": b["unknown"], "untimed": b["untimed"],
        "unassigned": b["unassigned"], "P90_change": _delay(b["need_p90"], a["need_p90"]),
        "unserved_change": b["unserved"] - a["unserved"],
        "answered_mean_lower": (UNKNOWN if UNKNOWN in (a["mean_minutes"], b["mean_minutes"])
                                else b["mean_minutes"] < a["mean_minutes"]),
    }


def _match(row):
    if row["unknown"] or row["untimed"] or row["answered_mean_lower"] == UNKNOWN:
        return "INSUFFICIENT_EVIDENCE"
    if row["answered_mean_lower"] and row["unassigned"] and row["unserved_change"] > 0:
        return "CHALLENGE_REPRODUCED"
    return "NO_MATCH"


def _control_row():
    """A fixed fully served reference independent of either plan."""
    return dict(district="STATION", service="MEDICAL", call="UNABLE",
                needed=40, acknowledged=40, waits=[[8, 30], [14, 10]], unserved=0,
                unassigned=0, unknown=0, untimed=0, false_referrals=0,
                privacy_objections=0, harms=0)


def replay(case="station"):
    """Apply only the precedent's factual conditions to the second service."""
    district, service, call = group = subject(case)
    other = (district, "MEDICAL" if service == "FIRE" else "FIRE", call)
    report = compare(case)
    target = _inspect(report, group)
    companion = _inspect(report, other)
    left, right = _control_row(), _control_row()
    control = _pair(measure(left), measure(right))
    check = _match(control)
    finding = _match(target)
    if left != right or check != "NO_MATCH":
        finding = "CONTROL_FAILED"
    elif finding == _match(companion) == "CHALLENGE_REPRODUCED":
        finding = "BOTH_SERVICES_REPRODUCED"
    advice = {"BOTH_SERVICES_REPRODUCED": "UPHOLD", "CHALLENGE_REPRODUCED": "UPHOLD",
              "INSUFFICIENT_EVIDENCE": "DEFER"}
    evidence = {"version": 1, "case": case, "subject": list(group),
                "precedent": "STATION-SECOND-SERVICE-v1",
                "input_digest": report["digest"], "target": target,
                "other": {"subject": list(other), "finding": _match(companion), **companion},
                "control": {"finding": check, "input_digest": digest([left, right]), **control},
                "finding": finding}
    return {**evidence, "claim": "MODEL ASSUMPTION", "evidence_digest": digest(evidence),
            "authority": "HUMAN_REVIEW_REQUIRED",
            "proposed_change": advice.get(finding)}
