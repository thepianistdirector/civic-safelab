# Civic SafeLab

**When does a privacy rule leave too little evidence to decide?** A civic reviewer should be able to show which facts survived aggregation, which disappeared and why a conclusion must wait.

Today you can check one such decision offline. A made-up plaza has two conflicting signals. The event contract accepts an explicit `UNKNOWN` with a reason and refuses an unexplained answer. A full three-policy comparison is a [target](ROADMAP.md). No simulator, field evidence or privacy guarantee is available on the audited baseline.

[Try the fixtures](docs/benchmarks/plaza-event-examples-v0.1.json) · [Find a quest](tanduna/QUESTS.md) · [Tanduna](https://tanduna.com/projects/civic-safelab) · [Current evidence](STATUS.md)

## Reproduce the decision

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

## Make a first contribution

Review [CS-002](https://tanduna.com/projects/civic-safelab/quests/tsk_f03ed403671c6b057d0acd89a699d098). Check current claims and open PRs first. Compare a valid declaration with the nested truth-label refusal in [the proposed fixtures](https://github.com/thepianistdirector/civic-safelab/blob/5dd1b4c46f1d34d3aa04346e9724bdcbc4175fff/docs/privacy/privacy-policy-examples-v0.1.json). Look for a missing negative case and write a failing test before proposing a change. A refusal should explain the violation without echoing the value. Follow the [contributor guide](CONTRIBUTING.md) and [project contract](AGENTS.md).

## What counts as evidence

Only self-contained synthetic development fixtures belong here. No real sensors, media, locations, identity, tracking, policing or deployment. Keep sealed sets and evaluators independent. Report missing evidence, failed runs and uncertainty alongside successes. An unset limit blocks the affected experiment.

| Programme wave | Outcome | State on the audited main revision |
| --- | --- | --- |
| 0 | Architecture and research-programme foundation | `DONE` |
| 1 | Event and privacy contracts, deterministic scene | CS-001 merged |
| 2–8 | Paired comparison through independent reproduction | Planned |

[Architecture](ARCHITECTURE.md) · [Experiments](EXPERIMENTS.md) · [Sources](SOURCES.md) · [Task contracts](TASKS.md) · [Task graph](plan/tasks.json) · [Progress](PROGRESS.md)

Maintained by Lucas Santana · [AGPL-3.0-only](LICENSE)
