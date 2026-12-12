"""Shared read operations. Callers can choose an exercise, never supply records."""
from .analysis import equity_report, privacy_review
from .appeals import challenge
from .ledger import compare

READS = {"service.compare": compare, "equity.report": equity_report,
         "privacy.review": privacy_review, "appeal.review": challenge}
CASES = ("station", "incomplete")


def invoke(operation, case="station"):
    if type(operation) is not str or operation not in READS:
        raise ValueError("unknown operation")
    if type(case) is not str or case not in CASES:
        raise ValueError("unknown exercise")
    return READS[operation](case)
