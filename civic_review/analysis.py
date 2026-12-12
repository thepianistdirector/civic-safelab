"""Separate service outcomes, equity and the information lost through coarsening."""
from .ledger import KEYS, UNKNOWN, compare, fixture, measure, validate

QUESTION = 20
WIDTHS = (2, 10)


def released_mean(row, width):
    """Bound the qualified mean after dropping exact minute values and order."""
    if type(width) is not int or width not in WIDTHS:
        raise ValueError("unapproved exercise width")
    stats = measure(row)
    n = stats["timed"]
    low = high = 0
    bounds = None
    answer = "INSUFFICIENT EVIDENCE"
    if stats["mean_minutes"] != UNKNOWN:
        for minute, count in row["waits"]:
            start = minute // width * width
            low += start * count
            high += min(start + width - 1, 1440) * count
        bounds = [low / n, high / n]
        if low >= QUESTION * n:
            answer = "SUPPORTED"
        elif high < QUESTION * n:
            answer = "RULED OUT"
    return {"width_minutes": width, "windows": n, "bounds": bounds, "decision": answer}


def privacy_review(case="station"):
    """privacy.review v1. A hand-checkable question about one fixed reference."""
    data = fixture(case)
    validate(data)
    row = next(r for r in data["plans"]["A"]["groups"]
               if (r["district"], r["service"], r["call"]) == ("STATION", "FIRE", "UNABLE"))
    return {
        "version": 1, "case": case, "claim": "MODEL ASSUMPTION", "plan": "A",
        **{k: row[k] for k in KEYS},
        "question": "Is the mean qualified wait at least 20 minutes?",
        "policies": [released_mean(row, width) for width in WIDTHS],
        "budget": {"input": "synthetic minute histogram", "retained_bins": 0,
                   "exported_bins": 0, "experimental_retention": "UNSET"},
        "sampling_interval": "NOT ESTIMATED",
    }


def _delay(after, before):
    if isinstance(after, str):
        return after
    if before == "UNREACHED":
        return "NEWLY_REACHED"
    return UNKNOWN if isinstance(before, str) else after - before


def unmet_comparison(before, row):
    """Bound the change across all unresolved outcomes in both plans."""
    reference = before["unserved"]
    candidate = row["unserved"]
    confirmed_change = candidate - reference
    return {
        "reference_unknown": before["unknown"],
        "reference_unserved_range": [reference, reference + before["unknown"]],
        "unserved_range": [candidate, candidate + row["unknown"]],
        "unserved_change": confirmed_change,
        "unserved_change_range": [confirmed_change - before["unknown"],
                                  confirmed_change + row["unknown"]],
    }


def equity_report(case="station"):
    """equity.report v1. Compare matched groups against A, with no overall score."""
    report = compare(case)
    plans = report["plans"]

    def key(row):
        return tuple(row[k] for k in KEYS)

    baseline = {key(row): row for row in plans["A"]["groups"]}
    comparisons = []
    for name in ("B", "C"):
        for row in plans[name]["groups"]:
            before = baseline[key(row)]
            change = {k + "_change": row[k] - before[k] for k in
                      ("unassigned", "false_referrals", "harms", "privacy_objections")}
            for metric in ("served_p90", "need_p90"):
                change[metric + "_change"] = _delay(row[metric], before[metric])
            comparisons.append({
                **{k: row[k] for k in KEYS}, "plan": name, "needed": row["needed"],
                **unmet_comparison(before, row),
                "untimed": row["untimed"], "unknown": row["unknown"], **change,
            })
    return {"version": 1, "claim": "MODEL ASSUMPTION", "case": case,
            "reference": "A", "digest": report["digest"], "comparisons": comparisons}
