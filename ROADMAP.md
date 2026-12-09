# Civic Safelab roadmap

Wave 0 is **DONE**: its three architecture-foundation tasks were accepted by the authorized root after independent review and reproduced checks. Wave 1 task `CS-001` is **DONE** (`docs/benchmarks/plaza-event-contract-v0.1.md`); tasks `CS-002`–`CS-024` remain **PLANNED** across Waves 1–8. The programme contains nine waves and 27 tasks; no simulator runtime or scientific result is claimed yet.

## 12-month vision: the zero-surveillance proving ground

Cities, transit agencies, campuses, and public venues are currently trapped in a broken binary: deploy invasive mass-surveillance camera and audio networks on vendor promises, or leave public spaces without automated detection for falls, collisions, and crowd-crush emergencies. Neither privacy researchers, responsible sensing engineers, nor independent safety auditors have an open, reproducible proving ground to **falsify surveillance-heavy claims and map the exact minimum-information boundary** where physical hazards remain detectable while measuring whether specified adversaries can reconstruct or link synthetic actors across events.

**By December 2027, Civic Safelab becomes that standard open-source proving ground (full Waves 1–8 suite)** (`owner: 2026-12-08-civic-safelab-civic-safelab-north-star-52285f, 2026-12-08-civic-safelab-civic-safelab-ambition-directi-1d635f`). With a single local command—and zero real cameras, zero microphones, and zero external datasets—a researcher or auditor can:

1. Generate deterministic, multi-environment synthetic public spaces (plazas, transit concourses, dense pedestrian corridors, accessibility-varied flows, harsh weather/echo/occlusion confounders) using 100% self-contained physics and sensor models.
2. Benchmark any candidate sensing policy from raw synthetic baselines down to ultra-minimal aggregate occupancy, motion, and acoustic-impulse event streams—with hard schema and process isolation proving detector code never sees `WorldTruth`, actor handles, or identity fields.
3. Hammer every policy with automated **reconstruction and cross-event linkability adversaries**, unseen-condition holdouts, and worst-case accessibility-group disparity audits.
4. Deploy **bounded privacy-aware search agents** inside fixed compute and retention budgets to discover non-obvious minimal-feature policies along the privacy–utility Pareto frontier—automatically terminating any candidate that crosses a privacy ceiling and preserving every failed replication.
5. Inspect every missed emergency, benign-confounder false alarm, uncertainty interval, and abstention inside an **accessible local synthetic replay workbench** (with zero live capture controls), and export a self-contained, tamper-evident **Privacy–Utility Evidence Bundle** that an independent contributor anywhere can replicate from scratch.

### What must be true to hit this vision

- **Zero external dataset dependency:** Every scenario, confounder, acoustic impulse, visual feature, and adversary is generated from versioned, inspectable, 100% self-contained synthetic models with minimal Python dependencies (`owner: 2026-12-08-civic-safelab-civic-safelab-out-of-scope-4be3c1`).
- **Unbreakable epistemic isolation:** Truth separation (`WorldTruth` -> trusted renderer -> `SensorObservation` -> untrusted detector -> `EventCandidate` -> protected evaluator) is enforced first by strict schema allowlists and negative tests (Waves 1–3) and then by full process, filesystem, device, network, and resource isolation before any confirmation holdout or untrusted search agent runs (Wave 4 / Wave 6 gates).
- **Scientific honesty over vanity metrics:** Every claim stays labeled under [EXPERIMENTS.md](EXPERIMENTS.md); unresolved thresholds stay `UNSET` until justified and reviewed; failed replications and high-confounder failure modes are published alongside wins.
- **Independent human verification:** Independent privacy and sensing reviewers audit the threat model and replicate unseen holdout scenarios before any Wave 4 confirmation claim or `v1.0` public research preview (`CS-022`, `CS-023`).

### Target audience and non-negotiable scope

- **Primary users and contributors:** Privacy researchers, responsible sensing engineers, and independent safety auditors measuring privacy–utility tradeoffs without touching real people or real data (`owner: 2026-12-08-civic-safelab-civic-safelab-audience-158f79`).
- **Explicitly out of scope:** External datasets and third-party benchmarks (`owner: 2026-12-08-civic-safelab-civic-safelab-out-of-scope-4be3c1`), plus all permanent structural prohibitions: no real camera/microphone capture, media ingestion, biometrics, face/person identification, watchlists, persistent tracklets, intent/suspicion scoring, predictive policing, protest profiling, or automated dispatch.

## Where this goes: 5 years, 3 years, 12 months

