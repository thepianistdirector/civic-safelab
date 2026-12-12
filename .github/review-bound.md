# Bind review evidence to an open pull request

Use the trusted `main` checkout after independent installation. Policy PR #31
cannot authorize itself. The owner must authenticate the original private
reports, authorship, effort and independence first. A hash identifies evidence.
It cannot establish that a model ran, resolve a dispute or waive CI, Gauntlet,
task requirements or independent integration gates.

## Before spending or requesting a review

Stop if a model is unavailable, the task contract conflicts, or any step fails.
Use an open, unlocked, same-repository PR with green CI. Its description must
contain one line each for `Built-by: gpt-6.3-astra` and `Built-by-effort: high`,
substituting the verified author and effort. Preserve historical identities
literally. Never relabel a prior author. Missing declarations, generic names,
unregistered aliases, old identities and medium-specific models are ineligible
for new plans. Use `high` or `xhigh` only when documented.

From the deployed checkout, set `PR` to the number and `PRIVATE` to an existing
private directory outside the repository. For an Astra author, for example,

```bash
python3 -I tools/review_bound.py plan "$PR" gpt-6.3-astra@high claude-opus-5-5@high gemini-4-neon@high > "$PRIVATE/plan.json"
```

The plan binds the PR number, GitHub author ID, exact description digest, head,
target branch and tip, merge base, policy SHA and successful CI run. It names two
independent reviewer families distinct from the author. Omitted effort defaults
to `high`. The fingerprint covers the sorted compact JSON of the plan record.

The owner sends only `review-bound-probe` through repository dispatch, with
the plan file's JSON object as `client_payload`. This validates the plan without
writing a status. With the successful probe run ID, run

```bash
python3 -I tools/review_bound.py preflight "$PRIVATE/plan.json" "$PROBE_RUN" "$PRIVATE/new-receipt.json"
```

Preflight checks owner access, deployed file contents, the active workflow and
a real GitHub Actions status and job on the current policy. A matching failure
for missing independent approvals can establish readiness for review. A skipped
job, startup failure, unrelated producer or missing status cannot. The owner can
trigger a fresh read with a normal PR conversation comment. The receipt is
created exclusively. Keep it private. Restart after any binding changes.

## What the trusted reader checks

The [workflow](workflows/review-bound.yml) uses PR conversation comments
(`issue_comment`) and completion of CI or the [edit notification](workflows/review-metadata.yml)
as wake-ups. The notification has no permissions or checkout. The reader checks
out only trusted files at the event's default-branch SHA, checks the current
policy and reads fresh GitHub data. It never runs PR code, downloads artifacts
or executes evidence. Its only write is one definitive `review-bound` commit
status for the current head. Dispatch cannot submit a verdict.

Only original, unedited PR comments by the repository owner qualify. Begin each
with `<!-- review-bound v1 -->` followed by one fenced `json` object. Use stable
finding IDs and opaque full lowercase SHA-256 digests. Keep reports, account
details, session links and credentials private.

- Bind the exact `author_model`, `author_effort`, `head_sha`, `base_sha` (merge
  base), `target_sha` (live target tip) and `pr_body_sha256` (the complete
  untrimmed UTF-8 description). Use full 40-character commit IDs.
- Each ordinary vote needs `round` 1, 2 or 3, `reviewer_model`, `effort`,
  `verdict` of `APPROVE`, empty `findings` and a distinct `evidence_sha256`.
  Two independent families must match the plan. A later objection withdraws
  the affected vote even without valid effort. Ambiguous evidence can invalidate
  both votes. Supplementary reviews grant no vote.

### When evidence changes

Keep all owner records intact, including objections. Editing or deleting a
marked owner comment, including removing its marker, records a failure for
that PR and head even when CI is unavailable. Later evaluations and the
pre-integration check read the entire commit status history. This failure
blocks reuse of the head, including when a newer run reports success.
An unavailable or incomplete history blocks verification.

If the target moves, stop and rebuild the plan. A historical disposition on the
same head still requires the exact pinned evidence and original order. Never
delete a stale disposition to retry it. On a subsequent head, only fresh
independent votes recorded after the last superseded disposition can qualify
through ordinary review. All normal review and spending limits still apply.

## Pinned historical records

Only the [sealed list](grouped-reviews.json) can select the exceptional route.
An empty archive authorizes nothing. The PR must be owner-authored with the
exact Astra declaration. Every referenced comment must belong to this PR.
Preserve the original order, author, round, reviewed head, merge base, body
digest, reviewer, effort, verdict and findings. Use the source hash for the
corresponding provider and round as `review_id`. Never replace an objection
with a summary. Interruptions between results and later records invalidate
the sequence.

For an unchanged candidate, record Opus 5.5 `APPROVE` then Astra 6.3 `CLEAR`,
both with empty findings and the pinned `evidence_sha256`. The final owner
record uses `kind` of `grouped_review`, `verdict` of `RECORDED` and numeric
comment IDs `technical` and `supplementary`.

Both final record types require the current binding above, `round` 3, `repo`,
`pull_number`, `mode` of `neon-quota-outage`, the pinned `evidence_sha256` and
`quota_evidence_sha256`. Omit `reviewer_model`. A disposition is never a vote.

Corrected candidates also require authenticated SHA-256 digests of the exact
UTF-8 description from each review, pinned by PR number, round and reviewed
commit in the trusted reader. The supplied archive has no such body digests.
This route stays blocked while those pins are missing. Matching reviewer
comments, report hashes and the current description cannot supply them.

For a corrected candidate, use `kind` of `builder_correction` and `verdict` of
`BUILDER_FIXED`. Supply all of the following.

1. Three ordered `rounds`, each with `round`, `head_sha`, `base_sha`, `technical`
   and `supplementary`. The six original records must match the reviewed lineage,
   provider receipts and actual outcomes. The final technical approval must be
   on the reviewed parent. Unverified results are ineligible.
2. One entry in `fixes` per finding ID with `id`, `finding`, `correction`, regression
   command in `test`, and distinct observed `before` and `after` results.
   Also provide top-level `before` and `after` objects with `sha`, `outcome` and
   distinct `evidence` hashes for FAIL on the reviewed parent and PASS on the fix.
3. The sole `reviewed_parent`, a `checks` summary and `check_run_id` containing the
   GitHub Actions **workflow run ID** for this repository's successful PR CI
   on the exact corrected head and live base. A different parent or run blocks it.

## Immediately before integration

Use the original plan and the successful comment or workflow notification run ID.

```bash
python3 -I tools/review_bound.py verify "$PRIVATE/plan.json" "$STATUS_RUN"
```

This rechecks current evidence and provenance. A previous green status can
outlive a target change. Recheck every other required gate separately.

The [offline tests](../tests/test_review_comments.py) contain synthetic records
only. This Python adaptation of the [pinned Build Commons contract](https://github.com/thepianistdirector/build-commons/tree/83ac4e327a241276479d77bacda5b25272d54f85)
retains the owner probe, exact body bytes, explicit target binding and separate
regression receipts. No external code is loaded at runtime.
