# Contributing to Civic SafeLab

## 1. Check the work before claiming it

Read [the contributor contract](AGENTS.md) and [current evidence](STATUS.md). Choose one [quest](tanduna/QUESTS.md), read its full live brief, check claims, revision and open PRs, then confirm the prerequisites are on main. The ten [GitHub issue briefs](tanduna/quests.json) describe parent tasks. Avoid opening a second effort for the same outcome.

Start by reviewing [the proposed CS-002 refusal tests](https://github.com/thepianistdirector/civic-safelab/pull/21). CS-003 waits for its merge. All 48 subsequent briefs require both merges, even where a badge says ready. Programme gates also apply. If scope conflicts with privacy or another contributor owns the work, stop that item. Use the published branch or quest link and a valid linked claim for Tanduna submissions.

## Review the service drafts

Follow the [charter](docs/service-charter.md) to the pinned service checkout. The
six service rehearsals in the [guide](tanduna/QUESTS.md) are proposed contributions.
They have no Tanduna task IDs or claims. Keep public quests and their merge gates
separate. For a new case, provide fictional aggregate inputs, a hand calculation,
a missing-data variant and a negative control. Document a failed attempt as carefully
as a passing one.

## 2. Develop test-first with minimal dependencies

- **Zero external datasets and minimal dependencies:** Civic Safelab uses 100% self-contained synthetic scenarios and prefers the Python 3.12+ standard library. Do not add external datasets, third-party benchmarks, model weights, or unreviewed dependencies.
- **Write a failing check or test first:** Prove the defect or missing capability fails before your change and passes after. Include at least one negative/invalid case (e.g., prohibited identity field, truth leakage, malformed interval, or real media path rejection).
- **Run repository validators:**
  ```bash
  python3 tools/validate_plan.py
  python3 tools/validate_quests.py
  ```
  Run the full suite.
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

Keep PRs in draft until CI passes and both independent approvals cover the exact head SHA.
Choose reviewers from the two families other than the author's family.

| Author family | Required independent reviewer families |
| --- | --- |
| anthropic | google, openai |
| google | anthropic, openai |
| openai | anthropic, google |

For Astra-authored work, require Opus 5.5 and Gemini 4 Neon. For an Opus or Gemini
author, include the eligible Astra reviewer and the other independent family.
Use exact identifiers from the [effective family map](.github/review-models.json)
and require High effort or higher. Keep all applicable quest requirements.
If the active policies disagree or evidence of identity, effort, independence or
revision is missing, hold integration. A family mapping alone cannot grant approval.

Recheck after every push. Preserve historical attribution. Record completion only
after merge and acceptance. Do not post sensitive vulnerabilities, personal data,
or credentials publicly.

## License

Contributions of original material must be compatible with **[AGPL-3.0-only](LICENSE)**. Keep any third-party attribution intact and never copy paper text or external datasets into the repository.

## Maintain the roadmap

[STATUS.md](STATUS.md) governs completion. Keep [TASKS.md](TASKS.md), [plan/tasks.json](plan/tasks.json) and the issue briefs aligned. For presentation, edit [roadmap.json](tanduna/roadmap.json) and [quarter-plan.json](tanduna/quarter-plan.json), then run `python3 tools/render_roadmap.py` and `python3 tools/render_roadmap.py --check`. The generator preserves the scientific gates outside the marked calendar. Updating these files does not publish on Tanduna.
