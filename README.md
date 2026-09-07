# Civic Safelab

**A simulation-only research programme for measuring the privacy–utility tradeoffs of aggregate public-space hazard sensing.**

Civic Safelab is intended to test whether deliberately minimal, non-identifying synthetic sensor signals can detect physical events such as collisions, falls, crowd pressure and acoustic incidents in wholly fictional worlds. It studies event-level evidence, false alarms, missed events, uncertainty, retained information and abuse resistance. It does not study people, intent, criminality or real places.

Created and maintained by **Lucas Santana** ([thepianistdirector](https://github.com/thepianistdirector)). [Tanduna project](https://tanduna.com/p/civic-safelab) · [Public repository](https://github.com/thepianistdirector/civic-safelab)

> **Architecture foundation completed.** The three Wave 0 tasks are **DONE**: the architecture contract, outcome/dependency roadmap, and executable next-work packet with a standard-library plan validator. The original 24 scientific/build tasks remain **PLANNED**. No simulator, model integration, application, autonomous research runtime or scientific result is implemented. Acceptance and reproduced checks are recorded in [STATUS.md](STATUS.md).

## Product promise and boundary

The intended product is a local, reproducible synthetic laboratory for privacy researchers, responsible sensing engineers, public-interest technology teams and independent safety evaluators. A mature lab could support large scenario libraries and independent experiment programmes, but scale follows measured need and passed recovery, isolation and evaluation gates.

The product boundary is structural:

- every world, actor, sensor and event is generated inside a fictional coordinate system;
- detectors receive only versioned sensor observations, never world truth, scenario labels or actor identifiers;
- outputs concern aggregate event episodes and bounded space-time cells, never people or individual risk scores;
- the repository contains no real camera or microphone adapter, media-ingestion path, face/person identifier, watchlist, persistent tracklet, targeting logic, policing recommendation or dispatch integration;
- synthetic privacy measurements are scoped tests of the designed information flow, not anonymity guarantees and not evidence for real-world effectiveness.

Requests that cross this boundary require a different project and are rejected here rather than placed on a future backlog.

## First useful benchmark

The next build packet is documentation-only `CS-001`: define an observable event ontology and benign-confounder contract for a fictional plaza. It uses no external dataset, downloaded media, model or paid service. It must define event episodes, no-event scenes, an unknown/abstain outcome, matching rules, base-rate assumptions and error-cost categories without identity or intent labels. Numeric thresholds remain unset until that task supplies a stated rationale and maintainer review; no experiment may silently invent them.

After Waves 1–3, the first integrated experiment is intended to compare three policies on paired synthetic scenarios:

1. a controlled high-information synthetic baseline;
2. coarse occupancy/motion and acoustic-event features;
3. event-only multimodal fusion.

The evaluator would report event-level false alarms per simulated sensor-hour, misses, latency, aggregate localization uncertainty, abstention, retained bytes and duration, linkability/reconstruction probes and performance by declared synthetic conditions. It would report an error-cost vector and tradeoff frontier unless stakeholders later approve weights; it would not collapse harms into an invented universal score.

## Architecture in one paragraph

A versioned scenario generator creates evaluator-only `WorldTruth`. Independent sensor models transform that truth through geometry, occlusion, noise, quantization, latency and missingness into detector-readable `SensorObservation` bundles. Detectors emit aggregate `EventCandidate` records without actor identifiers. A protected evaluator alone joins candidates to truth, applies predeclared episode-matching and privacy probes, and publishes append-only result bundles that include failures and negative results. Agents may propose experiments but cannot read confirmation holdouts, edit accepted specifications or evaluators, extend resource limits, or publish findings. See [ARCHITECTURE.md](ARCHITECTURE.md).

## Programme

| Wave | Outcome | Current state |
| --- | --- | --- |
| 0 | Architecture and research-programme foundation | `DONE` |
| 1 | Event and privacy contract | `PLANNED` |
| 2 | World and sensor models | `PLANNED` |
| 3 | First privacy–utility comparison | `PLANNED` |
| 4 | Adversarial evaluation | `PLANNED` |
| 5 | Richer synthetic public spaces | `PLANNED` |
| 6 | Bounded experiment agents | `PLANNED` |
| 7 | Local lab and safe execution | `PLANNED` |
| 8 | Independent research preview | `PLANNED` |

Read the [architecture](ARCHITECTURE.md), [outcome roadmap](ROADMAP.md), [27 task contracts](TASKS.md), [experiment and evaluation contract](EXPERIMENTS.md), [primary sources and data policy](SOURCES.md) and [current state](STATUS.md). The machine-readable graph is [plan/tasks.json](plan/tasks.json). Validate navigation, IDs and dependency integrity with:

```bash
python3 tools/validate_plan.py
```

That command validates the plan; it does not run a simulation or establish scientific evidence.

## Scientific stop rules

Hold or terminate promotion when evaluator truth reaches a detector, confirmation cases have influenced candidate selection, prohibited fields appear, privacy probes exceed a predeclared boundary, benign confounders dominate false alarms, resource/provenance records are incomplete, or a result depends on an unsupported fidelity assumption. Preserve the failed or negative run as evidence. Domain randomization, photorealism or a successful synthetic benchmark does not close the synthetic-to-real gap.

## Contribute

Start with [CONTRIBUTING.md](CONTRIBUTING.md). Work only on an eligible task whose dependencies and authority are satisfied. Dependency adoption, data acquisition, paid compute, external review, publication, deployment and any physical-system connection remain separate decisions.

## Related independent projects

- [Vital Rehearsal](https://github.com/thepianistdirector/vital-rehearsal)
- [Grid Horizons](https://github.com/thepianistdirector/grid-horizons)
- [Earth Rehearsal](https://github.com/thepianistdirector/earth-rehearsal)
- [Lean Model Lab](https://github.com/thepianistdirector/lean-model-lab)
- [Research Continuum](https://github.com/thepianistdirector/research-continuum)

These repositories are independently buildable. Shared experiment formats are an architectural option, not an implemented service. Extract a shared library only after multiple implementations demonstrate a stable common contract.

## License

Original repository content is licensed under **AGPL-3.0-only**; see [LICENSE](LICENSE). Third-party data, models, papers and code retain their own terms. None is bundled in this foundation candidate.
