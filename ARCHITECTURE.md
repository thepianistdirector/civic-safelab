# Civic Safelab architecture

Status: **architecture foundation accepted; research runtime not implemented**. Owner: Lucas Santana. Foundation date: 2026-09-07. Acceptance evidence: [STATUS.md](STATUS.md).

## 1. Product contract

Civic Safelab is a local-first research laboratory for asking a narrow question: within a wholly synthetic public-space model, how much event-level utility remains when a detector receives less information? The target outputs are aggregate physical event episodes and uncertainty. The target research result is a reproducible privacy–utility comparison with explicit limits, including negative findings.

The protected invariants are:

1. All worlds, people, sensors and inputs are synthetic. There is no capture or import path for real camera, microphone, location, identity or policing data.
2. No component available to a detector contains actor identity, scenario truth, intent, protected traits, persistent tracklets or cross-event person links.
3. Outputs describe a physical event class, a bounded fictional space-time region, confidence/abstention and evidence provenance. They never score, rank, target or recommend action about an individual.
4. Evaluator truth, confirmation partitions and scoring policy are outside the producer and experiment-agent authority.
5. Every reported result retains its accepted specification, versions, resource use, diagnostics, invalidity reasons and unfavorable outcomes.
6. No synthetic result is presented as a privacy guarantee, a statement about a real population, or authorization for deployment.

Anti-goals include real media ingestion, person or face identification, biometrics, watchlists, re-identification services, persistent person tracking, behavior/intent/suspicion classification, predictive policing, protest profiling, sensor targeting, enforcement recommendations, emergency dispatch and real infrastructure placement. These are rejected scope rather than deferred features.

## 2. Epistemic layers

The architecture makes the boundary between what happened in the fictional world and what a sensor could observe explicit.

```mermaid
flowchart LR
  P[Accepted ExperimentSpec] --> W[Trusted scenario generator]
  W -->|truth boundary| T[WorldTruth]
  T --> V[Trusted visual observation renderer]
  T --> A[Trusted acoustic observation renderer]
  V --> O[SensorObservation bundle]
  A --> O
  O --> D[Detector or candidate policy]
  D --> C[Aggregate EventCandidate]
  T --> E[Protected evaluator]
  C --> E
  E --> R[Append-only RunResult]
  R --> Q[Independent reproduction and review]
```

| Contract | Content | Readers | Forbidden content |
| --- | --- | --- | --- |
| `WorldTruth` | fictional geometry, actor simulation handles, physical event intervals, generator state and exact world state | trusted generator, trusted observation renderers and protected evaluator | export to any candidate, agent or report |
| `SensorObservation` | samples produced through a declared sensor/fidelity model; sensor-local timestamps and geometry | candidate detector, evaluator and reproducibility tools | actor handles, truth labels, scenario partition, latent event state |
| `EventCandidate` | physical event class or `UNKNOWN`, aggregate cell/region, interval, evidence channel, score and abstention reason | evaluator and report builder | person IDs, trajectories, intent, target recommendations |
| `EvaluationRecord` | truth/candidate matches, error categories, privacy probes, uncertainty and invalidity | protected evaluator and approved report builder | hidden confirmation fixtures in public reports |
| `RunResult` | versioned artifacts, aggregate metrics, resource use, terminal state and limitations | reviewers according to export policy | undeclared files, credentials, real data |

Trusted observation rendering is part of the truth-owning generation boundary: it may read `WorldTruth`, but it can write only validated `SensorObservation`. It is distinct from candidate adapters or detectors, which are outside that boundary and receive observations only. These contracts use separate schemas, directories and process arguments. A schema allowlist rejects unknown fields at every boundary. Truth-bearing artifacts never share a candidate-readable parent directory. A negative contract test injects a truth-like field into an observation and must fail before candidate execution.

File separation on one developer account reduces accidental leakage but is not a security sandbox. That mode is limited to reviewed built-in code and development fixtures. Enforced process/filesystem, credential, device, network and resource isolation is a prerequisite for any untrusted candidate or agent and for every protected-confirmation execution.

## 3. Synthetic world and event truth

`ScenarioSpec` declares fictional geometry, a logical duration, actor generators, event generators, benign confounders, sensor placements, partition role and fidelity profile. It must not accept arbitrary media paths, device identifiers, URLs or opaque serialized objects. Scenario validation rejects identity fields and external-capture origins.

