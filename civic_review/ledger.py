"""Count obligations from fictional histograms. No individual or event joins."""
import hashlib
import json
from itertools import product

DISTRICTS = ("STATION", "MARKET")
SERVICES = ("FIRE", "MEDICAL")
CALLS = ("UNABLE", "ABLE")
PLANS = ("A", "B", "C")
KEYS = ("district", "service", "call")
COUNTS = ("needed", "acknowledged", "unserved", "unassigned", "unknown", "untimed",
          "false_referrals", "privacy_objections", "harms")
GROUPS = tuple(product(DISTRICTS, SERVICES, CALLS))
UNKNOWN = "UNKNOWN"
CASES = ("station", "incomplete", "market")
CONTROL_GROUP = ("STATION", "MEDICAL", "ABLE")


def subject(case):
    if type(case) is not str or case not in CASES:
        raise ValueError("unknown exercise")
    if case == "market":
        return ("MARKET", "MEDICAL", "UNABLE")
    return ("STATION", "FIRE", "UNABLE")


def digest(value):
    wire = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(wire.encode("ascii")).hexdigest()


def _group(plan, group, case):
    # Each group has forty obligations. Both services owe qualified assistance.
    row = dict(zip(KEYS, group))
    row.update(needed=40, acknowledged=40, unserved=0, unassigned=0, unknown=0,
               untimed=0, false_referrals=0, privacy_objections=0, harms=0,
               waits=[[8, 30], [14, 10]])
    if group == subject(case):
        if plan == "A":
            row.update(waits=[[12, 10], [18, 10], [24, 10], [29, 10]])
        elif plan == "B":
            row.update(waits=[[12, 10], [18, 10], [24, 10]], unserved=10,
                       unassigned=10, false_referrals=2, harms=1)
            if case == "incomplete":
                row.update(waits=[[12, 10], [18, 10]], untimed=5, unknown=5)
            if case == "market":
                row.update(waits=[[12, 12], [18, 14], [24, 12]], unserved=2,
                           unassigned=2, false_referrals=1, harms=0)
        else:
            row.update(waits=[[11, 30], [16, 10]], privacy_objections=4)
    return row


def fixture(case="station"):
    subject(case)
    return {"case": case, "plans": {
        p: {"budget": 100, "groups": [_group(p, group, case) for group in GROUPS]}
        for p in PLANS}}


def _shape(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        raise ValueError("undeclared or missing field")


def _integer(n, upper):
    if type(n) is not int or not 0 <= n <= upper:
        raise ValueError("invalid bounded count or time")


def _validate_row(row):
    _shape(row, (*KEYS, *COUNTS, "waits"))
    group = tuple(row[k] for k in KEYS)
    if group not in GROUPS:
        raise ValueError("unknown group")
    n = row["needed"]
    _integer(n, 10_000)
    for k in COUNTS:
        _integer(row[k], n)
    bins = row["waits"]
    if type(bins) is not list or len(bins) > 60:
        raise ValueError("invalid histogram")
    last, timed = -1, 0
    for pair in bins:
        if type(pair) is not list or len(pair) != 2:
            raise ValueError("invalid histogram bin")
        minute, count = pair
        _integer(minute, 1440)
        _integer(count, n)
        if minute <= last or not count:
            raise ValueError("require ordered unique nonempty bins")
        last, timed = minute, timed + count
    if (timed + row["untimed"] + row["unknown"] + row["unserved"] != n
            or row["unassigned"] > row["unserved"]):
        raise ValueError("inconsistent obligation totals")
    return group


def validate(data):
    _shape(data, ("case", "plans"))
    subject(data["case"])
    _shape(data["plans"], PLANS)
    reference = None
    for plan in data["plans"].values():
        _shape(plan, ("budget", "groups"))
        if type(plan["budget"]) is not int or plan["budget"] != 100:
            raise ValueError("unequal or unknown budget")
        rows = plan["groups"]
        if type(rows) is not list or len(rows) != len(GROUPS):
            raise ValueError("missing group")
        needs = {_validate_row(row): row["needed"] for row in rows}
        if len(needs) != len(GROUPS) or (reference is not None and reference != needs):
            raise ValueError("duplicate group or changed denominator")
        reference = needs


def _p90(bins, n):
    cumulative = 0
    for minute, count in bins:
        cumulative += count
        if 10 * cumulative >= 9 * n:
            return minute
    return UNKNOWN


def measure(row):
    _validate_row(row)
    bins = row["waits"]
    n = row["needed"]
    timed = sum(count for _, count in bins)
    qualified = timed + row["untimed"]
    mean = served = need = UNKNOWN
    if not row["untimed"] and not row["unknown"] and timed:
        mean = sum(minute * count for minute, count in bins) / timed
        served = _p90(bins, timed)
        need = _p90(bins, n)
    # Even if every unresolved outcome received help, could 90% have been reached?
    if 10 * (n - row["unserved"]) < 9 * n:
        need = "UNREACHED"
    return {**{k: row[k] for k in (*KEYS, *COUNTS)},
            "timed": timed, "qualified": qualified, "mean_minutes": mean,
            "served_p90": served, "need_p90": need,
            "unserved_share": row["unserved"] / n if n else UNKNOWN,
            "accountability": "UNASSIGNED" if row["unassigned"] else "ASSIGNED"}


def compare(case="station"):
    """service.compare v1. Return counts by obligation, never a count of people."""
    return _compare_fixture(fixture(case))


def _compare_fixture(data):
    validate(data)
    case = data["case"]
    # Bind the fixed public control before reducing bins to summary statistics.
    control_bins = [
        next(row["waits"] for row in data["plans"][name]["groups"]
             if tuple(row[k] for k in KEYS) == CONTROL_GROUP)
        for name in ("A", "B")
    ]
    results = {}
    for name, plan in data["plans"].items():
        groups = [measure(row) for row in plan["groups"]]
        totals = {k: sum(row[k] for row in groups) for k in (*COUNTS, "qualified", "timed")}
        results[name] = {"budget": plan["budget"], "groups": groups, "totals": totals}
    return {"case": case, "digest": digest(data), "plans": results, "version": 1,
            "control_histogram_digest": digest(control_bins),
            "scope": "fictional obligations only", "claim": "MODEL ASSUMPTION",
            "sampling_interval": "NOT ESTIMATED"}


if __name__ == "__main__":
    print(json.dumps(compare(), sort_keys=True, indent=2))
