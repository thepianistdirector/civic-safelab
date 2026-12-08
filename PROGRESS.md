# Progress

Last updated: 2026-12-08.

## Completed

- **Wave 0 (`CS-F01`, `CS-F02`, `CS-F03`):** Architecture contract, 9-wave outcome/dependency roadmap, 27 task contracts, and standard-library plan validator accepted on `main` (`6a5cab9`). See [STATUS.md](STATUS.md).
- **Owner strategic alignment & ambition directive (2026-12-08):** Recorded 12-month ambitious vision (full Waves 1–8 zero-surveillance proving ground with quarterly Q1–Q4 shipping arc), target audience (privacy researchers, responsible sensing engineers, safety auditors), v0.1 release proof (Waves 1–3 fictional-plaza 3-policy comparison), strict out-of-scope boundary (100% self-contained synthetic scenarios, zero external datasets, minimal dependencies), and public-repo GitHub Actions CI directive (`runs-on: ubuntu-latest`). See [AGENTS.md](AGENTS.md) and [ROADMAP.md](ROADMAP.md).
- **License detection verified:** GitHub API detects `AGPL-3.0` on `LICENSE` verbatim (no edits needed).
- **T1 (`PR #3`, merged `2aa3268`):** Added GitHub Actions CI workflow (`.github/workflows/ci.yml` on `ubuntu-latest`) and `.github/review-models.json`.
- **T2 (`PR #14`, merged `49c75b6`):** Contributor-readiness & ambitious 12-month vision package (`AGENTS.md`, `ROADMAP.md`, `README.md`, `CONTRIBUTING.md`, `PROGRESS.md`, `BLOCKERS.md`, 10 Tanduna quests in `tanduna/quests.json` linked to GitHub issues #4–#13, and `tools/validate_quests.py`).
- **Wave 1 — `CS-001` (`PR #15`, merged `f32963a`):** Fictional-plaza event & benign-confounder contract (`docs/benchmarks/plaza-event-contract-v0.1.md`, schema with strict field/type allowlists, valid/invalid synthetic fixtures, and stdlib contract tests in `tests/test_event_contract.py`), including an observable acoustic-impulse envelope and a per-output-stream exposure clock. All unresolved thresholds remain visibly `UNSET`. Reviewed by Opus 5.5 (R1) and GPT-6.2 Astra (R1–R4); Gemini 4 Neon reviews it after its quota resets.
- **Tanduna page (2026-12-08):** Project story (vision, quarterly roadmap, status, how to contribute) saved on `tanduna.com/p/civic-safelab`; quests `CS-002`–`CS-010` saved as task drafts with acceptance criteria, scope paths, commands and verification requirements, awaiting maintainer publication.

## Paused maintainer work (owner scope rule, 2026-12-08)

The owner limited the maintainer agent's work in this phase to the roadmap, the Tanduna page and one initial task (`CS-001`); the agent starts no further tasks itself until he says so. This pause does not apply to contributors: open quests remain open to claim, and PRs are reviewed when the owner resumes maintainer work.

- **`CS-002`:** open for contributors now as quest issue #5 (good first issue). A reference draft lives on branch `task/T4-cs002-privacy-threat-model` (closed PR #16).
- **Community PR #1 (`adamholter`):** plan-validator hardening; applies cleanly to `main`, awaiting the owner's go-ahead for review and merge.

## Next up (Wave 1 — v0.1 critical path)

1. **`CS-002`:** Write the privacy threat model (`docs/privacy/threat-model-v0.1.md` and machine-readable policy/retention contract).
2. **`CS-003`:** Build the deterministic synthetic scenario skeleton (`src/civic_safelab/`, `scenarios/`, `tests/`) with strict rejection of real media, URLs, device handles, and identity/truth fields.

## Tracking

- Programme tracking issue: https://github.com/thepianistdirector/civic-safelab/issues/2