The machine-readable version of this section and of the quarter plan below is [tanduna/roadmap.json](tanduna/roadmap.json); keep the two in sync.

**The world once Civic Safelab has succeeded.** Before anyone buys a camera or microphone to watch a public space, they can ask an open lab how little they need to know to notice a fall, a collision or a crowd getting dangerously tight. Anyone can build a made-up plaza, station or corridor on a laptop, run a sensing design against simulated emergencies and harmless look-alikes, and see side by side what it catches, what it misses, how many false alarms it raises and what an attacker could learn about the people passing through. Results travel as evidence bundles that anyone can rerun from scratch, and no real person is ever recorded.

- **In 5 years**, Civic Safelab is the shared reference that researchers, auditors, standards groups and public buyers use to check a sensing proposal before anything is installed. A proposal arrives with an evidence bundle the way software arrives with tests. The library holds more than 50 made-up public spaces, independent groups in several countries rerun published bundles, and a plain-language results format can be read by a council member in five minutes.
- **In 3 years**, researchers publish privacy–utility results with a bundle attached and outside teams reproduce them without help. The lab covers at least 20 kinds of made-up space and 8 kinds of physical emergency, keeps a public catalogue of sensing designs with their full tradeoffs, and has independent privacy and sensing maintainers beyond the founder.
- **In 12 months** (December 2027), the full Waves 1–8 suite described below ships as `v1.0`.

## This quarter: six two-week waves (Q1 · Dec 2026–Feb 2027)

The first quarter is 54 quests in six two-week delivery waves, ending in `v0.1`, and all of them are published on Tanduna. `CS-002` and `CS-003` are in plan `tpub_7a6b416708aca99a188f524f1104ad2b`; the other 52 are in plan `tpub_0610957a892471d5e023de90fbc0a268`. Of those 52, every quest except `CS-003.7` starts after `CS-002` and `CS-003` merge. The exact grouping, task ids and dependencies are in [tanduna/quarter-plan.json](tanduna/quarter-plan.json). Delivery waves are calendar slices of the programme Waves 1–3 below (they split `CS-004` to `CS-009` into small quests, plus a few additions); the programme wave gates still apply.

| Delivery wave | Dates | What a user can do when it lands | Quests |
| --- | --- | --- | --- |
| 1 | Dec 8–21 | Read the privacy rulebook, run `python -m civic_safelab validate` and an empty made-up plaza that repeats exactly from its seed, rely on a check that detector code cannot import the hidden world, and watch the first faceless walkers move. | 11 |
| 2 | Dec 22–Jan 4 | Watch walkers who move differently cross the plaza while scripted falls, collisions, crowd build-ups and harmless look-alikes go into a hidden answer key; the first listening posts appear. | 8 |
| 3 | Jan 5–18 | Get listening-post reports that are only a few quantized numbers, with noise, echoes, harmless bangs and missing readings, and camera views that are a high-detail baseline, blind spots, coarse counts and motion levels. | 8 |
| 4 | Jan 19–Feb 1 | Rely on one guard that keeps the answer key out of sensor outputs, and run readable detectors for impacts, falls, crowd pressure and collisions that say `UNKNOWN` with a reason when they cannot tell, on both the coarse and the high-detail views. | 9 |
| 5 | Feb 2–15 | See alerts merged without tracking anyone and matched to what really happened, with misses, false alarms, delay and privacy cost reported separately and broken down by conditions; plug in your own design with `policy-check` and read a line-by-line timeline. | 9 |
| 6 | Feb 16–Mar 1 | Run one command that compares three designs on identical plazas (`v0.1`), keeps failed runs, proves the run repeats exactly and that planted leaks are caught, writes a one-page plain-language summary, compares two runs, and adds a second made-up space (a corridor). | 9 |

## 12-month quarterly shipping arc (Dec 2026–Nov 2027)

Wave order is an integration dependency enforced by evidence gates; quarters below define the concrete user-visible release milestones we build toward across the 12-month horizon.