An event is an evaluator-only episode with a physical class, half-open logical interval `[start_tick, end_tick)`, fictional geometry/region, observable physical criteria and a generation explanation. Event labels do not encode intent, criminality, identity or downstream action. Near misses, overlapping events, no-event intervals and model-invalid intervals are first-class truth cases.

Fictional actor handles exist only to advance the world and score aggregate event geometry. They are run-local, evaluator-only and absent from observations, candidates, metrics and exports. Aggregate occupancy and flow are computed inside a sensor model; the detector does not receive trajectories or tracklets.

## 4. Time and geometry contracts

Logical time is authoritative for simulation. A scenario declares integer `tick_index`, positive rational `tick_duration_seconds`, start-inclusive/end-exclusive intervals and ordering rules for simultaneous events. Wall-clock timestamps are provenance only. Every observation declares capture tick, availability tick and missing/late state so event latency is not confused with compute duration. Resampling declares its window, alignment and interpolation; implicit resampling is invalid.

The first world uses a right-handed local 2D frame in metres with a named origin and axes. Each geometry record declares `frame_id`; sensor-local pixels/cells use distinct frames. Transforms are versioned, directional and explicit. Regions use a stated boundary rule, grid cells use integer indices, angles use radians and uncertainty remains attached through transforms. A candidate cannot mix frames or units silently.

Sensor placement, field of view, occluders and acoustic barriers are scenario inputs. Visibility and propagation are generated effects, not copied truth. Evaluation uses declared spatial and temporal matching rules fixed before candidate search. No default overlap, distance or latency threshold is implied by this architecture; the benchmark contract must justify each one.

## 5. Observation and fidelity pipeline

Each sensor adapter transforms truth through explicit stages:

`world state -> ideal sensor quantity -> occlusion/propagation -> noise and bias -> sampling/quantization -> missingness/latency -> allowed feature policy`.

Every `FidelityProfile` records modeled phenomena, omitted phenomena, parameter distributions and bounds, source or rationale, calibration status, validation cases and prohibited interpretations. The evaluator reports performance by the declared conditions and highlights uncovered regions. Randomizing textures, noise or dynamics is an experimental treatment, not proof that a real environment belongs to the modeled distribution. Photorealism is added only if a falsifiable question depends on it.

Bias analysis concerns simulator and sensor-model coverage: geometry, lighting, acoustic conditions, crowd density, mobility patterns, assistive-device interactions, occlusion and missingness. It does not attach crime priors or risk labels to demographic categories. Results are disaggregated by predeclared synthetic conditions with sample counts and uncertainty; a condition with inadequate support remains `NOT ESTIMATED`.

## 6. Reproducible generation

A logical scenario identity consists of the scenario schema version, generator version, repository revision, canonical configuration, master seed, component seed derivation rule, random-number algorithm/runtime version and fidelity profile. Component streams for world, events and each sensor are separate so adding one sensor does not silently perturb another stream.

The programme distinguishes:

- **specification replay**: the same accepted inputs can be executed again;
- **statistical reproducibility**: declared distributions and metrics agree within justified uncertainty;
- **numerical equivalence**: outputs agree within a stated tolerance;
- **bitwise identity**: exact bytes match in an explicitly supported environment.

None is inferred from recording a seed alone. Threading, solver settings, hardware, locale and runtime versions are retained. The generator produces an audit summary for the evaluator and a redacted observation manifest for the producer.

## 7. Privacy property system

Because the worlds are synthetic, these checks measure the information behavior of the architecture. They do not measure actual harm to observed people and cannot establish anonymity in reality.

| Property | Observable evidence | Failure |
| --- | --- | --- |
| Data minimization | field/byte inventory by artifact and policy; comparison to a declared need | undeclared or prohibited element, or unexplained retained field |
| Disassociability | absence of person keys; cross-event linkability attack against declared baselines | association succeeds beyond the predeclared boundary |
| Retention and disposal | creation/expiry/deletion events for temp data, results, logs and caches | expired artifact remains readable or lifecycle is unobserved |
| Reconstruction resistance | registered attacks attempt to reconstruct truth attributes or high-information observations | attack exceeds its predeclared boundary or attack coverage is missing |
| Purpose/export limitation | export manifest is a subset of a reviewed allowlist | undeclared artifact, raw/high-information baseline or truth leaves its boundary |
| Predictability/manageability | human-readable dataflow, policy decision log and reproducible deletion/export controls | operator cannot explain or control a data action |

