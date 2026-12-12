# Civic Safelab — Agent & Contributor Contract

This file defines the repository-local mission, owner directives, and operating rules for coding agents and contributors in `civic-safelab`.

## Vision and owner directives (recorded 2026-12-08)

- **12-month north star (ambitious, concrete):** By December 2027, make Civic Safelab the open-source standard proving ground for zero-surveillance public-space hazard sensing (full Waves 1–8 suite): a single-command local research platform where privacy researchers, responsible sensing engineers, and safety auditors benchmark any sensing policy across rich, 100% self-contained synthetic public spaces, hammer it with automated reconstruction and cross-event linkability adversaries, search the privacy–utility Pareto frontier with bounded hypothesis agents, inspect every miss, false alarm, and abstention in an accessible local synthetic replay workbench, and export tamper-evident Privacy–Utility Evidence Bundles anyone can replicate from scratch. (`owner: 2026-12-08-civic-safelab-civic-safelab-north-star-52285f, 2026-12-08-civic-safelab-civic-safelab-ambition-directi-1d635f`)
- **What this changes for users:** Ends the false choice between invasive mass surveillance and zero automated emergency sensing by giving researchers and auditors hard, reproducible, zero-data proof of how little information is needed to detect physical hazards—and exposing surveillance bloat before a single real sensor is bought or deployed.
- **Initial users and contributors:** Privacy researchers, responsible sensing engineers, and independent safety auditors measuring privacy–utility tradeoffs without touching real data. (`owner: 2026-12-08-civic-safelab-civic-safelab-audience-158f79`)
- **First release (`v0.1`, Q1) proof:** One end-to-end reproducible fictional-plaza experiment comparing three policies (controlled synthetic raw baseline, coarse non-identifying features, and event-only fusion) across event utility and retention/leakage metrics (Waves 1–3). (`owner: 2026-12-08-civic-safelab-civic-safelab-first-release-4e1a50`)
- **Explicit out-of-scope:** No external datasets or third-party benchmarks—100% self-contained synthetic scenarios and minimal (standard-library-first) dependencies. (`owner: 2026-12-08-civic-safelab-civic-safelab-out-of-scope-4be3c1`)

## Non-negotiable structural boundaries

1. **Simulation-only:** All worlds, actors, sensors, and events live in fictional local coordinates. Never add real camera/microphone adapters, media ingestion, URLs/streams, or geographic coordinates.
2. **Truth isolation:** Detectors and candidate policies receive `SensorObservation` bundles only—never `WorldTruth`, actor handles, scenario labels, or confirmation partitions.
3. **Aggregate events only:** Outputs describe physical event episodes (`EventCandidate`) or `UNKNOWN`/abstention over bounded fictional space-time regions. Never add identity, biometrics, watchlists, persistent tracklets, intent/suspicion scoring, policing recommendations, or dispatch logic.
4. **Honest claims & preserved failures:** Follow claim classes in [EXPERIMENTS.md](EXPERIMENTS.md). Unresolved numeric thresholds stay `UNSET` rather than being silently invented. Failed and negative runs are preserved as evidence.

## Repository map

- [README.md](README.md) — mission, 12-month vision, status, how to run, how to contribute.
- [ROADMAP.md](ROADMAP.md) — 12-month ambitious vision, quarterly Q1–Q4 shipping plan, Waves 0–8 milestones and gates.
- [ARCHITECTURE.md](ARCHITECTURE.md) — epistemic layers, contracts, privacy property system.
- [EXPERIMENTS.md](EXPERIMENTS.md) — pre-registration, partitions, metrics, claim classes.
- [TASKS.md](TASKS.md) & [plan/tasks.json](plan/tasks.json) — 27 synchronized task contracts (authority: [STATUS.md](STATUS.md)).
- [tanduna/quests.json](tanduna/quests.json) — contributor-ready Tanduna quests laddering into the 12-month roadmap.
- [PROGRESS.md](PROGRESS.md) — live session progress and active queue.
- [BLOCKERS.md](BLOCKERS.md) — decisions or external actions requiring owner input.

## Checks and execution rules

Run lightweight repository validators:

```bash
python3 tools/validate_plan.py
python3 tools/validate_quests.py
```

Once `tests/` is populated (starting in Wave 1), run unit tests in GitHub Actions CI (`runs-on: ubuntu-latest`, free hosted runners on this public repo; `owner: 2026-12-08-civic-safelab-civic-safelab-ci-runner-c76ce7`) rather than heavy suites on a developer laptop:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p "test_*.py" -v
```

## Workflow and governance

- **One task per branch, worktree, and PR.** Write a failing acceptance test or check before implementing behavior.
- **Keep `STATUS.md`, `TASKS.md`, `plan/tasks.json`, and `tanduna/quests.json` synchronized** whenever task status or scope changes, and verify with both validators.
- **Protected invariants:** Do not modify `LICENSE` text (`AGPL-3.0-only`), weaken privacy/schema guards to go green, or invent unreviewed thresholds.
- **Cross-family review:** Every PR requires green CI and cross-family approval bound to the pushed head SHA before merge.
- **Spend & external actions:** Zero spend, no paid APIs, no external datasets, and no public posts or claims without explicit owner approval.
- **Language:** Code, docs, issues, and commit messages are written in English.

### Before any audit

Use the trusted default checkout and the [review preflight](.github/review-bound.md).
Do not launch an audit until `tools/review_bound.py preflight` confirms the active
default-branch comment reader, a real status for this head and description,
a successful owner probe, supported independent models, current CI and a new
private receipt path. Only verified original owner comments can supply evidence.
Dispatch is probe-only. Stop on missing evidence or conflicting task rules.
Run `verify` again immediately before integration. Preserve every historical verdict.
