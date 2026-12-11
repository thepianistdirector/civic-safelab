# Which evidence may cross the boundary?

**CS-002 · MODEL ASSUMPTION** · [Manifest](privacy-policy-v0.1.schema.json) · [Examples](privacy-policy-examples-v0.1.json) · [Event contract](../benchmarks/plaza-event-contract-v0.1.md)

Run `python3 docs/privacy/rulebook.py` from the checkout with Python 3.12. It checks three field inventories and explains each expected refusal. For example, a coarse declaration requesting `synthetic_grid_frame` fails even when it promises immediate disposal. A successful declaration returns `SPEC_ONLY`. It authorizes no experiment, retention or export.

## Minimize before reading

The JSON file is a versioned rules manifest. Each declaration has exactly five keys. Choose one tier, give a nonempty list of exact field names in `read`, leave `retain` empty, list proposed summary artifacts in `export` and set `disposal` to `discard_after_window`. Inventories are flat and unique. Unknown keys, aliases, nested values, evaluator fields and undeclared artifacts fail closed. Refusals omit supplied values. The checker covers declarations only. Observation typing, provenance, actual disposal and policy isolation need separate evidence.

| Tier | Minimum useful input | What stays out |
| --- | --- | --- |
| `raw_synthetic_baseline` | Controlled synthetic numerical frames inside one protected window | Real signals, external data and any export of frames |
| `coarse_features` | Declared buckets of occupancy, motion or acoustic energy and timing | Exact counts, detailed frames and trajectories |
| `event_only_fusion` | Valid aggregate candidates from CS-001 | Grids, raw observations and truth |

Read only necessary fields from the manifest. Record identifiers must be local to an observation or event. Disassociability requires no person key, no individual inference and no cross-window person memory. Aggregation alone offers no anonymity guarantee.

## Lifecycle and privacy budget

The trusted generator confines truth and labels to rendering and the independent evaluator. A policy sees only its released observations. Only the evaluator may join outcomes to truth. Confirmation sets stay sealed. See the [isolation gate](../../ARCHITECTURE.md) and [claim classes](../../EXPERIMENTS.md).

Inventory fields and serialized bytes at creation, transformation and disposal. Drop working buffers at the end of a window. Record expiry and check that caches, scratch data and logs are unreadable after disposal, including failure and cancellation paths. Keep sanitized failure reasons and input digests separately. Refuse export on missing disposal evidence, undeclared files or unreviewed contents. Only aggregate metrics and limitations summaries may be proposed. A permitted name cannot certify contents.

Retention ticks, bytes, spatial granularity, bucket settings and attack advantage limits remain **UNSET** pending reviewed modeling choices, observed sizes and independent controls. An unresolved required limit blocks the run. There is no differential privacy claim.

The separate `development_example` is a paper exercise. Whole counts 0–99 in groups of ten make loss of the last digit visible. Sixteen windows bound a small hand-checkable example. These limits govern only that exercise. It retains and exports no input fields. Never use its numbers as thresholds for a benchmark.

## Threats and review controls

| Source | Failure to check |
| --- | --- |
| ADV-CURIOUS-RESEARCHER | Combining summaries reveals details intentionally removed from each. |
| ADV-MALICIOUS-CANDIDATE | A proposed policy asks for labels or an undeclared side input. |
| ADV-COMPROMISED-ADAPTER | A new field carries a handle, media reference or hidden answer. |
| ADV-ARTIFACT-RECIPIENT | A package exposes protected records, paths or raw frames. |
| ADV-OPERATOR-MISCONFIG | Disposal is skipped or a protected partition becomes readable. |

These are proposed checks. Register access, prior knowledge, resource budget, baseline and success measure before evaluation.

- **PROBE-TRUTH-LEAK** · Require refusal of planted truth fields and canaries at every release boundary.
- **PROBE-RECONSTRUCTION** · A recipient with approved summaries and the public bucket rule might recover finer aggregate counts. Compare aggregate error against a prior-only control.
- **PROBE-LINKABILITY** · A recipient of two redacted aggregate windows might distinguish a shared synthetic condition. Compare paired-window advantage with shuffled controls. No person linkage, presence tests or path recovery.
- **PROBE-RETENTION-EXPORT** · Reconcile the lifecycle inventory and test refusal of a planted extra artifact or stale buffer.

Keep unsuccessful controls, unresolved thresholds and negative outcomes. Stop promotion for any leak, contamination, unverified isolation, missing control or budget breach. No real people, devices, maps, identity, policing, dispatch or field use.