Attack models include an honest-but-curious researcher, a malicious candidate or proposal agent, a compromised adapter, an artifact recipient and operator misconfiguration. Threats include truth/label leakage, cross-event linkage, reconstruction, learned-model memorization or membership inference when applicable, path or command injection, unsafe object loading, resource exhaustion, holdout probing and policy bypass.

Controls include schema allowlists, synthetic-origin attestations, no generic media loader, process argument arrays, environment/path allowlists, network denial after input preparation, read-only accepted specs, separate evaluator ownership, export manifests, bounded storage and explicit terminal states. Privacy risk can arise from an intended data action as well as a software exploit, so threat review follows collection/generation, transformation, retention/logging, disclosure/export and disposal.

## 8. Utility, error costs and tradeoffs

The evaluator matches whole event episodes, not individuals. Each benchmark predeclares event classes, match eligibility, how overlapping episodes are handled, base-rate construction and the unit of exposure. It reports at least:

- event recall and misses by physical event class;
- false alarms per simulated sensor-hour, including no-event and benign-confounder exposure;
- precision at each declared simulated base rate;
- detection latency from event onset and observation availability;
- aggregate region/localization error with frame and units;
- abstention/`UNKNOWN` rate and review-needed load;
- retained bytes, fields and duration by policy;
- reconstruction and linkability attack results;
- per-condition sample count, uncertainty and worst supported condition.

Missed event, false alarm, late event, review burden, invalid result and information exposure remain separate error-cost dimensions. The system reports a vector and privacy–utility frontier by default. It does not invent weights, monetize public harm or create an individual risk score. A scalar decision rule requires explicit stakeholder values, evidence and maintainer approval.

## 9. Evaluator and holdout protection

Development fixtures, confirmation fixtures and abuse cases have separate manifests and access paths. Producers and agents may see development feedback. They receive only a bounded pass/fail or aggregate confirmation result after an accepted evaluation request, never the hidden cases or per-case labels. Confirmation access is counted; repeated adaptation to it invalidates its role and requires a new reviewed partition.

Evaluator schemas, metrics, thresholds and invalidity rules are frozen with the accepted `ExperimentSpec`. Candidate code cannot import evaluator modules or write evaluator/result directories. The evaluator runs after the candidate process exits, validates the complete artifact inventory and fails closed on missing, extra or malformed outputs. Producer self-checks are diagnostics, not evaluation evidence.

Independent review means the assessor did not author the candidate and can inspect the accepted spec, evaluator version, aggregate evidence and limitations. High-risk privacy or usefulness claims require appropriate human/domain review. Agents can help propose hypotheses, generate explanations and run development analyses; they cannot approve their own policy exception, reveal holdouts, edit retained results or publish a claim.

## 10. Run and artifact provenance

The minimal provenance model uses versioned JSON records inspired by entity/activity/agent relationships without requiring an ontology dependency:

- entities: source record, scenario spec, fidelity profile, observation bundle, candidate artifact, evaluator release and result bundle;
- activities: generate, transform, detect, evaluate, reproduce, review and export;
- agents: human owner, software component and bounded proposal agent.

Every run records the accepted spec ID/version, repository revision, clean/dirty source state, tool/runtime versions, environment allowlist, platform/hardware, seeds, resource envelope and actual use, start/end, lifecycle transitions, inputs, outputs, diagnostics and evaluator version. Human-readable artifact versions are the plan identity; cryptographic digests may later protect actual immutable run artifacts as an intrinsic integrity mechanism, not as a planning approval token.

Completed bundles are append-only. Negative, inconclusive, invalid, failed and cancelled runs remain discoverable and cannot be overwritten by a retry. Reports link supporting and contradicting runs and distinguish source fact, model assumption, simulated observation, software measurement and human interpretation.

## 11. Local-first modules and trust boundaries

The first implementation remains standard-library-first and process-oriented:

```text
src/contracts/       strict versioned records and validation
src/world/           trusted synthetic state and truth writer
adapters/            trusted observation renderers; truth-to-observation only
src/detectors/       observation-only candidate policies
src/evaluation/      protected scoring and privacy probes
src/coordinator/     lifecycle, budgets, cancellation and recovery
src/reports/         aggregate result rendering
scenarios/           synthetic specifications; no media
benchmarks/          development/confirmation manifests with access separation
runs/                ignored temporary work; never source authority
```