| Quarter | Release | Waves | What ships | What a user can do |
| --- | --- | --- | --- | --- |
| **Q1 · Dec 2026–Feb 2027** | **`v0.1` First Integrated Benchmark** | Waves 1–3 (`CS-001`–`CS-009`) | Event & benign-confounder contract, privacy threat model, deterministic fictional-plaza simulator, synthetic actor motion/acoustics/minimal visual features, transparent rule-based detectors, event-only fusion, and the paired 3-policy report. | Run one CLI command on a fictional plaza to compare controlled raw synthetic vs. coarse features vs. event-only fusion across false alarms/hour, recall, latency, abstention, retained bytes, and zero-leakage proofs (`owner: 2026-12-08-civic-safelab-civic-safelab-first-release-4e1a50`). |
| **Q2 · Mar–May 2027** | **`v0.2` Adversarial Proving Ground & Multi-Space Cities** | Waves 4–5 (`CS-010`–`CS-015`) | Enforced candidate/evaluator isolation gate; automated label-leakage, reconstruction, and cross-event linkability attacks with negative controls; unseen weather/crowd/impulse holdouts; accessibility-group disparity reports; transit/crowd interactions, fall/collision/pressure scenarios, and fictional sensor-placement optimization. | Stress-test any sensing policy against live privacy attacks and unseen confounders, audit worst-condition error disparities with sample counts, and optimize sensor coverage vs. privacy on fictional transit/plaza maps without revealing real infrastructure. |
| **Q3 · Jun–Aug 2027** | **`v0.3` Bounded Privacy-Aware Search Agents** | Wave 6 (`CS-016`–`CS-018`) | Structured privacy-aware hypothesis proposals, equal-budget agent-vs-baseline search tournaments with hard policy-violation termination, and independent confirmation on unseen scenarios and privacy attacks retaining all failed runs. | Launch bounded search agents under fixed query, compute, and retention ceilings to discover Pareto-optimal minimal sensing policies and inspect every surviving and failed replication. |
| **Q4 · Sep–Nov 2027** | **`v1.0` Local Synthetic Lab & Replicated Preview** | Waves 7–8 (`CS-019`–`CS-024`) | Accessible local synthetic replay workbench (no live capture controls), isolated device-free/network-free batch workers with verified deletion lifecycles, minimal exportable Privacy–Utility Evidence Bundles, independent unseen-scenario replication, external privacy/harms review, and `v1.0` simulation-only preview release. | Visually replay fictional scenes with uncertainty and abstention overlays, run isolated batch sweeps with verified cache disposal, and hand an independent auditor a self-contained bundle reproducible from scratch. |

## Product objective

Build a simulation-only testbed for safer public spaces that evaluates whether minimal, privacy-preserving signals can detect concrete emergencies. Simulated cameras, acoustic sensors and fictional people let researchers measure utility, false alarms and information leakage before anyone considers a real deployment.

## First milestone (`v0.1`)

Simulate a fictional plaza with abstract moving actors and synthetic acoustic impulses. Compare raw-feature, coarse-event and fused-event detectors across emergency-like events and benign confounders. Measure false alarms per simulated hour, missed events, localization uncertainty and information retention. No camera or microphone captures a real person.

Wave 0 makes the research programme executable without implementing the product. Waves 1–3 establish the first integrated experiment (`v0.1`). Wave 4 tests whether its evidence is robust. Later waves expand domains, add bounded search agents, deliver the local replay workbench and isolated batch execution, and prepare an independently reproduced research preview. Wave order is an integration dependency, not a calendar. The explicit task dependencies are in [TASKS.md](TASKS.md).

## Capacity and next planning window

Assume one maintainer and one implementation owner per coherent surface, expanded by open-source contributors claiming bounded quests from [tanduna/quests.json](tanduna/quests.json) and GitHub `quest` issues. Human reviewer availability, hardware and paid-compute budget are currently unallocated. Plan the next one or two weeks around Waves 1–2 only after measuring the first task's throughput; later tasks are outcome packages to split when prerequisites exist. The conservative dependency graph waits for the previous wave's accepted gate. Within a wave, use disjoint work only when dependencies and shared resources permit it.

No numeric experiment ceiling is inferred at foundation time. Each execution packet must declare and obtain the applicable local worker count, CPU/GPU, memory, elapsed-time, disk, subprocess and agent-inference envelope before launch; an unallocated value blocks the run. Measure the first accepted local run before sizing later packets. GPU, cloud, domain-review time and additional workers need explicit allocation.

## Dependency, capacity and decision logic

The current critical path is `CS-F01 -> CS-F02 -> CS-F03 -> CS-001 -> CS-002 -> CS-003`, followed by the Wave 2 and Wave 3 integration chain. Wave 4 is the first adversarial evidence gate and must pass before richer scenarios. The near-critical dependency is availability of an independent privacy/sensing reviewer before Wave 4 or any public research claim. Runtime and dependency selection, reviewer latency, source rights for any future external reference, and resource allocation are unresolved constraints rather than schedule assumptions.

