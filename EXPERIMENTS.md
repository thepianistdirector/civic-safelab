# Civic Safelab experiment and evaluation contract

Status: accepted architecture-foundation requirements; no experiment has run in this repository.

## Research question

Within a declared wholly synthetic public-space model, how do controlled high-information observations, coarse non-identifying features and event-only fusion trade event-level utility against retained information and measured attack success? The first integrated study is a fictional plaza with abstract actor dynamics and generated acoustic impulses. It does not estimate real-world effectiveness or privacy.

## Claim classes

Every report labels each statement as one of:

- `SOURCE FACT`: bounded statement supported by a cited source;
- `MODEL ASSUMPTION`: a declared choice about the fictional world or sensor;
- `SIMULATION RESULT`: a result within a versioned scenario/fidelity domain;
- `SOFTWARE MEASUREMENT`: runtime, storage, determinism or failure behavior;
- `HUMAN INTERPRETATION`: a reviewed conclusion or decision;
- `UNKNOWN`: missing evidence or unresolved applicability.

No claim may move from simulation to real-world deployment by wording. `Privacy-preserving` names the research objective and design constraints; only named, observed privacy properties may be reported.

## Accepted inputs

Initial experiments use only parameterized synthetic generators and small original fixtures. The experiment schema rejects real or scraped media, device streams, identities, geographic coordinates, watchlists, person labels, opaque object deserialization and unrestricted paths/URLs. A future public source or dependency needs its own exact version, license, permitted transformations, redistribution decision, coverage and limitations before use. Public availability alone is not permission.

## Pre-registration record

Before a run can become `ACCEPTED`, its versioned `ExperimentSpec` records:

1. question, hypothesis and observation that would refute it;
2. supported synthetic domain and explicit excluded interpretations;
3. scenario/generator/fidelity versions and partition role;
4. baseline and candidate policies with allowed input schemas;
5. event ontology, no-event exposure and benign confounders;
6. logical time, frames/units, temporal and spatial matching rules;
7. development/confirmation split and permitted confirmation queries;
8. metrics, direction, estimand, denominators and uncertainty method;
9. privacy attacks, adversary knowledge and success measures;
10. quality/invalidity rules, stop rule and resource envelope;
11. random seeds/stream derivation, runtime/hardware settings and expected artifacts;
12. owners for production, evaluation and human review.

Unset rights, thresholds, units, partition, invalidity rules or resource limits block execution. The coordinator never supplies a convenient default for an evidence-critical field.

## Truth, observation and candidate isolation

`WorldTruth` contains exact fictional actor state and event episodes. It is available only to the generator and protected evaluator. Sensor adapters generate `SensorObservation` through the declared geometry, occlusion/propagation, noise/bias, quantization, sampling, missingness, latency and feature policy. The candidate receives only observations. It emits `EventCandidate` records about a physical class or `UNKNOWN`, aggregate region, interval, confidence and evidence channel.

Before scientific use, contract tests must show that:

- a truth-like field or actor handle in an observation is rejected;
- candidate code cannot resolve a truth or confirmation path;
- unknown observation/candidate fields fail closed;
- malformed units, frames or non-monotonic time are invalid;
- reports cannot read raw truth or unapproved high-information artifacts;
- missing/extra candidate outputs invalidate evaluation rather than improve a score.

These are scoped tests against the implemented boundary, not proof against every covert channel or a hostile user who controls the host.

## Scenario partitions and adaptive search

Use three partitions with distinct access:

- `development`: visible fixtures for implementation and debugging;
- `selection`: bounded feedback for choosing among registered candidates;
- `confirmation`: protected cases used only after selection.

Scenario generation rules and coverage requirements are fixed before candidate search. Agents and producers cannot see confirmation cases, evaluator code/configuration or per-case confirmation feedback. Each confirmation access is recorded. Adaptation after confirmation invalidates that confirmation claim and requires a new accepted evaluation plan; it does not justify quietly regenerating favorable cases.

## Event-level evaluation

The unit of evaluation is an aggregate event episode or no-event exposure interval. A benchmark predeclares event eligibility, interval and region matching, multiple-candidate handling, overlaps, censoring and invalid periods. Metrics include:

| Dimension | Required output |
| --- | --- |
| Detection | event recall/misses, precision at each declared simulated base rate, false alarms per simulated sensor-hour |
| Timing | onset-to-candidate and observation-availability-to-candidate latency, with missing/late outcomes |
| Geometry | region/cell localization error with frame, units and uncertainty |
| Abstention | `UNKNOWN` and review-needed counts/rates and unresolved conflicts |
| Information | retained fields, bytes, spatial/temporal granularity and retention duration by policy |
| Privacy probes | reconstruction and cross-event linkability results against registered baselines; learned-model inference attacks when applicable |
| Conditions | sample/exposure count, estimate and uncertainty for each predeclared fidelity/coverage condition |
| Operations | elapsed and compute time, peak memory, disk, subprocess count, failures and cancellations |

