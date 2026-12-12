# Civic SafeLab

**Who owes the second response?** A visitor at a fictional station cannot call for help.
The medical service meets its duty. The fire service acknowledges 40 obligations but
leaves 10 unserved. Its average wait looks better because only answered cases appear
in the mean. Can you overturn the recommendation?

[Get the offline exercise](https://github.com/thepianistdirector/civic-safelab/blob/071eee9472f2a6b16b493f9ba70de908f43f267d/docs/second-response.html) · [Service charter](docs/service-charter.md) · [Review the roadmap](ROADMAP.md) · [Tanduna](https://tanduna.com/projects/civic-safelab)

## Try the proposed service review

Use GitHub's download button for the HTML file above. Open it locally. Choose **Market**,
where even the 90th-percentile wait improves. Find the two missing obligations, preview a
privacy objection and undo the decision. Select **Missing evidence** to see why the
advisor defers. The examples are fictional. The advisor uses local rules.

The runnable service code is in [draft #29](https://github.com/thepianistdirector/civic-safelab/pull/29)
and its prerequisite drafts. On [that revision](https://github.com/thepianistdirector/civic-safelab/tree/071eee9472f2a6b16b493f9ba70de908f43f267d)
with Python 3.12, try the same challenge offline.

```bash
python3 -m civic_review challenge.replay --case market
python3 -m civic_review privacy.review
python3 -m civic_review appeal.propose --case incomplete
```

Expect two unmet obligations, an indeterminate answer after stricter grouping and a
DEFER proposal. **First contribution** · Give the [six proposed rehearsals](tanduna/QUESTS.md)
a second reading. Try to construct a fictional case in which the other service
also fails. Both gaps still support the appeal.

From the linked service draft, run the control tests. One changes the station
medical wait distribution while keeping its mean and 90th percentile the same.
The control group should be unchanged. Check that the altered bins stop advice
with `CONTROL_FAILED`, even when both plans change.

```bash
python3 -m unittest discover -s tests -p test_replay.py -k test_actual_control -v
```

Keep private records and real cases out of the exercise.

By 2036, the goal is equal access to prompt, qualified help nationwide for people who
cannot call, with enforceable privacy rights. This lab rehearses agreements using
synthetic aggregates. It makes no real-world performance or deployment claim.

## What runs on main at `12ed7b0f`

The event contract accepts an explicit `UNKNOWN` with a reason and refuses an
unexplained answer. The full comparison and service review are outside that baseline.

From the repository root with Python 3.12, run these offline checks. No installation or downloads are needed.

```bash
python3 -m unittest discover -s tests -p test_event_contract.py -v
python3 tools/validate_plan.py
python3 tools/validate_quests.py
```

Expect four event tests and two successful validators. The tests check six valid examples and 18 expected refusals. Inspect the exact [examples](docs/benchmarks/plaza-event-examples-v0.1.json) alongside the [rules](docs/benchmarks/plaza-event-contract-v0.1.md).

| Fixture | Reviewer decision |
| --- | --- |
| `valid-unknown-abstention-candidate` | Keep the fictional region and ticks 910 through 929. The channels disagree, so record `UNKNOWN`, `CONFLICTING_MODALITIES` and a review flag. |
| `invalid-unknown-without-reason` | Reject the record. A missing reason prevents review. |
| `invalid-truth-leak-in-candidate` | Reject the record before use. The answer key belongs only to the evaluator. |

**Why aggregation matters.** Imagine a rule that keeps only “10–19”. Counts of 12 and 18 would look identical. Both meet “at least 10”. Whether either meets “at least 15” is unknowable from the bucket alone. These are teaching numbers. They set no experiment threshold. A range like this expresses information loss, not sampling uncertainty.

## Try the separate aggregate exercise

The [reviewer demo](https://github.com/thepianistdirector/civic-safelab/blob/7bd7b4129327476bfad67cc3fa62ec779ae0b5d4/docs/aggregate-review.md) is available in [draft #22](https://github.com/thepianistdirector/civic-safelab/pull/22), built on [the proposed rulebook](https://github.com/thepianistdirector/civic-safelab/pull/21). These commands require the linked draft checkout. They are absent from the audited main revision. From the draft root, run `python3 tools/review_counts.py` for a text decision or `python3 tools/review_counts.py --html > review.html` for an offline report.

Four invented counts become two pairs of buckets. The mean could be anywhere from 15 to 24. “At least 20” returns **INSUFFICIENT EVIDENCE**. The example uses no simulator or external data.

## Review the privacy contract

Review [CS-002](https://tanduna.com/projects/civic-safelab/quests/tsk_f03ed403671c6b057d0acd89a699d098). Check current claims and open PRs first. Compare a valid declaration with the nested truth-label refusal in [the proposed fixtures](https://github.com/thepianistdirector/civic-safelab/blob/5dd1b4c46f1d34d3aa04346e9724bdcbc4175fff/docs/privacy/privacy-policy-examples-v0.1.json). Look for a missing negative case and write a failing test before proposing a change. A refusal should explain the violation without echoing the value. Follow the [contributor guide](CONTRIBUTING.md) and [project contract](AGENTS.md).

## What counts as evidence

Only self-contained synthetic development fixtures belong here. No real sensors, media, locations, identity, tracking, policing or deployment. Keep sealed sets and evaluators independent. Report missing evidence, failed runs and uncertainty alongside successes. An unset limit blocks the affected experiment.

| Programme wave | Outcome | State on the audited main revision |
| --- | --- | --- |
| 0 | Architecture and research-programme foundation | `DONE` |
| 1 | Event and privacy contracts, deterministic scene | CS-001 merged |
| 2–8 | Paired comparison through independent reproduction | Planned |

[Architecture](ARCHITECTURE.md) · [Experiments](EXPERIMENTS.md) · [Sources](SOURCES.md) · [Task contracts](TASKS.md) · [Task graph](plan/tasks.json) · [Status](STATUS.md) · [Progress](PROGRESS.md)

Maintained by Lucas Santana · [AGPL-3.0-only](LICENSE)