One owner may prepare disjoint documents or tests in parallel, but evaluator/holdout work and producer work remain separate. Batch or distributed execution is not used to compensate for an unresolved scientific contract. Reforecast after `CS-003` yields a runnable skeleton and after the first complete Wave 3 experiment supplies measured cycle time, defect/rework rate, artifact volume and review latency.

At each wave gate choose one outcome: `CONTINUE`, `REPAIR`, `REDIRECT`, `DESCOPE`, `HOLD` or `TERMINATE`. A lower score is not a reason to rerun; a compromised evaluator, missing provenance, exhausted resource envelope or violated safety boundary stops the affected campaign. Cut polished UI, photorealism, distributed execution, learned policies and extra event domains in that order before weakening truth separation, synthetic-only scope, privacy observability or independent evaluation.

## Waves and tasks

## Wave 0: Architecture and research-programme foundation

Outcome/gate: The programme has a coherent technical contract, dependency-aware roadmap and an executable next packet whose plan integrity can be checked locally.

Entry: Documentation-only repository at commit `4346e0cf83eb36861085b82ee884c3a9174cbbe7`; no simulator, dependency or dataset prerequisite.
- **CS-F01: Establish the architecture contract.** Separate evaluator-only world/event truth from detector-readable observations; define fidelity, time/geometry, privacy, evaluation, provenance, trust and execution boundaries.
- **CS-F02: Establish the outcome/dependency roadmap.** Connect the product contract to outcome gates, critical dependencies, resource decisions, cut order, stop/replan triggers and the preserved Waves 1–8.
- **CS-F03: Establish the executable next-work packet and repository-plan validation.** Bind `CS-001` to exact documentation outputs, acceptance evidence and prohibitions; provide a standard-library DAG/navigation/consistency validator.

Dependency chain: `CS-F01 -> CS-F02 -> CS-F03`. Current disposition: all three are `DONE`; authorized root acceptance is recorded in [STATUS.md](STATUS.md). Gate decision: accept when the changed documents and validator evidence match all three contracts, otherwise return a bounded correction to the same owner.

## Wave 1: Event and privacy contract

Outcome/gate: The lab has measurable events and explicit prohibited data.

Entry: `CS-F03` accepted as `DONE`; inspect the accepted foundation and bind the task to its actual source revision.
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

Isolation entry gate: before Wave 4 reads a protected confirmation partition, enforce and test candidate separation from truth/holdouts, credentials, host devices, network and unrelated filesystem state, plus bounded CPU/GPU, memory, elapsed time, disk and subprocess use. Until that gate passes, evaluation is limited to reviewed built-ins on development fixtures and cannot make a hostile-code-containment or protected-confirmation claim.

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

Agent execution gate: `CS-016` and `CS-017` may design schemas and reviewed proposals before isolation exists, but no untrusted agent-generated code executes until the same enforced isolation profile passes. Agent access never includes confirmation contents or evaluator authority.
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

All source, privacy, sensing and performance claims stay within [EXPERIMENTS.md](EXPERIMENTS.md). A final release needs the exact candidate, clean reproducibility instructions, lawful inputs, resolved material defects and maintainer approval. No production deploy, physical action or unrestricted autonomous execution is included.

## Next concrete packet after foundation acceptance

`CS-001` is a documentation-only benchmark-contract packet. It owns `docs/benchmarks/plaza-event-contract-v0.1.md` and may add machine-readable synthetic fixtures only if their schema is documented and no dependency is introduced. It must define observable physical event episodes, benign confounders, no-event exposure, `UNKNOWN`/abstention, base-rate assumptions, temporal/spatial matching fields, error-cost categories and invalid cases. It uses wholly synthetic examples and no external data or media. Threshold values must have a stated source or modeling rationale and maintainer review; unresolved values remain visibly `UNSET` and block experiments rather than being guessed. The packet ends with document review and `python3 tools/validate_plan.py`; it does not run a detector or authorize deployment.

## Stop and reduce-scope rules

Stop promotion if benign behavior causes disproportionate false alarms, privacy attacks recover disallowed information, or results rely on evaluator labels leaking into the detector. If synthetic-to-real validity is unknown, keep the result simulation-only. Reject requests to add real surveillance or individual suspicion scoring.

Stop a campaign when its approved budget is exhausted, the evaluator is compromised, required provenance is missing or the task crosses its safety boundary. Do not keep adding agents to rescue an unsupported hypothesis. Cut rich visuals, distributed compute and additional domains before the initial benchmark. Reforecast after accepted task evidence, not from speculative agent throughput.
