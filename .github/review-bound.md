# Review evidence for a specific change

Only the repository owner can attest to a review. The consumer reads the GitHub
`repository_dispatch` event on the default branch. The owner must check the original
private records, author identity, effort, independence and applicable task rules
before submitting evidence. The consumer verifies the attestation and live GitHub
metadata. It cannot independently prove a model ran or resolve a disputed finding.

The workflow becomes available only after independent integration on the default
branch. It cannot authorize its own installation. It reads the trusted family map,
ignores PR descriptions and runs no candidate code. Ordinary CI, task restrictions,
Gauntlet and required reviews remain separate gates.

## Before starting a review

Use a clean, trusted default checkout with Python 3.12 and an already authorized
GitHub CLI. Keep files outside the repository. The model order is the exact author
followed by the two independent reviewers. For example, for a confirmed Astra author
and High effort, prepare a plan with the following command.

```bash
python3 -I tools/review_bound.py plan "$PR" gpt-6.3-astra claude-opus-5-5 gemini-4-neon > "$PRIVATE/plan.json"
```

The plan binds the PR number, GitHub author ID, target branch, base tip, merge base,
head, default policy revision and successful CI run. Preserve historical author IDs
including `gpt-6.2-astra`. Never substitute a newer model or a generic agent name.
The old Astra identity cannot act as a current reviewer. The minimum effort is
`high`. An explicit `xhigh` requires supporting evidence. Medium is ineligible.

The owner sends event type `review-bound-probe` with the plan file's JSON object
as `client_payload` through GitHub's repository dispatch endpoint. This validates
the plan without posting a status. Use its successful run ID below.

```bash
python3 -I tools/review_bound.py preflight "$PRIVATE/plan.json" "$PROBE_RUN" "$PRIVATE/new-receipt.json"
```

A failed check, inactive workflow, unavailable model, unsupported task contract or
unwritable receipt path stops the review. Never launch a review on a stale plan.
The preflight creates a private receipt exclusively and refuses to replace one.

## Bind the evidence

Keep the original plan and fingerprint. The fingerprint is SHA-256 over the sorted,
compact JSON encoding of the plan's `record` before adding evidence. For submission
the owner extends a copy of that record and dispatches event type `review-bound`.
Use the exact field shapes in [the consumer tests](../tests/test_review_bound.py).
Those fixtures are fictional and cannot supply evidence.

- Choose `APPROVAL` for ordinary independent review. Supply two ordered `approvals`
  matching the reviewers, with exact model, effort, `APPROVE`, head, base, mergeBase
  and a distinct full SHA-256 evidence digest per review.
- For a final correction after three rounds choose `BUILDER_FIXED`. Keep both
  independent current approvals. Include all three ordered `rounds` with the actual
  reviewed head, base and merge base, Opus verdict, supplementary Astra outcome,
  effort, distinct evidence digests and findings. Preserve adverse outcomes.
  Unverified or incomplete evidence blocks the submission.
- The `correction` binds the third reviewed revision and its corrected descendant.
  Include the finding IDs addressed, change, regression command and distinct
  `before` and `after` receipts showing FAIL on the reviewed SHA and PASS on the
  corrected SHA. The consumer never executes a receipt's command. The author
  cannot approve a correction. A supplementary finding or clearance grants no vote.

Use only opaque evidence digests, finding IDs and short non-sensitive descriptions.
Never include private reports, credentials or session links. Do not dispatch
anything when the evidence cannot be authenticated. A workflow run is distinct
from a native pull request review.

## Immediately before integration

Use the original plan file and the successful submission run ID.

```bash
python3 -I tools/review_bound.py verify "$PRIVATE/plan.json" "$SUBMISSION_RUN"
```

Require a successful owner run and matching `review-bound` status on the exact
head. A status alone can outlive its base. Recheck the live binding and all other
gates. A moved target, another CI run or changed policy invalidates the plan.
