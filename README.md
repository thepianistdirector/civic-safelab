# Civic Safelab

**Test public-safety sensing in synthetic worlds while measuring privacy and false alarms.**

Build a simulation-only testbed for safer public spaces that evaluates whether minimal, privacy-preserving signals can detect concrete emergencies. Simulated cameras, acoustic sensors and fictional people let researchers measure utility, false alarms and information leakage before anyone considers a real deployment.

Created and maintained by **Lucas Santana** ([thepianistdirector](https://github.com/thepianistdirector)). [Tanduna project](https://tanduna.com/p/civic-safelab) · [Public repository](https://github.com/thepianistdirector/civic-safelab)

> **Starting from zero.** This repository currently contains project design, architecture and a contributor plan. No simulator, application, autonomous research system or benchmark result has been implemented here. All 24 build tasks are planned. Proposed capabilities below describe what we want to build.

## Who this is for

Privacy researchers, responsible sensing engineers, public-interest technology teams and independent safety evaluators.

## First useful experiment

Simulate a fictional plaza with abstract moving actors and synthetic acoustic impulses. Compare raw-feature, coarse-event and fused-event detectors across emergency-like events and benign confounders. Measure false alarms per simulated hour, missed events, localization uncertainty and information retention. No camera or microphone captures a real person.

Software experiments make it possible to compare ideas repeatedly, inspect failures and share reproducible evidence without operating physical systems. They remain bounded by the quality and applicability of their models. A convincing visualization or agent report is not independent validation.

## What we want to build

### Synthetic public-space generator

Fictional geometry, procedurally generated people, accessibility variation, weather, lighting and density; ground-truth IDs remain inside the evaluator.

### Acoustic event laboratory

Synthetic gunshot-like impulses versus construction, fireworks-like and vehicle-like confounders, with echoes and sensor noise; study event evidence and uncertainty, not weapon capability.

### Privacy-preserving visual sensing

Compare silhouettes, occupancy grids and coarse motion/event features; raw rendering is a controlled synthetic baseline, not a product retention default.

### Event fusion and assistance

Study falls, collisions, crowd pressure and acoustic incidents with abstention and human-review simulation. Never infer criminal intent or individual suspiciousness.

### Privacy and fairness evaluation

Threat models, reconstruction/linkability probes, confounder coverage and worst-group synthetic error reporting. No identity database or cross-camera tracking.

## Architecture in one paragraph

Use a headless synthetic world and event clock, independent visual/acoustic renderers, simulated edge processors, an event-only message bus and an evaluator. The detector receives only its allowed sensor view; the evaluator alone sees synthetic truth and scenario labels. Ephemeral tracklets may support immediate event localization inside one scene but must expire and must not become persistent person identities. A policy gateway constrains storage and export. Begin with simple 2D geometry and analytic noise; add photorealistic rendering only when it changes a measured question.

Agents propose and interpret experiments; numerical engines and protected evaluators determine results. Every experiment retains its inputs, assumptions, source version, environment, resource budget and failure state.

## Build plan

| Wave | Outcome | Gate |
| --- | --- | --- |
| 1 | Event and privacy contract | The lab has measurable events and explicit prohibited data. |
| 2 | World and sensor models | Synthetic observations can be generated without exposing ground truth. |
| 3 | First privacy-utility comparison | One end-to-end experiment compares three sensing policies. |
| 4 | Adversarial evaluation | The system exposes privacy leaks and brittle safety claims. |
| 5 | Richer synthetic public spaces | Extensions add value without expanding surveillance scope. |
| 6 | Bounded experiment agents | Agents search sensing designs inside fixed privacy rules. |
| 7 | Local lab and safe execution | Researchers can inspect and reproduce results without capture capability. |
| 8 | Independent research preview | A privacy-focused testbed is ready for bounded research use. |

Read the [roadmap](ROADMAP.md), [24 contributor tasks](TASKS.md), [architecture](ARCHITECTURE.md), [experiment and evaluation contract](EXPERIMENTS.md), [sources and data policy](SOURCES.md) and [current state](STATUS.md). All waves are future work; a plan is not execution authorization.

## Scientific and operating boundaries

Synthetic people and sensors only. No real camera/microphone ingestion, face recognition, biometric templates, identity search, cross-camera person tracking, protected-trait inference, predictive policing, crime-risk scores or profiling of protests. Define physical events instead of vague strange behavior. No automated police dispatch or enforcement. Synthetic privacy tests support scoped claims only, never a guarantee of anonymity in reality.

Stop promotion if benign behavior causes disproportionate false alarms, privacy attacks recover disallowed information, or results rely on evaluator labels leaking into the detector. If synthetic-to-real validity is unknown, keep the result simulation-only. Reject requests to add real surveillance or individual suspicion scoring.

## Contribute

Start with [CONTRIBUTING.md](CONTRIBUTING.md). The next eligible work is the first benchmark/contract task. Implementation follows review of exact dependency choices and a maintainer-accepted bounded task. There are no install or runtime commands yet; do not interpret proposed paths or commands as an existing application.

## Related independent projects

- [Vital Rehearsal](https://github.com/thepianistdirector/vital-rehearsal): An open simulation laboratory for physiology, disease research and safer care workflows.
- [Grid Horizons](https://github.com/thepianistdirector/grid-horizons): Simulate better grids, transformers and energy systems before proposing physical changes.
- [Earth Rehearsal](https://github.com/thepianistdirector/earth-rehearsal): A software laboratory for cleaner water, less pollution and testable climate interventions.
- [Lean Model Lab](https://github.com/thepianistdirector/lean-model-lab): Find reproducible training and inference efficiency gains without hiding quality tradeoffs.
- [Research Continuum](https://github.com/thepianistdirector/research-continuum): A reproducible autonomous research system that turns hypotheses into independently checked experiments.

These repositories are independently buildable. Shared experiment formats are a design intention; there is no shared service or integration implemented today. Extract a common library only after two real implementations demonstrate the need.

## License

Original repository content is licensed under **AGPL-3.0-only**; see [LICENSE](LICENSE). Third-party data, models, papers and code retain their own terms and are not relicensed by this repository. No third-party dataset, model weights or upstream implementation is bundled in this initial planning release.
