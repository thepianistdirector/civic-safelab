# Civic Safelab contributor tasks

The three Wave 0 foundation tasks are **DONE**; Wave 1 task `CS-001` is **DONE** and tasks `CS-002`–`CS-024` remain **PLANNED**. [STATUS.md](STATUS.md) is the mutable progress authority; this file and [plan/tasks.json](plan/tasks.json) are synchronized contract views. Update both task descriptions together when scope changes. Tanduna publication/review and task execution are separate operations.

Before an implementation task starts, bind it to an actual repository branch/commit, inspect existing paths and dependencies, identify one primary owner and record the exact verification commands available in that checkout. Proposed directory names below are ownership boundaries to establish, not claims of existing modules. Later outcome packages may need decomposition at their wave gate; do not treat all 24 as one autonomous job.

Protected across every task: evaluator/holdouts outside the task's authority, accepted evidence, unrelated source, credentials, data rights, domain safety rules and resource ceilings. No production deploy, physical system connection, external outreach or paid compute is authorized by a task description. Do not commit, push or publish unless the specific contribution task authorizes it. The maintainer reviews source contributions and scientific claims separately.

Foundation status may move from `READY_FOR_REVIEW` to `DONE` only after root/maintainer review and evidence are recorded in [STATUS.md](STATUS.md). The repository validator accepts both coherent foundation states so that acceptance does not require editing validation code.
## Wave 0 — Architecture and research-programme foundation

## CS-F01 — Establish the architecture contract

- Wave: 0; status: **DONE**; review owner: Lucas/root.
- Dependencies: none.
- Owned scope: `README.md`, `ARCHITECTURE.md`, `EXPERIMENTS.md`, `SOURCES.md`.
- Acceptance: Define a simulation-only architecture that separates evaluator-only world/event truth from detector-readable observations; covers occlusion/noise/bias/fidelity gaps, temporal/geometric contracts, generator reproducibility, evaluator leakage protection, observable privacy properties/threats, aggregate event metrics without individual scoring, versioned provenance/negative results, trust boundaries, local-first modules, recovery/resource control and gated scaling.
- Evidence candidate: the named documents contain explicit contracts, failure modes, nonclaims and primary-source limits; no simulator, dependency or external system is represented as implemented.
- Prohibitions: no real sensor/media ingestion, identity/person tracking, targeting, policing/dispatch advice, privacy guarantee or synthetic-to-real deployment claim.

## CS-F02 — Establish the outcome/dependency roadmap

- Wave: 0; status: **DONE**; review owner: Lucas/root.
- Dependencies: CS-F01.
- Owned scope: `ROADMAP.md`, `TASKS.md`, `plan/tasks.json`.
- Acceptance: Add Wave 0 without renumbering or weakening original Waves 1–8; retain all original task IDs, acceptance statements, scientific gates and dependencies except the permitted `CS-001 -> CS-F03` entry gate; define critical/near-critical dependencies, resource decisions, cut order, stop/replan outcomes and evidence-triggered scaling.
- Evidence candidate: the machine-readable graph has 27 unique tasks, the foundation chain is acyclic, every dependency resolves and the original 24 tasks remain `PLANNED` in Waves 1–8.
- Prohibitions: no invented delivery date, capacity, rights, review availability or numeric research threshold.

## CS-F03 — Establish the executable next-work packet and repository-plan validation

- Wave: 0; status: **DONE**; review owner: Lucas/root.
- Dependencies: CS-F02.
- Owned scope: `TASKS.md`, `ROADMAP.md`, `STATUS.md`, `plan/tasks.json`, `tools/validate_plan.py`.
- Acceptance: Make `CS-001` the next eligible build packet after foundation acceptance; specify exact outputs, evidence, authority and stop conditions without guessing rights or thresholds; provide a standard-library check for plan parsing, task IDs/statuses/waves, dependency existence/order/cycles and required document navigation.
- Evidence candidate: `python3 tools/validate_plan.py` exits zero on the foundation candidate and reports the task/wave counts; a deliberately invalid in-memory graph is rejected by the validator self-check.
- Prohibitions: validation is not simulation, scientific evaluation, root acceptance, commit/push/publication or deployment authority.

