"""Shared read operations. Callers can choose an exercise, never supply records."""
from .analysis import equity_report, privacy_review
from .appeals import challenge, new, suggest
from .ledger import compare


def propose(case="station"):
    """Return advice for the opening revision only. No access to local files."""
    proposal = suggest(new(case))
    reason = ("The unanswered second obligation invalidates an answered-only comparison."
              if proposal["change"] == "UPHOLD" else
              "Some outcomes are unknown. Request evidence before a decision.")
    return {"proposal": proposal, "reason": reason, "authority": "PREVIEW_ONLY"}


READS = {"service.compare": compare, "equity.report": equity_report,
         "privacy.review": privacy_review, "appeal.review": challenge,
         "appeal.propose": propose}
CASES = ("station", "incomplete")


def invoke(operation, case="station"):
    if type(operation) is not str or operation not in READS:
        raise ValueError("unknown operation")
    if type(case) is not str or case not in CASES:
        raise ValueError("unknown exercise")
    return READS[operation](case)