The coordinator has state-transition and resource authority, not scientific truth. The trusted generator and observation renderers form one truth-owning generation boundary: renderers may read truth but can write only observation bundles that pass the observation schema. A candidate adapter or detector is not a sensor renderer; it reads only observations and its accepted policy. The evaluator reads truth and candidates but does not modify either. The report builder reads approved aggregate results. The export boundary applies a deny-by-default artifact allowlist.

The first coordinator is a local command-line process with filesystem bundles. On a single developer account it may execute only reviewed built-in generators, renderers and candidate policies against development fixtures; it must not claim containment of hostile code or protection of confirmation cases.

Before executing an untrusted candidate/agent or any protected-confirmation partition, the implementation must enforce and test an isolation profile: observation inputs are read-only; truth, holdouts, source-control credentials, home/keychain data and unrelated paths are absent; camera/microphone and other host devices are unavailable; network is denied; scratch/output is bounded; and CPU/GPU, memory, elapsed time, disk and subprocess limits terminate fail-closed with recorded state. The protected evaluator runs outside the candidate sandbox. The exact supported OS/container mechanism and its escape/denial limitations must be recorded before this gate can pass.

Add SQLite only when concurrent durable scheduling is needed. Add a larger array format only when measured data volume makes JSON/CSV unsuitable. No workflow platform, vector database, model provider, cloud service or orchestration cluster is part of the foundation.

## 12. Execution, cancellation and recovery

Run lifecycle:

`PROPOSED -> ACCEPTED -> QUEUED -> RUNNING -> EVALUATING -> TERMINAL`

Terminal states are `SUCCEEDED`, `NEGATIVE`, `INCONCLUSIVE`, `INVALID`, `FAILED` and `CANCELLED`. `SUCCEEDED` means the accepted run completed; it does not mean the hypothesis won. A low-performing valid run is `NEGATIVE`; malformed or compromised evidence is `INVALID`.

Before launch, the coordinator validates authority, inputs, versions, partition, writable paths and the approved CPU/GPU, memory, elapsed-time, disk, subprocess and agent-inference envelope. Unallocated values block execution. During a run it records usage and heartbeat/progress without exposing truth. Limit exhaustion triggers cancellation, terminates the process tree, closes writers, records actual use and preserves bounded diagnostics.

Outputs are written to a run-specific temporary directory and become a completed bundle only after schema and inventory validation. Restart reconciliation inspects recorded state and surviving processes before scheduling. A retry preserves the logical run and attempt history and cannot overwrite a terminal bundle. Duplicate prevention is required before batch execution. Distributed work additionally requires durable leases, expiry, fencing, idempotent result acceptance, placement policy and partition/restart tests.

## 13. Scaling gates

Scale is cancelled or deferred unless the preceding evidence exists:

| Proposed step | Required evidence | Fallback |
| --- | --- | --- |
| richer 2D sensor model | current analytic model cannot answer a named question | retain simpler model and document gap |
| learned detector | transparent baselines and data/weight rights reviewed; measurable added question | keep rule-based baseline |
| photorealistic/3D rendering | fidelity limitation changes a decision and resources are allocated | analytic/coarse rendering |
| local parallel workers | replay, duplicate prevention, cancellation and resource accounting pass | one worker |
| distributed/cloud workers | measured queue/runtime need plus leases, fencing, recovery, cost and credential review | local batches |
| public research preview | exact artifact reproduced, rights checked, material findings reviewed, limitations clear | private/local research bundle |
| any real-world study | outside this repository and requires a new objective, governance, legal/ethical review and explicit authority | remain simulation-only |

Cut order is polished workbench, photorealism, distributed execution, learned policies and additional event domains. Preserve the synthetic-only boundary, truth separation, transparent baseline, protected evaluation, provenance and negative results.

## 14. Architecture falsifiers and decisions

Revisit or terminate the design if strict truth/observation separation cannot be tested locally; aggregate features cannot support any useful event-level signal; meaningful privacy properties cannot be observed; benign confounders make results uninterpretable; generator fidelity cannot be bounded; evaluator independence is operationally infeasible; or the minimum reproducible run exceeds available resources.

Open human decisions are the event ontology and error-cost categories (`CS-001`), privacy attack boundaries and retention policy (`CS-002`), implementation runtime/dependency choices (`CS-003`), resource allocations before any run, domain reviewer assignments, and publication or release authority. This architecture does not decide them by implication.
