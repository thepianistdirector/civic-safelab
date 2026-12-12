"""An offline appeal is a review of a fictional agreement, never an intervention."""
from .analysis import equity_report, privacy_review
from .ledger import UNKNOWN, compare, digest, subject
from .precedent import replay

CHANGES = {
    "UPHOLD": {"disposition": "UPHOLD_APPEAL", "remedy": "REQUIRE_ACCOUNTABILITY"},
    "DEFER": {"disposition": "DEFER_FOR_EVIDENCE", "remedy": "REQUEST_MISSING_OUTCOMES"},
    "PRIVACY": {"disposition": "PRIVACY_REVIEW", "remedy": "REVIEW_DISCLOSURE"},
    "TEXT_ONLY": {"format": "TEXT_ONLY"},
    "STANDARD": {"format": "STANDARD"},
}
LIMIT = 64


def _focus(row, case):
    district, _, call = subject(case)
    return (row["district"], row["call"]) == (district, call)


def challenge(case="station"):
    """Recreate a deliberately bad two-plan argument and the resident's objection."""
    ledger = compare(case)
    plans = ledger["plans"]
    service = subject(case)[1]
    focus = {key: next(g for g in value["groups"]
                       if _focus(g, case) and g["service"] == service)
             for key, value in plans.items()}
    other = next(g for g in plans["B"]["groups"] if _focus(g, case) and g["service"] != service)
    change = next(c for c in equity_report(case)["comparisons"]
                  if _focus(c, case) and c["service"] == service and c["plan"] == "B")
    coarse = privacy_review(case)["policies"][1]
    means = {p: focus[p]["mean_minutes"] for p in ("A", "B")}
    choice = "ABSTAIN" if UNKNOWN in means.values() else min(means, key=means.get)
    return {
        "case": case, "version": 1, "claim": "MODEL ASSUMPTION", "outcome": "OPEN",
        "question": "Should B replace A because the answered mean is shorter?",
        "flawed_suggestion": {"plan": choice, "mean_minutes": means.get(choice, UNKNOWN),
                              "fault": "Ignores obligations that never received help."},
        "appeal": "Count the second service even when the first one fulfilled its duty.",
        "evidence": {
            "gap": focus["B"]["unassigned"], "needed": focus["B"]["needed"],
            "unmet_range": change["unserved_range"], "coverage_p90": focus["B"]["need_p90"],
            "other_obligation": "FULFILLED" if other["qualified"] == other["needed"] else UNKNOWN,
            "privacy_objections_C": focus["C"]["privacy_objections"],
            "coarse_finding": coarse["decision"],
        },
        "review": "Independent panel. Record a remedy or request further evidence.",
        "input_digest": ledger["digest"],
    }


def new(case="station"):
    return {"version": 1, "case": case, "evidence": digest(challenge(case)), "history": []}


def _shape(obj, fields):
    if (type(obj) is not dict or set(obj) != set(fields)
            or type(obj["version"]) is not int or obj["version"] != 1):
        raise ValueError("invalid review document")


def _replay(docket):
    _shape(docket, ("version", "case", "evidence", "history"))
    history = docket["history"]
    if type(history) is not list or len(history) > LIMIT:
        raise ValueError("invalid history")
    if docket["evidence"] != new(docket["case"])["evidence"]:
        raise ValueError("changed evidence")
    stack = [{"disposition": "OPEN", "remedy": "NONE", "format": "STANDARD"}]
    for change in history:
        if change == "RESTORE" and len(stack) > 1:
            stack.pop()
        elif type(change) is str and change in CHANGES:
            changed = stack[-1] | CHANGES[change]
            if changed == stack[-1]:
                raise ValueError("no change")
            stack.append(changed)
        else:
            raise ValueError("unknown or unavailable change")
    return stack


def current(docket):
    return _replay(docket)[-1]


def suggest(docket, change=None):
    """Local deterministic critique. Compatible agents may propose the same schema."""
    current(docket)
    if change is None:
        change = replay(docket["case"])["proposed_change"]
    proposal = {"version": 1, "base": digest(docket), "change": change}
    preview(docket, proposal)
    return proposal


def _candidate(docket, proposal):
    _shape(proposal, ("version", "base", "change"))
    current(docket)
    if proposal["base"] != digest(docket):
        raise ValueError("stale proposal")
    return {**docket, "history": [*docket["history"], proposal["change"]]}


def preview(docket, proposal):
    before = current(docket)
    after = current(_candidate(docket, proposal))
    return {k: [before[k], after[k]] for k in before if before[k] != after[k]}


def decide(docket, proposal, *, confirm=False):
    """Only a local human workflow calls this. No write capability in the read API."""
    if confirm is not True:
        raise ValueError("explicit confirmation required")
    candidate = _candidate(docket, proposal)
    current(candidate)
    return candidate
