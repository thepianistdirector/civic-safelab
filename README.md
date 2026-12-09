# Civic Safelab

**The open-source proving ground for zero-surveillance public-space hazard sensing—measuring how little information is needed to detect physical emergencies while testing whether specified adversaries can reconstruct or link synthetic actors across events in wholly synthetic worlds.**

Public spaces face a broken binary: deploy invasive mass-surveillance camera and audio networks on vendor promises, or accept zero automated detection for falls, collisions, and crowd-crush emergencies. Civic Safelab is a local, reproducible, 100% synthetic research platform built for privacy researchers, responsible sensing engineers, and independent safety auditors to falsify surveillance-heavy claims and map the privacy–utility frontier—without a single real camera, microphone, person, or external dataset.

Created and maintained by **Lucas Santana** ([thepianistdirector](https://github.com/thepianistdirector)). [Tanduna project](https://tanduna.com/p/civic-safelab) · [Public repository](https://github.com/thepianistdirector/civic-safelab) · [Contributor quests](tanduna/quests.json) · [Agent & contributor contract](AGENTS.md)

> **Current status (2026-12-08):** **Wave 0 (`DONE`)** established the architecture contract, 9-wave roadmap, 27 task contracts, and standard-library plan validator. **Wave 1 (`IN_PROGRESS`)** has completed `CS-001` (fictional-plaza event & benign-confounder contract under `docs/benchmarks/`); **`CS-002`** (privacy threat model) and **`CS-003`** (deterministic scenario skeleton) are next toward the `v0.1` fictional-plaza 3-policy benchmark (Q1) and the full `v1.0` local synthetic lab (Q4). No simulator runtime or scientific result is claimed yet. See [STATUS.md](STATUS.md) and [PROGRESS.md](PROGRESS.md).

## In 30 seconds

- **What it is:** a free, open lab on your own computer for testing safety sensing in made-up public spaces. Fictional people walk through a fictional plaza; falls, collisions and crowd crushes are scripted; the privacy-preserving sensing designs under test report only coarse numbers, compared against a controlled high-detail synthetic baseline.
- **Who it is for:** privacy researchers, responsible sensing engineers and independent safety auditors.
- **What changes for them:** instead of trusting a vendor, they can measure how little information is needed to catch an emergency, how many false alarms a design raises, and what an attacker could learn about passers-by, all before a single real sensor is bought.
- **How to help today:** pick a published quest on [Tanduna](https://tanduna.com/projects/civic-safelab/roadmap) (start with `CS-002`, the privacy rulebook), write a failing test first, and open one focused PR. All 54 of this quarter's small Python standard-library quests are now published in six two-week waves (Dec 8 to Mar 1); the grouping, task ids and dependencies are in [tanduna/quarter-plan.json](tanduna/quarter-plan.json).

## This quarter (Q1 · Dec 2026–Feb 2027)

| Wave | Dates | Outcome |
| --- | --- | --- |
| 1 | Dec 8–21 | A repeatable plaza anyone can run |
| 2 | Dec 22–Jan 4 | People move and emergencies happen |
| 3 | Jan 5–18 | Microphones and cameras that cannot identify |
| 4 | Jan 19–Feb 1 | Coarse views and the first detectors |
| 5 | Feb 2–15 | Combining alerts and scoring them honestly |
| 6 | Feb 16–Mar 1 | The first full comparison (`v0.1`) |

These are two-week delivery waves inside programme Waves 1–3 (table below). The 5-year, 3-year and 12-month horizons and all four quarters are in [ROADMAP.md](ROADMAP.md) and [tanduna/roadmap.json](tanduna/roadmap.json).

## 12-month vision

By December 2027, running one command in Civic Safelab lets any researcher or auditor generate deterministic multi-space synthetic environments (plazas, transit concourses, dense corridors), benchmark minimal sensing policies under strict truth isolation, attack them with automated reconstruction and cross-event linkability adversaries, search the Pareto frontier with bounded privacy-aware agents, visually inspect misses and abstentions in an accessible local replay workbench, and export a tamper-evident **Privacy–Utility Evidence Bundle** reproducible from scratch. See the full quarterly shipping plan (Q1–Q4) in [ROADMAP.md](ROADMAP.md).

## Product promise and hard boundaries

The product boundary is structural and permanent:

- every world, actor, sensor and event is generated from 100% self-contained synthetic models in fictional local coordinates—**no external datasets or third-party benchmarks**;
- detectors receive only versioned `SensorObservation` bundles, never `WorldTruth`, scenario labels or actor identifiers;
- outputs concern aggregate physical event episodes (`EventCandidate`) and `UNKNOWN`/abstention over bounded space-time regions, never people or individual risk scores;
- the repository contains no real camera or microphone adapter, media-ingestion path, face/person identifier, biometric template, watchlist, persistent tracklet, intent/suspicion scoring, policing recommendation or dispatch integration;
- synthetic privacy measurements are scoped tests of the designed information flow, not anonymity guarantees and not evidence for real-world effectiveness.

Requests that cross this boundary require a different project and are rejected here rather than placed on a future backlog.

## How to run

Civic Safelab is Python standard-library-first with minimal dependencies. Today you can validate the entire 9-wave plan graph and the Tanduna contributor quests locally with Python 3.12+:

```bash
python3 tools/validate_plan.py
python3 tools/validate_quests.py
```

Once Wave 1 code lands (`CS-001`–`CS-003`), run the test suite with:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p "test_*.py" -v
```

These commands currently validate the plan and quest contracts; they do not yet run a simulation or establish scientific evidence.

## First release (`v0.1`, Waves 1–3)

The first Wave 1 packet `CS-001` (observable event ontology and benign-confounder contract for a fictional plaza, [docs/benchmarks/plaza-event-contract-v0.1.md](docs/benchmarks/plaza-event-contract-v0.1.md)) is **DONE**; the next eligible packet is `CS-002` (privacy threat model), followed by `CS-003` (deterministic synthetic scenario skeleton). Completing Waves 1–3 ships `v0.1`: one reproducible end-to-end fictional-plaza experiment comparing three policies on paired synthetic scenarios:

1. a controlled high-information synthetic baseline;
2. coarse non-identifying occupancy/motion and acoustic-event features;
3. event-only multimodal fusion.

The evaluator reports event-level false alarms per simulated sensor-hour, misses, latency, aggregate localization uncertainty, abstention, retained bytes and duration, linkability/reconstruction probes, and performance by declared synthetic conditions as a tradeoff vector—never collapsing harms into an invented universal score.

## Architecture in one paragraph

A versioned scenario generator creates evaluator-only `WorldTruth`. Trusted sensor renderers transform that truth through geometry, occlusion, noise, quantization, latency and missingness into detector-readable `SensorObservation` bundles. Detectors emit aggregate `EventCandidate` records without actor identifiers. A protected evaluator alone joins candidates to truth, applies predeclared episode-matching and privacy probes, and publishes append-only result bundles that include failures and negative results. Agents may propose experiments inside fixed budgets but cannot read confirmation holdouts, edit accepted specifications or evaluators, extend resource limits, or publish findings. See [ARCHITECTURE.md](ARCHITECTURE.md).

## Programme

| Wave | Outcome | Current state |
| --- | --- | --- |
| 0 | Architecture and research-programme foundation | `DONE` |
| 1 | Event and privacy contract | `IN_PROGRESS` |
| 2 | World and sensor models | `PLANNED` |
| 3 | First privacy–utility comparison | `PLANNED` |
| 4 | Adversarial evaluation | `PLANNED` |
| 5 | Richer synthetic public spaces | `PLANNED` |
| 6 | Bounded experiment agents | `PLANNED` |
| 7 | Local lab and safe execution | `PLANNED` |
| 8 | Independent research preview | `PLANNED` |

Read the [architecture](ARCHITECTURE.md), [outcome roadmap](ROADMAP.md), [27 task contracts](TASKS.md), [experiment and evaluation contract](EXPERIMENTS.md), [primary sources and data policy](SOURCES.md), [current state](STATUS.md), [live progress](PROGRESS.md), [blockers](BLOCKERS.md), and [agent contract](AGENTS.md). The machine-readable task graph is [plan/tasks.json](plan/tasks.json) and the contributor quest catalog is [tanduna/quests.json](tanduna/quests.json).

## Scientific stop rules

Hold or terminate promotion when evaluator truth reaches a detector, confirmation cases have influenced candidate selection, prohibited fields appear, privacy probes exceed a predeclared boundary, benign confounders dominate false alarms, resource/provenance records are incomplete, or a result depends on an unsupported fidelity assumption. Preserve the failed or negative run as evidence. Domain randomization, photorealism or a successful synthetic benchmark does not close the synthetic-to-real gap.

## How to contribute (Tanduna or GitHub PR)

We welcome privacy researchers, sensing engineers, auditors, and open-source Python contributors—human or agent-assisted:

1. **Via Tanduna:** Visit [tanduna.com/p/civic-safelab](https://tanduna.com/p/civic-safelab). Its page carries this roadmap, and the open quests `CS-002`–`CS-010` from [tanduna/quests.json](tanduna/quests.json) are saved there as tasks awaiting maintainer publication; until they are published, pick up the matching GitHub `quest` issues.
2. **Via GitHub PR:** Browse open issues labeled `quest` (start with the `good first issue` `CS-002`; `CS-001` is done), read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md), write a failing test or check first, and open a focused PR against `main`.

Every PR runs automated checks in GitHub Actions CI (`python3 tools/validate_plan.py`, `python3 tools/validate_quests.py`, and `unittest` once `tests/` exists).

## Related independent projects

- [Vital Rehearsal](https://github.com/thepianistdirector/vital-rehearsal)
- [Grid Horizons](https://github.com/thepianistdirector/grid-horizons)
- [Earth Rehearsal](https://github.com/thepianistdirector/earth-rehearsal)
- [Lean Model Lab](https://github.com/thepianistdirector/lean-model-lab)
- [Research Continuum](https://github.com/thepianistdirector/research-continuum)

These repositories are independently buildable. Shared experiment formats are an architectural option, not an implemented service. Extract a shared library only after multiple implementations demonstrate a stable common contract.

## License

Original repository content is licensed under **AGPL-3.0-only**; see [LICENSE](LICENSE). Third-party data, models, papers and code retain their own terms. None is bundled in this repository.
