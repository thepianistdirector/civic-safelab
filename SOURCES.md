# Sources, candidate tools and data policy

Primary papers and official specifications inspected for the Wave 0 foundation on 2026-09-07. Each source supports only the bounded use stated here. A citation does not prove an integration, endorse Civic Safelab, supply benchmark data or establish effectiveness in real public spaces.

## Privacy and risk engineering

| Direct source | Bounded architectural use | Limit |
| --- | --- | --- |
| NIST, [NISTIR 8062: An Introduction to Privacy Engineering and Risk Management in Federal Systems](https://doi.org/10.6028/NIST.IR.8062) (2017) | Frames privacy as a system property and motivates observable predictability, manageability and disassociability plus analysis of data actions and problems. | Introductory federal guidance; it does not certify this architecture or turn synthetic tests into privacy guarantees. |
| NIST, [Privacy Framework 1.0](https://www.nist.gov/document/nist-privacy-frameworkv10pdf) (2020) | Supports mapping the complete data lifecycle—collection/generation, transformation, use, disclosure, retention and disposal—and selecting controls by context. | Voluntary and context-dependent; the project must define its own tests and affected parties. |
| Stadler, Oprisanu and Troncoso, [Synthetic Data – Anonymisation Groundhog Day](https://www.usenix.org/conference/usenixsecurity22/presentation/stadler), USENIX Security 2022 | Primary empirical evidence against treating synthetic data publication as automatic anonymity; motivates registered inference/linkage attacks for any future generator trained on external data. | Studied selected generative models/datasets and publishing attacks; it is not a measured result for Civic Safelab's wholly generated worlds. |

## Evaluation integrity, uncertainty and artifacts

| Direct source | Bounded architectural use | Limit |
| --- | --- | --- |
| NIST, [AI Risk Management Framework 1.0](https://doi.org/10.6028/NIST.AI.100-1) (2023) | Supports documented test sets/methods, uncertainty, limits of generalizability, risk-sensitive error measurement and independent review to reduce conflicts of interest. | Voluntary, general-purpose framework; it does not set this lab's thresholds or validate a model. NIST reports that AI RMF 1.0 is under revision, so later work must check the current version. |
| Dwork et al., [The Reusable Holdout: Preserving Validity in Adaptive Data Analysis](https://doi.org/10.1126/science.aaa9375), *Science* 349(6248), 2015; author record and related paper at [Harvard](https://dwork.seas.harvard.edu/publications/preserving-statistical-validity-adaptive-data-analysis) | Primary basis for treating repeated adaptive access to holdouts as a validity risk and for separating selection from confirmation. | Its differential-privacy-based methods are not implemented here; the architecture adopts the narrower separation/access-accounting lesson. |
| ACM, [Artifact Review and Badging, current policy](https://www.acm.org/publications/policies/artifact-review-and-badging-current) | Supports distinguishing documented/exercisable artifacts from results obtained by an independent team. | ACM publication policy, not a Civic Safelab review result or requirement to pursue a badge. |
| W3C, [PROV-DM: The PROV Data Model](https://www.w3.org/TR/prov-dm/) (2013 Recommendation) | Supplies a direct reference for entity/activity/agent provenance and derivation relationships used in the minimal run record. | The foundation borrows a small conceptual subset in JSON; it does not claim PROV conformance or add RDF/OWL dependencies. |

## Simulation and domain gap

| Direct source | Bounded architectural use | Limit |
| --- | --- | --- |
| Tobin et al., [Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World](https://doi.org/10.48550/arXiv.1703.06907) (IROS 2017) | Primary example that randomized synthetic rendering supported transfer for a specific object-localization/manipulation setup; motivates treating randomization as a testable intervention. | A narrow robotics result. It does not support transfer for public-space sensing, privacy, acoustics, crowds or Civic Safelab. |
| Eclipse SUMO, [official documentation](https://sumo.dlr.de/docs/index.html) | Candidate reference for a later, version-reviewed synthetic transport/mobility adapter. | Not adopted, installed or approved; it supplies no identity/crime labels and does not establish detector validity. |

## Architecture choices, not externally established facts

Integer logical ticks, half-open intervals, the local 2D frame, event matching, fidelity profiles, artifact schemas, error-cost vectors and lifecycle states are Civic Safelab design decisions. Their correctness must be tested in implementation. Event thresholds, base rates, privacy attack boundaries, sample sizes, cost weights and resource limits remain task-specific decisions; no source above silently supplies them.

## Dependency and data admission

Before adopting any dependency, engine, dataset, model or weights, record the exact official release/source, license, maintenance/advisory state, runtime and transitive dependencies, safe loading behavior, telemetry/network use, storage/compute cost, alternatives and rollback. Installation, download and paid access require their own authority.

For every external input, record provenance, permitted use and transformation, attribution, redistribution, access requirements, geographic/population/time coverage, uncertainty, missing variables and linkage to derived artifacts. Public availability does not imply reuse rights. Reject unclear or incompatible terms. Do not relabel real records as synthetic.

The first `CS-001` packet uses only original prose and wholly synthetic examples, so it needs no external dataset rights decision. Any source-inspired benchmark threshold must cite the exact rationale and applicability; otherwise the field remains `UNSET` and execution is blocked.

## Evidence limits

Official documentation establishes a tool or framework's stated scope. Primary papers establish results only under their studied conditions. Civic Safelab model cards, contract tests, benchmarks, independent reproduction and qualified human review must establish local evidence. A successful synthetic experiment remains a simulation result and never authorizes surveillance, deployment, dispatch or policy action.
