# Civic Safelab contributor tasks

All 24 tasks start **PLANNED**. [STATUS.md](STATUS.md) is the mutable progress authority; this file is the initial task contract. [plan/tasks.json](plan/tasks.json) is the machine-readable copy of that initial contract. Update both task descriptions together when scope changes. Tanduna publication/review and task execution are separate operations.

Before an implementation task starts, bind it to an actual repository branch/commit, inspect existing paths and dependencies, identify one primary owner and record the exact verification commands available in that checkout. Proposed directory names below are ownership boundaries to establish, not claims of existing modules. Later outcome packages may need decomposition at their wave gate; do not treat all 24 as one autonomous job.

Protected across every task: evaluator/holdouts outside the task's authority, accepted evidence, unrelated source, credentials, data rights, domain safety rules and resource ceilings. No production deploy, physical system connection, external outreach or paid compute is authorized by a task description. Do not commit, push or publish unless the specific contribution task authorizes it. The maintainer reviews source contributions and scientific claims separately.

## CS-001 — Define emergencies and benign confounders

- Wave: 1; status: **PLANNED**; owner: unassigned until accepted by Lucas Santana.
- Dependencies: none.
- Owned scope: `docs/benchmarks/`.
- Acceptance: Specify observable event labels, base-rate assumptions, no-event scenes and an unknown/abstain class; exclude intent and identity labels.
- Verification: reproduce the stated observable outcome; include one representative invalid/failure case when implementing behavior. Record exact commands and source revision after the harness exists; this plan makes no claim that those commands or tests currently exist.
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