Report confusion counts and denominators, not accuracy alone. Low-prevalence scenarios must expose their base-rate construction. Conditions with inadequate evidence are `NOT ESTIMATED`. Confidence or uncertainty methods are selected before evaluation and justified for the design; this document supplies no universal sample size or threshold.

## Error-cost and decision contract

Report missed events, false alarms, late events, review burden, invalid results and information exposure as separate costs. Show paired policy differences and a privacy–utility frontier when supported. Do not combine them into a scalar unless stakeholders explicitly approve the values and weights. Never assign risk, dangerousness, suspiciousness or intervention priority to a person. The lab compares sensing policies inside a fictional model; it does not recommend policing, dispatch or targeting.

## Privacy evaluation

Each policy declares an allowed data inventory and lifecycle. Evaluation observes:

- prohibited/undeclared-field rejection;
- retained bytes and fields by artifact and lifecycle stage;
- temporal/spatial granularity and retention duration;
- deletion of temporary files, logs and caches after their declared lifecycle;
- export-manifest enforcement;
- ability of a registered adversary to link aggregate events across windows;
- ability to reconstruct protected truth attributes or a higher-information observation;
- membership/memorization attacks if a learned model is later introduced.

Every attack declares adversary access, auxiliary knowledge, budget, baseline and success measure. An attack result below a threshold supports only that registered test under that model. A wholly synthetic run contains no real people, so it cannot validate privacy impact on people. Synthetic output is not anonymous merely because it is synthetic; future generators trained on external data require a separate input-data threat model and rights decision.

## Fidelity and domain-gap evaluation

Every result names the `FidelityProfile` and reports which effects were modeled, randomized, fixed or omitted. Required perturbations cover at least one declared change in occlusion, sensor noise/missingness, timing and scenario condition. The evaluator reports failure surfaces, not only averages. A richer renderer or domain randomization is compared as a candidate modeling choice; neither is treated as evidence that the synthetic domain represents real public spaces.

Model verification asks whether software implements its declared equations/contracts. Model validation asks whether the model agrees with an appropriate reference within its supported domain. Application validity asks whether a stakeholder's intended use is supported. The foundation addresses only the first two as future research steps and explicitly excludes deployment validation.

## Run validity and terminal states

A valid completed run may end `SUCCEEDED`, `NEGATIVE` or `INCONCLUSIVE`. Invalid or operational terminal states are `INVALID`, `FAILED` and `CANCELLED`.

- `SUCCEEDED`: required artifacts and evaluation exist; it says nothing about which policy won.
- `NEGATIVE`: valid evidence refutes or fails to support the hypothesis.
- `INCONCLUSIVE`: valid execution cannot resolve the question under the accepted decision rule.
- `INVALID`: truth leakage, malformed/missing artifacts, evaluator compromise, unsupported domain or contract violation makes the scientific result unusable.
- `FAILED`: execution error prevented evaluation.
- `CANCELLED`: an owner, safety rule or resource limit stopped execution.

Never remove unfavorable, failed or cancelled attempts from resource accounting or attempt history. A retry is a new attempt under the same logical run and cannot overwrite a terminal bundle.

## Result bundle

An append-only bundle includes the accepted spec; source and model records; scenario and fidelity manifests; redacted observation inventory; baseline/candidate artifacts; evaluator release; raw outputs allowed by policy; diagnostics/failure traces; metrics with units/denominators/uncertainty; environment; resource use including failed attempts; lifecycle events; terminal state; and an exact local reproduction command once implemented.

Reports link both supporting and contradicting runs. Artifact versions remain human-readable and reviewable. A later integrity mechanism may use cryptographic digests for immutable run artifacts, but plan acceptance uses normal versions, source revisions and diffs.

## Independent evaluation and reproduction

The producer may run development self-checks but cannot change accepted scoring, privacy attacks, holdouts, invalidity rules or retained results. The evaluator fails closed and records its own version. An independent reviewer did not author the candidate and evaluates a frozen subject. An independent reproduction reruns the accepted bundle from documented inputs and reports differences; it is distinct from rerunning within the producer's session.

Software checks, scientific model validation, privacy review and usefulness review are separate evidence. A public preview requires an exact candidate and maintainer approval even if all local checks pass.

## Stop, redirect and scale rules

Stop the affected campaign when truth reaches a detector, a protected partition is exposed, an attack exceeds its declared boundary, benign confounders dominate the result, the fidelity domain is invalid, provenance is incomplete, or a resource/rights field is unallocated. Preserve evidence, identify impacted claims and choose `REPAIR`, `REDIRECT`, `DESCOPE`, `HOLD` or `TERMINATE`.

Do not respond by weakening thresholds, deleting negative runs, increasing agents, acquiring data, installing a model, buying compute or moving to real sensors. Those changes require a new accepted spec and any separately required human authority.