## Next eligible build packet after Wave 0 acceptance

`CS-001` owns `docs/benchmarks/plaza-event-contract-v0.1.md`. It may add a documented machine-readable schema and wholly synthetic examples under `docs/benchmarks/`, without dependencies. Required sections are scope/non-goals; event episode records; observable physical criteria; benign confounders and no-event exposure; `UNKNOWN`/abstention; overlap and matching rules; base-rate assumptions; error-cost categories; invalid cases; evaluator-only fields; and unresolved decisions. Thresholds require a stated source or modeling rationale and maintainer review. If the rationale is unavailable, mark the value `UNSET`, stop before experiment execution and report the decision needed. Acceptance evidence is document review plus `python3 tools/validate_plan.py`; no simulator or detector run is claimed.

## CS-001 — Define emergencies and benign confounders

- Wave: 1; status: **DONE**; owner: director (gemini-4-neon).
- Dependencies: CS-F03.
- Owned scope: `docs/benchmarks/`.
- Acceptance: Specify observable event labels, base-rate assumptions, no-event scenes and an unknown/abstain class; exclude intent and identity labels.
- Verification: `python3 tools/validate_plan.py` and `PYTHONPATH=src python3 -m unittest discover -s tests -p "test_*.py" -v` pass on `docs/benchmarks/plaza-event-contract-v0.1.md`, `docs/benchmarks/plaza-event-contract-v0.1.schema.json`, `docs/benchmarks/plaza-event-examples-v0.1.json`, and `tests/test_event_contract.py` (including 10 invalid negative cases covering all 8 invalid categories).
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-002 — Write the privacy threat model

- Wave: 1; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-001.
- Owned scope: `docs/privacy/`.
- Acceptance: Define allowed features, retention limits, evaluator-only truth and reconstruction/linkability adversaries.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-003 — Build a synthetic scenario skeleton

- Wave: 1; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-001, CS-002.
- Owned scope: `src/`, `tests/`, `scenarios/`.
- Acceptance: Reject real media and identity fields; a tiny deterministic scene has known event times and no external sensor access.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-004 — Implement fictional actor motion

- Wave: 2; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-001, CS-002, CS-003.
- Owned scope: `src/world/`.
- Acceptance: Generate reproducible motion and accessibility variation in fictional geometry without demographic crime priors.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-005 — Implement synthetic acoustic observations

- Wave: 2; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-001, CS-002, CS-003.
- Owned scope: `adapters/acoustics/`.
- Acceptance: Model impulses, confounders, noise and echoes with explicit assumptions; preserve uncertainty rather than asserting realistic weapon signatures.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-006 — Implement minimal visual features

- Wave: 2; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-001, CS-002, CS-003.
- Owned scope: `adapters/vision/`.
- Acceptance: Produce occupancy/motion features and synthetic raw baselines; detector inputs exclude scenario labels and persistent IDs.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-007 — Build transparent event detectors

- Wave: 3; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-004, CS-005, CS-006.
- Owned scope: `src/detectors/`.
- Acceptance: Evaluate rule-based acoustic/visual baselines including no-event cases and an abstention path.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-008 — Add event-only fusion

- Wave: 3; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-004, CS-005, CS-006, CS-007.
- Owned scope: `src/fusion/`.
- Acceptance: Fuse uncertainty and timing without retaining person histories; ambiguous conflicts produce review-needed events.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-009 — Report utility and privacy together

- Wave: 3; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-004, CS-005, CS-006, CS-008.
- Owned scope: `src/reports/`.
- Acceptance: Show false alarms per hour, misses, retention and base-rate-sensitive precision for raw, coarse and fused policies.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-010 — Test label leakage and privacy attacks

