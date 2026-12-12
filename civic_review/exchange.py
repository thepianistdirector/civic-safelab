"""Private local review files and a deliberately smaller, portable exchange."""
import json
import os
from pathlib import Path
import sys
import tempfile

from .arguments import Once, Parser
from .analysis import equity_report, privacy_review
from .appeals import CHANGES, LIMIT, challenge, current, decide, new, preview, suggest
from .ledger import CASES, digest, subject
from .precedent import missing_reason, replay

SECTIONS = ("appeal", "equity", "privacy")
MAX_BYTES = 4096


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def decode(data):
    if len(data) > MAX_BYTES:
        raise ValueError("too large")
    return json.loads(data.decode("utf-8"), object_pairs_hook=_unique)


def encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, indent=2) + "\n"


def _save(folder, docket):
    """Make each revision visible in one step, never replace another writer's file."""
    target = folder / f"{len(docket['history']):03d}.json"
    with tempfile.NamedTemporaryFile(dir=folder, mode="w", encoding="utf-8") as temp:
        temp.write(encode(docket))
        temp.flush()
        os.fsync(temp.fileno())
        os.link(temp.name, target)


def read(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("invalid directory")
    files = sorted(folder.glob("[0-9][0-9][0-9].json"))
    if not 1 <= len(files) <= LIMIT + 1:
        raise ValueError("invalid revision count")
    previous = None
    for i, path in enumerate(files):
        if path.name != f"{i:03d}.json" or path.is_symlink() or not path.is_file():
            raise ValueError("invalid snapshot")
        with path.open("rb") as stream:
            docket = decode(stream.read(MAX_BYTES + 1))
        current(docket)
        if len(docket["history"]) != i:
            raise ValueError("wrong revision")
        if previous is not None and {**docket, "history": docket["history"][:-1]} != previous:
            raise ValueError("broken history")
        previous = docket
    return previous


def _section(docket, section):
    case = docket["case"]
    if section == "privacy":
        strict = privacy_review(case)["policies"][1]
        return {"question": "Does A reach a mean of 20 minutes in the reference group?",
                "rounding_bounds_minutes": strict["bounds"], "decision": strict["decision"],
                "sampling_interval": "NOT ESTIMATED"}
    if section == "appeal":
        info = challenge(case)["evidence"]
        return {k: info[k] for k in ("gap", "needed", "other_obligation", "unmet_range")}
    if section == "equity":
        rows = equity_report(case)["comparisons"]
        b = next(r for r in rows if r["plan"] == "B"
                 and (r["district"], r["service"], r["call"]) == subject(case))
        return {k: b[k] for k in ("unserved_range", "reference_unserved_range",
                                  "unserved_change_range", "needed", "untimed", "unknown",
                                  "false_referrals_change", "harms_change")}
    raise ValueError("unknown selection")


def package(docket, section):
    """Export an allowed excerpt and one editable return proposal, never a docket."""
    state = current(docket)
    evidence = _section(docket, section)
    base = digest(docket)
    result = replay(docket["case"])
    if result["finding"] == "CONTROL_FAILED":
        proposal = None
        note = "A control failed. Stop and investigate the comparison. This export is read-only."
    elif result["finding"] == "INSUFFICIENT_EVIDENCE" and result["proposed_change"] is None:
        proposal = None
        reason = ("Insufficient evidence for an edit." if section == "privacy"
                  else missing_reason(result["target"]))
        note = reason + " This export is read-only."
    elif len(docket["history"]) >= LIMIT - 1:
        proposal = None
        note = "This export is read-only. Check local recovery capacity before continuing."
    else:
        if section == "privacy":
            proposal = (None if state["disposition"] == "PRIVACY_REVIEW"
                        else suggest(docket, "PRIVACY"))
        else:
            proposal = suggest(docket)
        if proposal is None:
            proposal = {"version": 1, "base": base, "change": None}
            note = "No suggested edit. A null change is an inactive template for a human alternative."
        else:
            note = "Suggested review only. A manual alternative requires its own preview."
    group = subject(docket["case"])
    report = {"version": 1, "scope": "fictional service exercise", "section": section,
              "subject": list(group),
              "claim": "MODEL ASSUMPTION", "base": base, "evidence": evidence,
              "current_disposition": state["disposition"], "advice": note}
    plan = "Plan A" if section == "privacy" else "Plan B compared with A"
    focus = plan + " · " + " / ".join(group)
    lines = ["# Second service review", "", "Fictional aggregates only. MODEL ASSUMPTION.",
             "", focus, "", *[f"- {k.replace('_', ' ')} — {v}" for k, v in evidence.items()],
             "", "Current disposition · " + state["disposition"], note,
             ""]
    if proposal is not None:
        lines += ["Edit only `change` in proposal.json. Return that file for human review.",
                  "UPHOLD requests accountability. DEFER requests more evidence. "
                  "PRIVACY requests a disclosure review. No choice changes the ledger.", ""]
    lines += [f"Report digest `{digest(report)}`", ""]
    return {"REVIEW.md": "\n".join(lines), "report.json": encode(report),
            "proposal.json": encode(proposal)}


def run(args):
    folder = args.folder
    if args.action == "start":
        docket = new(args.case or "station")
        folder.mkdir(mode=0o700)
        _save(folder, docket)
    else:
        docket = read(folder)
    if args.action == "propose":
        return suggest(docket, args.change)
    if args.action == "export":
        section = args.section or "appeal"
        files = package(docket, section)
        args.destination.mkdir(mode=0o700)
        for name, content in files.items():
            with (args.destination / name).open("x", encoding="utf-8", newline="\n") as f:
                f.write(content)
        return {"section": section, "files": list(files)}
    if args.action in ("apply", "preview"):
        proposal = decode(sys.stdin.buffer.read(MAX_BYTES + 1))
        if args.action == "preview":
            return preview(docket, proposal)
        docket = decide(docket, proposal, confirm=args.confirm)
        _save(folder, docket)
    return {"current": current(docket), "revision": len(docket["history"]),
            "base": digest(docket)}


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("start", "show", "propose", "preview", "apply", "export"):
        cmd = sub.add_parser(action, allow_abbrev=False)
        cmd.add_argument("folder", type=Path)
        if action == "start":
            cmd.add_argument("--case", choices=CASES, action=Once)
        if action == "propose":
            cmd.add_argument("change", choices=[*CHANGES, "RESTORE"])
        if action == "export":
            cmd.add_argument("destination", type=Path)
            cmd.add_argument("--section", choices=SECTIONS, action=Once)
        if action == "apply":
            cmd.add_argument("--confirm", required=True, action=Once)
    try:
        print(encode(run(parser.parse_args())), end="")
    except (ValueError, OSError, RecursionError) as error:
        reason = ("stale proposal, prepare a fresh diff" if str(error) == "stale proposal"
                  else "check the selection, folder, proposal and revision")
        parser.exit(2, f"REFUSED. {reason}.\n")


if __name__ == "__main__":
    main()
