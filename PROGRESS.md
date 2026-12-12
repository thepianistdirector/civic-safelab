# Progress

Last updated 2026-12-12. Entries below record history at the time of each change.

## Completed

- **Wave 0 (`CS-F01`, `CS-F02`, `CS-F03`):** Architecture contract, 9-wave outcome/dependency roadmap, 27 task contracts, and standard-library plan validator accepted on `main` (`6a5cab9`). See [STATUS.md](STATUS.md).
- **Owner strategic alignment & ambition directive (2026-12-08):** Recorded 12-month ambitious vision (full Waves 1–8 zero-surveillance proving ground with quarterly Q1–Q4 shipping arc), target audience (privacy researchers, responsible sensing engineers, safety auditors), v0.1 release proof (Waves 1–3 fictional-plaza 3-policy comparison), strict out-of-scope boundary (100% self-contained synthetic scenarios, zero external datasets, minimal dependencies), and public-repo GitHub Actions CI directive (`runs-on: ubuntu-latest`). See [AGENTS.md](AGENTS.md) and [ROADMAP.md](ROADMAP.md).
- **License detection verified:** GitHub API detects `AGPL-3.0` on `LICENSE` verbatim (no edits needed).
- **T1 (`PR #3`, merged `2aa3268`):** Added GitHub Actions CI workflow (`.github/workflows/ci.yml` on `ubuntu-latest`) and `.github/review-models.json`.
- **T2 (`PR #14`, merged `49c75b6`):** Contributor-readiness & ambitious 12-month vision package (`AGENTS.md`, `ROADMAP.md`, `README.md`, `CONTRIBUTING.md`, `PROGRESS.md`, `BLOCKERS.md`, 10 Tanduna quests in `tanduna/quests.json` linked to GitHub issues #4–#13, and `tools/validate_quests.py`).
- **Wave 1 — `CS-001` (`PR #15`, merged `f32963a`):** Fictional-plaza event & benign-confounder contract (`docs/benchmarks/plaza-event-contract-v0.1.md`, schema with strict field/type allowlists, valid/invalid synthetic fixtures, and stdlib contract tests in `tests/test_event_contract.py`), including an observable acoustic-impulse envelope and a per-output-stream exposure clock. All unresolved thresholds remain visibly `UNSET`. Reviewed by Opus 5.5 (R1) and GPT-6.2 Astra (R1–R4); Gemini 4 Neon reviews it after its quota resets.
- **Tanduna page (2026-12-08):** Project story (vision, quarterly roadmap, status, how to contribute) saved on `tanduna.com/projects/civic-safelab`; quests `CS-002`–`CS-010` saved as task drafts with acceptance criteria, scope paths, commands and verification requirements, awaiting maintainer publication.

## Reconciliation on December 11

[PR #18](https://github.com/thepianistdirector/civic-safelab/pull/18) and [PR #19](https://github.com/thepianistdirector/civic-safelab/pull/19) documented the previous publication. At `12ed7b0f`, [Tanduna](https://tanduna.com/projects/civic-safelab) showed two prerequisite quests and 48 replacements in six dated waves. All 50 were unclaimed and none complete. The previous 52 remain cancelled. The project story and quarter text still describe earlier counts.

The December 8 maintainer pause ended with the new implementation brief. [PR #1](https://github.com/thepianistdirector/civic-safelab/pull/1) is a separate open contribution. [PR #16](https://github.com/thepianistdirector/civic-safelab/pull/16) closed without merging. Start with CS-002, then CS-003 after merge. Neither a planning review nor a draft PR completes a quest.

The two original briefs pin `787e47a`. The subsequent changes through `12ed7b0f` cover documentation and assets. Recheck main before work. CS-003-A and CS-016-A appeared available despite explicit merge prerequisites in their briefs.

## Submitted for review

The [rulebook draft](https://github.com/thepianistdirector/civic-safelab/pull/21) checks proposed field inventories. The [aggregate review draft](https://github.com/thepianistdirector/civic-safelab/pull/22) builds on it to show a bounded arithmetic decision and two hard refusals. They carry no Tanduna claim or completion. The scenario skeleton remains blocked on the privacy merge.

## Service rehearsal drafts

The [service proposal](docs/service-charter.md) links to a stack of maintainer drafts.
They cover the obligation ledger (#23), comparison (#24), appeal (#25), exchange (#26),
local protocol (#27), cross-community replay (#28) and browser rehearsal (#29).
None establishes completion of a Tanduna quest, an independent replication or the
year-one target. Existing programme tasks and accepted status remain unchanged.

## Tracking

- Programme tracking issue: https://github.com/thepianistdirector/civic-safelab/issues/2