- Wave: 4; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-007, CS-008, CS-009.
- Owned scope: `tests/privacy/`.
- Acceptance: Prove detectors cannot read evaluator truth; probe feature reconstruction and cross-event linkability with negative controls.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-011 — Create confounder and condition holdouts

- Wave: 4; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-007, CS-008, CS-009.
- Owned scope: `benchmarks/`.
- Acceptance: Separate optimization scenes from unseen weather, crowd density and harmless impulse events.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-012 — Test error disparities and abstention

- Wave: 4; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-007, CS-008, CS-009.
- Owned scope: `src/evaluation/`.
- Acceptance: Report worst-condition and synthetic accessibility-group errors with sample sizes; reject unsupported fairness claims.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-013 — Add transport and crowd interactions

- Wave: 5; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-010, CS-011, CS-012.
- Owned scope: `adapters/mobility/`.
- Acceptance: Validate synthetic movement and crowd-density behavior against an appropriate public reference, not crime records.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-014 — Add fall/collision/pressure scenarios

- Wave: 5; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-010, CS-011, CS-012.
- Owned scope: `scenarios/events/`.
- Acceptance: Define observable event ground truth and representative benign near-misses; no intention classification.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-015 — Compare simulated sensor placement

- Wave: 5; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-010, CS-011, CS-012.
- Owned scope: `src/placement/`.
- Acceptance: Optimize coverage, false alarms and privacy on fictional maps; do not reveal real infrastructure blind spots.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-016 — Implement privacy-aware hypotheses

- Wave: 6; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-013, CS-014, CS-015.
- Owned scope: `src/agents/`.
- Acceptance: Proposals state the physical event, minimal features, expected benefit and privacy cost.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-017 — Compare equal-budget search

- Wave: 6; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-013, CS-014, CS-015.
- Owned scope: `src/search/`.
- Acceptance: Agent search and fixed baselines use the same scenes and query budgets; policy violations terminate a candidate.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-018 — Independently confirm selected policies

- Wave: 6; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-013, CS-014, CS-015.
- Owned scope: `src/evaluation/`.
- Acceptance: Retest on unseen scenarios and privacy attacks; retain failed replications and avoid universal privacy claims.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-019 — Build an accessible synthetic replay view

- Wave: 7; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-016, CS-017, CS-018.
- Owned scope: `apps/workbench/`.
- Acceptance: Clearly label fictional people, simulated sensors, uncertainty and event review; no live capture controls exist.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-020 — Add isolated batch workers

- Wave: 7; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-016, CS-017, CS-018.
- Owned scope: `src/workers/`.
- Acceptance: Deny camera/microphone/network device access and enforce compute, retention and cancellation limits.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-021 — Export minimal research bundles

- Wave: 7; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-016, CS-017, CS-018.
- Owned scope: `src/export/`.
- Acceptance: Exports contain only approved synthetic artifacts; retention/deletion tests include caches and logs.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-022 — Replicate two unseen synthetic scenarios

- Wave: 8; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-019, CS-020, CS-021.
- Owned scope: `benchmarks/replication/`.
- Acceptance: Independent contributors reproduce event and privacy metrics without privileged ground truth in detector code.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-023 — Review privacy, harms and usefulness

- Wave: 8; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-019, CS-020, CS-021.
- Owned scope: `docs/review/`.
- Acceptance: Independent privacy and sensing reviewers test threat assumptions and the research workflow.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
## CS-024 — Prepare the simulation-only preview

- Wave: 8; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: CS-019, CS-020, CS-021.
- Owned scope: `docs/releases/`.
- Acceptance: Release notes expose synthetic-to-real gaps and exclusions; no surveillance deployment or emergency-response claim.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
- Delivery: focused diff, result/diagnostics, known limitations and a concise reproduction note. Preserve unrelated work.
