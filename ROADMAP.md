# Civic Safelab roadmap

All eight waves and 24 tasks are **PLANNED**. No delivery date, compute allocation or completed research is promised.

## Product objective

Build a simulation-only testbed for safer public spaces that evaluates whether minimal, privacy-preserving signals can detect concrete emergencies. Simulated cameras, acoustic sensors and fictional people let researchers measure utility, false alarms and information leakage before anyone considers a real deployment.

## First milestone

Simulate a fictional plaza with abstract moving actors and synthetic acoustic impulses. Compare raw-feature, coarse-event and fused-event detectors across emergency-like events and benign confounders. Measure false alarms per simulated hour, missed events, localization uncertainty and information retention. No camera or microphone captures a real person.

Waves 1–3 establish the first integrated experiment. Wave 4 tests whether its evidence is robust. Later waves expand domains, add agents, improve collaboration and prepare an independently reproduced research preview. Wave order is an integration dependency, not a calendar. The explicit task dependencies are in [TASKS.md](TASKS.md).

## Capacity and next planning window

Assume one maintainer and one implementation owner per coherent surface. Human reviewer availability, hardware and paid-compute budget are currently unallocated. Plan the next one or two weeks around Waves 1–2 only after measuring the first task's throughput; later tasks are outcome packages to split when prerequisites exist. The conservative dependency graph waits for the previous wave's accepted gate. Within a wave, use disjoint work only when dependencies and shared resources permit it.

Proposed initial experiment ceiling for future approval: one local worker, at most 20 trial runs, at most two elapsed compute hours and 5 GiB of new artifacts per campaign. Agent inference costs count toward an explicitly approved budget. These are draft limits, not permission to start or spend. Reduce the workload if the first benchmark cannot fit. GPU, cloud, domain-review time and additional workers need an explicit allocation before execution.

## Waves and tasks

## Wave 1: Event and privacy contract

Outcome/gate: The lab has measurable events and explicit prohibited data.

Entry: No implementation prerequisite; inspect the initial plan.
- **CS-001: Define emergencies and benign confounders.** Specify observable event labels, base-rate assumptions, no-event scenes and an unknown/abstain class; exclude intent and identity labels.
- **CS-002: Write the privacy threat model.** Define allowed features, retention limits, evaluator-only truth and reconstruction/linkability adversaries.
- **CS-003: Build a synthetic scenario skeleton.** Reject real media and identity fields; a tiny deterministic scene has known event times and no external sensor access.

Gate decision: continue when the outcome is reproduced and reviewed at its appropriate evidence level; otherwise repair, reduce scope or hold. No later wave may weaken this gate.
## Wave 2: World and sensor models

Outcome/gate: Synthetic observations can be generated without exposing ground truth.

Entry: Wave 1 accepted with its evidence recorded.
- **CS-004: Implement fictional actor motion.** Generate reproducible motion and accessibility variation in fictional geometry without demographic crime priors.
- **CS-005: Implement synthetic acoustic observations.** Model impulses, confounders, noise and echoes with explicit assumptions; preserve uncertainty rather than asserting realistic weapon signatures.
- **CS-006: Implement minimal visual features.** Produce occupancy/motion features and synthetic raw baselines; detector inputs exclude scenario labels and persistent IDs.

Gate decision: continue when the outcome is reproduced and reviewed at its appropriate evidence level; otherwise repair, reduce scope or hold. No later wave may weaken this gate.
## Wave 3: First privacy-utility comparison

Outcome/gate: One end-to-end experiment compares three sensing policies.

Entry: Wave 2 accepted with its evidence recorded.
- **CS-007: Build transparent event detectors.** Evaluate rule-based acoustic/visual baselines including no-event cases and an abstention path.
- **CS-008: Add event-only fusion.** Fuse uncertainty and timing without retaining person histories; ambiguous conflicts produce review-needed events.
- **CS-009: Report utility and privacy together.** Show false alarms per hour, misses, retention and base-rate-sensitive precision for raw, coarse and fused policies.

Gate decision: continue when the outcome is reproduced and reviewed at its appropriate evidence level; otherwise repair, reduce scope or hold. No later wave may weaken this gate.
## Wave 4: Adversarial evaluation

Outcome/gate: The system exposes privacy leaks and brittle safety claims.

Entry: Wave 3 accepted with its evidence recorded.
- **CS-010: Test label leakage and privacy attacks.** Prove detectors cannot read evaluator truth; probe feature reconstruction and cross-event linkability with negative controls.
- **CS-011: Create confounder and condition holdouts.** Separate optimization scenes from unseen weather, crowd density and harmless impulse events.
- **CS-012: Test error disparities and abstention.** Report worst-condition and synthetic accessibility-group errors with sample sizes; reject unsupported fairness claims.

