"""Shared read operations. Callers can choose an exercise, never supply records."""
from .analysis import equity_report, privacy_review
from .appeals import challenge, new, suggest
from .ledger import CASES, compare
from .precedent import missing_reason, replay


def propose(case="station"):
    """Return advice for the opening revision only. No access to local files."""
    proposal = suggest(new(case))
    result = replay(case)
    reason = {
        "BOTH_SERVICES_REPRODUCED": "Both services leave unmet duties. Review both gaps.",
        "CHALLENGE_REPRODUCED": "The unanswered second obligation invalidates an answered-only comparison.",
        "INSUFFICIENT_EVIDENCE": missing_reason(result["target"]),
        "CONTROL_FAILED": "A control failed. Stop and investigate the comparison.",
        "NO_MATCH": "The precedent does not fit. Request independent review.",
    }[result["finding"]]
    return {"proposal": proposal, "reason": reason, "authority": "PREVIEW_ONLY"}


READS = {"service.compare": compare, "equity.report": equity_report,
         "privacy.review": privacy_review, "appeal.review": challenge,
         "appeal.propose": propose, "challenge.replay": replay}


def invoke(operation, case="station"):
    if type(operation) is not str or operation not in READS:
        raise ValueError("unknown operation")
    if type(case) is not str or case not in CASES:
        raise ValueError("unknown exercise")
    return READS[operation](case)
