# Contest the missing service

Run `python3 -m civic_review appeal.review`. Repeat with `--case incomplete`.
An intentionally flawed advisor compares A and B by the mean wait for answered cases.
The local critique asks what happened to every obligation. Both are deterministic rules.
They require no model, provider account, Internet connection or payment.

A resident can object to ten unassigned obligations even if the other service met its duty.
A panel can uphold the objection, seek more evidence, or open a privacy review.
No outcome chooses a service plan. A remedy changes the fictional service agreement under
review. It cannot rewrite the input ledger or make the original unserved count disappear.

## Rehearse a human correction

From the repository root, run this Python example to inspect the diff before accepting.

```python
from civic_review.appeals import current, decide, new, preview, suggest

docket = new()
advice = suggest(docket)
view = preview(docket, advice)
print(view)
# Stop here until you have checked the action, base, changes and undo destination.
reviewed = decide(docket, advice, confirm=view["confirmation"])
print(current(reviewed))
undo = suggest(reviewed, "RESTORE")
recovery = preview(reviewed, undo)
print(recovery)
# Confirm only after checking this separate preview.
recovered = decide(reviewed, undo, confirm=recovery["confirmation"])
assert current(recovered) == current(docket)
assert len(recovered["history"]) == 2
```

The incomplete fixture leads the advisor to abstain and ask for missing outcomes.
A reviewer can independently propose PRIVACY or update the document format with
TEXT_ONLY. Recreate any stale proposal against the current revision and review again.
RESTORE undoes the last active edit. It appends a record so earlier proposals remain
stale even if the display looks identical. The exercise allows 64 recorded actions.
The final slot is reserved for a single RESTORE. Check remaining capacity and the
next undo destination before confirming. At the cap the docket is read-only.
Start a separate docket to continue. The advisor returns None when no further
edit is recommended or the recovery reserve has been reached.
Keep prior versions when starting a new review. This local history is not a signature,
authorization service or proof of who supplied a change.
