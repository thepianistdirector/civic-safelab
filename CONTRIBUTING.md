# Contributing to Civic Safelab

Read [README.md](README.md), [STATUS.md](STATUS.md), the relevant [task](TASKS.md), [architecture](ARCHITECTURE.md) and [experiment contract](EXPERIMENTS.md). Project artifacts are in English. Lucas Santana is the maintainer and decides scope and source integration.

Choose one bounded task whose prerequisites are accepted. Before implementation, agree the actual base branch/commit, owned files, acceptance evidence, available commands and resource/permission limits. One primary owner handles a coherent change. Preserve other contributors' files and avoid speculative shared infrastructure.

The repository has one runnable foundation check: `python3 tools/validate_plan.py` validates the documentation task graph and local links using the Python standard library. It is not a simulator, detector, scientific evaluator or product runtime. The first implementation task creates the simulation skeleton and documents its setup/test commands; until then, there is no simulation to install or run. Referenced engines are candidates; do not install dependencies, download model weights or datasets, or start paid experiments without the corresponding task authority and exact dependency/data review.

Single-account local work is limited to reviewed built-ins and development fixtures. Do not execute untrusted candidate/agent code or protected-confirmation cases until the architecture's enforced filesystem, credential, device, network and resource-isolation gate has passed.

A contribution should contain a focused change, why it addresses the task, actual checks and failures, reproduction inputs, source/license notices and honest limitations. Unit checks prove local behavior; benchmark agreement and independent scientific interpretation require their own evidence. Never weaken a metric, tolerance, holdout or privacy boundary to make a result pass.

Synthetic people and sensors only. No real camera/microphone ingestion, face recognition, biometric templates, identity search, cross-camera person tracking, protected-trait inference, predictive policing, crime-risk scores or profiling of protests. Define physical events instead of vague strange behavior. No automated police dispatch or enforcement. Synthetic privacy tests support scoped claims only, never a guarantee of anonymity in reality.

Use ordinary GitHub changes for code and documentation, and the [Tanduna project](https://tanduna.com/p/civic-safelab) for project discussion and task coordination. Submitting a contribution does not authorize automatic merge, release, deployment or real-world action. Do not post sensitive vulnerabilities, personal data or credentials publicly; contact the maintainer through an appropriate private route if needed.

Contributions of original material must be compatible with [AGPL-3.0-only](LICENSE). Keep third-party licensing and attribution intact. Cite research precisely and avoid copying paper text or datasets into the repository without the applicable rights.
