# Contributing to Civic Safelab

Welcome! Civic Safelab is an open-source, 100% synthetic research platform for measuring the privacy–utility tradeoffs of aggregate public-space hazard sensing. Start by reading [README.md](README.md), [AGENTS.md](AGENTS.md), [ROADMAP.md](ROADMAP.md), [STATUS.md](STATUS.md), and [ARCHITECTURE.md](ARCHITECTURE.md). All code, docs, issues, and commits are written in English. Lucas Santana ([thepianistdirector](https://github.com/thepianistdirector)) is the project owner.

## 1. Pick a quest

You can contribute either through **[Tanduna](https://tanduna.com/p/civic-safelab)** (quests `CS-002`–`CS-010` are saved there as tasks awaiting maintainer publication; use GitHub `quest` issues meanwhile) or directly via a **GitHub pull request**:

- Browse the machine-readable quest catalog in [tanduna/quests.json](tanduna/quests.json) or open GitHub issues labeled `quest`.
- New to the repo? Look for issues also labeled `good first issue` (start with `CS-002` in Wave 1; `CS-001` is done).
- Check the quest's `depends_on` list and [STATUS.md](STATUS.md) to make sure its prerequisites are satisfied before starting.
- Keep each PR focused on one bounded quest and its declared `scope_paths`. Preserve unrelated files and avoid speculative abstractions.

## 2. Develop test-first with minimal dependencies

- **Zero external datasets and minimal dependencies:** Civic Safelab uses 100% self-contained synthetic scenarios and prefers the Python 3.12+ standard library. Do not add external datasets, third-party benchmarks, model weights, or unreviewed dependencies.
- **Write a failing check or test first:** Prove the defect or missing capability fails before your change and passes after. Include at least one negative/invalid case (e.g., prohibited identity field, truth leakage, malformed interval, or real media path rejection).
- **Run repository validators:**
  ```bash
  python3 tools/validate_plan.py
  python3 tools/validate_quests.py
  ```
  Once `tests/` exists, run:
  ```bash
  PYTHONPATH=src python3 -m unittest discover -s tests -p "test_*.py" -v
  ```
- Every PR runs these checks automatically in GitHub Actions CI (`ubuntu-latest`).

## 3. Respect the structural privacy & safety boundaries

Every contribution must uphold these non-negotiable invariants:

- **Synthetic people, worlds, and sensors only.** No real camera/microphone ingestion, media loaders, URLs/streams, geographic coordinates, face recognition, biometric templates, identity search, persistent tracklets, protected-trait inference, predictive policing, crime-risk scores, protest profiling, or automated dispatch.
- **Truth isolation.** Detector-facing observations must never contain `WorldTruth`, actor handles, scenario labels, or confirmation partition data.
- **Honest scientific reporting.** Follow the claim classes in [EXPERIMENTS.md](EXPERIMENTS.md). Unresolved numeric thresholds stay `UNSET` until justified and reviewed. Never weaken a metric, tolerance, holdout, or privacy guard to make a check pass.
- **Isolation gate before untrusted code.** Local single-account runs cover reviewed built-ins on development fixtures only; untrusted agent code and confirmation partitions require the Wave 4 / Wave 6 isolation gate.

## 4. Open a focused PR

In your PR description, include:

1. Which quest/issue (`CS-XXX`) you are addressing and why.
2. Exact commands run and observed before/after output (never fabricate or imply unrun checks).
3. Known limitations, `UNSET` decisions, and explicit out-of-scope items.

Submitting a PR does not authorize automatic merge, release, deployment, or real-world action. Do not post sensitive vulnerabilities, personal data, or credentials publicly.

## License

Contributions of original material must be compatible with **[AGPL-3.0-only](LICENSE)**. Keep any third-party attribution intact and never copy paper text or external datasets into the repository.
