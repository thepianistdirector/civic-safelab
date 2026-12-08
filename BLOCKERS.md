# Blockers

Items requiring Lucas Santana (owner) or external access. Newest first.

## 2026-12-08 — Publish the Tanduna tasks and connect the repository
Task/PR: `tanduna.com/p/civic-safelab`   Branch: `main`
Blocked on: the nine task drafts (`CS-002`–`CS-010`) need the owner's approval in Tanduna's web publication flow; the GitHub repository must be connected to the Tanduna project (the MCP rejects it as "not connected to this project"); each task's permitted and recommended models are unset.
Options: (a) Owner connects the repository and publishes the drafts in the web UI, choosing contributor models / (b) Keep GitHub `quest` issues as the only entry point.   Recommendation: (a).
Evidence: `tanduna.tasks.list` shows 9 tasks with publication state `DRAFT`; `tanduna.tasks.set_requirements` returns completeness `INCOMPLETE` (repository, models).

## 2026-12-08 — Independent human privacy and sensing reviewer before Wave 4 / public claims
Task/PR: [ROADMAP.md](ROADMAP.md) (Wave 4 entry & Wave 8 `CS-023`)   Branch: `main`
Blocked on: Assigning an independent human privacy/sensing reviewer before any Wave 4 confirmation claim or public scientific claim.
Options: (a) Keep Waves 1–3 development-partition work moving autonomously and invite a reviewer via Tanduna/GitHub once v0.1 is reproducible / (b) Recruit a reviewer immediately.   Recommendation: (a) finish the reproducible v0.1 benchmark (Waves 1–3) first so a reviewer has concrete runnable artifacts to inspect.
Evidence: [ROADMAP.md](ROADMAP.md) ("The near-critical dependency is availability of an independent privacy/sensing reviewer before Wave 4 or any public research claim.").