Gate decision: continue when the outcome is reproduced and reviewed at its appropriate evidence level; otherwise repair, reduce scope or hold. No later wave may weaken this gate.
## Wave 5: Richer synthetic public spaces

Outcome/gate: Extensions add value without expanding surveillance scope.

Entry: Wave 4 accepted with its evidence recorded.
- **CS-013: Add transport and crowd interactions.** Validate synthetic movement and crowd-density behavior against an appropriate public reference, not crime records.
- **CS-014: Add fall/collision/pressure scenarios.** Define observable event ground truth and representative benign near-misses; no intention classification.
- **CS-015: Compare simulated sensor placement.** Optimize coverage, false alarms and privacy on fictional maps; do not reveal real infrastructure blind spots.

Gate decision: continue when the outcome is reproduced and reviewed at its appropriate evidence level; otherwise repair, reduce scope or hold. No later wave may weaken this gate.
## Wave 6: Bounded experiment agents

Outcome/gate: Agents search sensing designs inside fixed privacy rules.

Entry: Wave 5 accepted with its evidence recorded.
- **CS-016: Implement privacy-aware hypotheses.** Proposals state the physical event, minimal features, expected benefit and privacy cost.
- **CS-017: Compare equal-budget search.** Agent search and fixed baselines use the same scenes and query budgets; policy violations terminate a candidate.
- **CS-018: Independently confirm selected policies.** Retest on unseen scenarios and privacy attacks; retain failed replications and avoid universal privacy claims.

Gate decision: continue when the outcome is reproduced and reviewed at its appropriate evidence level; otherwise repair, reduce scope or hold. No later wave may weaken this gate.
## Wave 7: Local lab and safe execution

Outcome/gate: Researchers can inspect and reproduce results without capture capability.

Entry: Wave 6 accepted with its evidence recorded.
- **CS-019: Build an accessible synthetic replay view.** Clearly label fictional people, simulated sensors, uncertainty and event review; no live capture controls exist.
- **CS-020: Add isolated batch workers.** Deny camera/microphone/network device access and enforce compute, retention and cancellation limits.
- **CS-021: Export minimal research bundles.** Exports contain only approved synthetic artifacts; retention/deletion tests include caches and logs.

Gate decision: continue when the outcome is reproduced and reviewed at its appropriate evidence level; otherwise repair, reduce scope or hold. No later wave may weaken this gate.
## Wave 8: Independent research preview

Outcome/gate: A privacy-focused testbed is ready for bounded research use.

Entry: Wave 7 accepted with its evidence recorded.
- **CS-022: Replicate two unseen synthetic scenarios.** Independent contributors reproduce event and privacy metrics without privileged ground truth in detector code.
- **CS-023: Review privacy, harms and usefulness.** Independent privacy and sensing reviewers test threat assumptions and the research workflow.
- **CS-024: Prepare the simulation-only preview.** Release notes expose synthetic-to-real gaps and exclusions; no surveillance deployment or emergency-response claim.

Gate decision: continue when the outcome is reproduced and reviewed at its appropriate evidence level; otherwise repair, reduce scope or hold. No later wave may weaken this gate.


## Acceptance and release

Numerical benchmarks, source rights, failure behavior and an end-to-end reproduction take precedence over task counts. Scientific extensions need their own applicability evidence; domain reviewer availability is a real dependency. High-risk interpretations require an independent qualified reviewer. A software preview can pass without demonstrating a novel scientific improvement; state the distinction explicitly.

All source and clinical/environmental/privacy/performance claims stay within [EXPERIMENTS.md](EXPERIMENTS.md). A final release needs the exact candidate, clean reproducibility instructions, lawful inputs, resolved material defects and maintainer approval. No production deploy, physical action or unrestricted autonomous execution is included.

## Stop and reduce-scope rules

Stop promotion if benign behavior causes disproportionate false alarms, privacy attacks recover disallowed information, or results rely on evaluator labels leaking into the detector. If synthetic-to-real validity is unknown, keep the result simulation-only. Reject requests to add real surveillance or individual suspicion scoring.

Stop a campaign when its approved budget is exhausted, the evaluator is compromised, required provenance is missing or the task crosses its safety boundary. Do not keep adding agents to rescue an unsupported hypothesis. Cut rich visuals, distributed compute and additional domains before the initial benchmark. Reforecast after accepted task evidence, not from speculative agent throughput.
