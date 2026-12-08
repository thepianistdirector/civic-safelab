# Fictional Plaza Event and Benign-Confounder Contract (`v0.1`)

- **Task:** `CS-001` (Wave 1 — Event and privacy contract)
- **Contract ID:** `plaza-event-contract-v0.1`
- **Machine-readable schema:** [plaza-event-contract-v0.1.schema.json](plaza-event-contract-v0.1.schema.json)
- **Synthetic valid & invalid examples:** [plaza-event-examples-v0.1.json](plaza-event-examples-v0.1.json)
- **Status:** Specification contract (`MODEL ASSUMPTION` / `SOURCE FACT` boundaries per [EXPERIMENTS.md](../../EXPERIMENTS.md)); no simulator execution or real-world validity is claimed.

## 1. Scope and non-goals

This contract defines the observable physical event ontology, benign confounders, no-event exposure, abstention rules, matching structure, base-rate assumptions, error-cost categories, evaluator-only truth fields, and unresolved threshold decisions for Civic Safelab's first synthetic benchmark: a fictional public plaza in a right-handed 2D local metric coordinate frame.

**In scope:**
- Wholly synthetic physical hazard episodes occurring in fictional local space-time regions.
- Benign physical confounders that resemble hazard signatures in coarse visual or acoustic channels.
- Explicit no-event exposure intervals and `UNKNOWN`/abstention outcomes.
- Strict schema separation between evaluator-only `event_episode` records (`WorldTruth`) and detector-emitted `event_candidate` records (`EventCandidate`).

**Explicit non-goals (permanent exclusions):**
- No external datasets, third-party benchmarks, real camera/microphone feeds, geographic coordinates (`gps_lat`/`gps_lon`), or real infrastructure layouts.
- No person identity, biometric templates, persistent actor tracklets, demographic attributes, or protected-trait inference.
- No intent, criminality, threat, suspiciousness, or individual risk scoring.
- No policing advice, targeting, or automated emergency dispatch.

## 2. Event episode records

Every event record belongs to one of two disjoint record kinds:

1. **`event_episode` (evaluator-only):** Authoritative synthetic ground truth inside `WorldTruth`. Never readable by candidate detectors, proposal agents, or public reports.
2. **`event_candidate` (detector-facing output):** Aggregate detection output emitted by a sensing or fusion policy. Must pass a strict schema allowlist rejecting all evaluator-only and prohibited fields.

| Field | Kind | Type & Contract |
| --- | --- | --- |
| `record_kind` | Both | `"event_episode"` or `"event_candidate"` |
| `record_id` | Both | Non-empty run-local record identifier (never an actor ID) |
| `event_class` | Both | One of `FALL`, `COLLISION`, `CROWD_PRESSURE`, `ACOUSTIC_IMPULSE`, `NO_EVENT`, `UNKNOWN` |
| `start_tick` | Both | Non-negative integer; start-inclusive logical tick |
| `end_tick` | Both | Integer strictly greater than `start_tick`; end-exclusive logical tick `[start_tick, end_tick)` |
| `tick_duration_seconds` | Both | Positive number declaring logical tick step size |
| `region` | Both | Object with `frame_id` (non-empty fictional frame ID), `units` (`"metres"`), `bounds_m` (`[x_min, y_min, x_max, y_max]` with `x_max > x_min`, `y_max > y_min`), and optional `uncertainty_m` |
| `abstention_reason` | Required when `event_class == "UNKNOWN"` | Enumerated reason code (Section 5) |
| `confidence` | `event_candidate` only | Number in `[0.0, 1.0]` |
| `evidence_channel` | `event_candidate` only | Non-empty string naming policy/modality channel (e.g., `"acoustic_coarse"`, `"visual_coarse"`, `"event_fusion"`) |
| `review_needed` | `event_candidate` optional | Boolean flag indicating conflicting modalities or ambiguity requiring human review |
| `world_truth_id`, `partition_role`, `generation_explanation`, `actor_handles`, `confounder_type` | `event_episode` only | Strictly evaluator-only (Section 10) |

Both record kinds and the nested `region` object are **strict allowlists** (`allowed_record_fields` and `allowed_region_fields` in the schema): any field not listed above, at any level, fails closed as `INVALID`. Field names match exactly (a mixed-case duplicate such as `World_Truth_ID` is undeclared), and every field must carry the type stated above (`uncertainty_m` a non-negative number, `review_needed` a boolean, `actor_handles` a list of non-empty strings).

## 3. Observable physical criteria

Every hazard class is defined solely by aggregate, observable physical kinematics or acoustic energy in the fictional plaza—never by actor intent or identity:

| `event_class` | Observable physical definition (`MODEL ASSUMPTION`) | Excluded interpretations |
| --- | --- | --- |
| `FALL` | Rapid downward height/posture transition of a synthetic actor silhouette or footprint followed by sustained near-zero horizontal displacement inside a bounded plaza region. | Never classifies medical diagnosis, intoxication, or intent. |
| `COLLISION` | Converging trajectories of two or more synthetic moving bodies (actors or synthetic plaza micro-vehicles/obstacles) resulting in abrupt momentum discontinuity and optional coincident acoustic impact pulse. | Never assigns fault, recklessness, or assault intent. |
| `CROWD_PRESSURE` | Aggregate local occupancy density and counter-flow compression inside a plaza cell or corridor exceeding safe kinematic flow stability (simultaneous high density + stalled/oscillatory aggregate velocity). | Never profiles protests, gatherings, or political intent. |
| `ACOUSTIC_IMPULSE` | Short-duration synthetic broadband or sharp-onset acoustic transient whose peak level is at or above `acoustic_impulse_min_peak_level` **and** whose onset slope is at or above `acoustic_impulse_min_onset_slope` (both `UNSET`; Section 11), with declared propagation/echo profile. The label follows this observable envelope only, never the generating object. | Never asserts realistic weapon/gunshot classification or real-world acoustic validity. |
| `NO_EVENT` | Declared exposure interval in which no physical hazard episode meets onset criteria (may contain normal motion or benign confounders). | Never treated as proof of real-world safety. |
| `UNKNOWN` | Explicit abstention when observations are occluded, missing, conflicting, ambiguous, or outside declared model coverage. | Never silently coerced into `NO_EVENT` or a hazard guess. |

## 4. Benign confounders and no-event exposure

Evaluating hazard detectors without realistic benign confounders and extended no-event exposure produces misleading precision. Every v0.1 plaza benchmark suite must pair hazard episodes with explicit benign-confounder and quiet-plaza no-event intervals:

| `confounder_type` (evaluator-only metadata on `NO_EVENT` episodes) | Physical mechanism in fictional plaza | Confused hazard class |
| --- | --- | --- |
| `BENIGN_SEATING_OR_KNEELING` | Actor smoothly lowers posture to tie a shoe, pick up a bag, or sit on a bench and resumes motion. | `FALL` |
| `NEAR_MISS_PASSING` | Two actors or a bicycle and pedestrian pass within close proximity with smooth deceleration and no momentum discontinuity. | `COLLISION` |
| `DENSE_ORDERLY_QUEUE` | High local occupancy in a structured queue or transit boarding line with smooth zero-pressure stop-and-go motion. | `CROWD_PRESSURE` |
| `DROPPED_OBJECT_OR_BACKFIRE` | Sharp synthetic acoustic transient (dropped crate, door slam, vehicle backfire, fireworks/clapping burst) that stays **below** the `ACOUSTIC_IMPULSE` envelope on peak level or onset slope. A crate drop that meets the full envelope is labeled `ACOUSTIC_IMPULSE`, never this confounder, so each transient has exactly one truth label. | `ACOUSTIC_IMPULSE` |
| `WEATHER_AND_OCCLUSION_NOISE` | Wind gusts, rain broadband noise, or moving shadow/occluder dropout degrading signal-to-noise ratio. | All classes / `UNKNOWN` trigger |

No-event exposure is accounted in **simulated sensor-hours** (`(total_no_event_ticks * tick_duration_seconds) / 3600.0`) so false alarms are always reported as **false alarms per simulated sensor-hour**, disaggregated across quiet vs. confounder-rich exposure.

**Exposure clock.** A simulated sensor-hour is counted **per reported output stream** on the scenario clock, never per physical sensor. For each output stream (for example `acoustic_coarse`, `visual_coarse` or `event_fusion`), `total_no_event_ticks` counts each no-event scenario tick **once** if that stream is defined at that tick: a single-modality stream counts the ticks where its modality is available; a fusion stream counts the ticks where at least one of its inputs is available. Overlapping sensor coverage never adds ticks, so one quiet hour observed by both a visual and an acoustic sensor is one sensor-hour for each single-modality stream and one sensor-hour for the fusion stream. Ticks where a stream is undefined are reported as coverage gaps, not exposure.

## 5. UNKNOWN and abstention

Abstention is a first-class, measurable safety behavior—not an error to hide. Whenever a detector or fusion module emits `event_class: "UNKNOWN"`, it must supply one enumerated `abstention_reason`:

- `AMBIGUOUS_SIGNAL` — physical signature overlaps both hazard and benign-confounder envelopes.
- `OCCLUSION` — visual or acoustic line-of-sight blocked above declared coverage limit.
- `SENSOR_MISSING` — dropped, corrupted, or late sensor frames prevent decision.
- `CONFLICTING_MODALITIES` — visual and acoustic candidates disagree across a fusion window (sets `review_needed: true`).
- `OUT_OF_DOMAIN` — observed density, noise floor, or geometry falls outside the policy's declared `FidelityProfile`.
- `INSUFFICIENT_SUPPORT` — sample/window duration too short to evaluate onset criteria.

The evaluator reports `UNKNOWN` rate, `review_needed` rate, and selective precision/recall separately so policies cannot game false-alarm rates by blindly abstaining on every hard scene.

## 6. Overlap and matching rules

Evaluation matches whole aggregate episodes inside the protected evaluator using explicit logical-time and metric-space criteria:

1. **Temporal overlap rule:** Candidate `[c_start, c_end)` is eligible to match ground-truth episode `[t_start, t_end)` only if `c_end > t_start` and `c_start < t_end + max_onset_latency_ticks` (where `max_onset_latency_ticks` is currently `UNSET`; see Section 11).
2. **Spatial overlap rule:** Candidate and truth regions must declare the exact same `frame_id` and `units: "metres"`; cross-frame matching fails closed as invalid. Eligibility requires spatial IoU >= `min_spatial_iou` OR centroid distance <= `max_centroid_error_m` (both currently `UNSET`; see Section 11).
3. **Class matching:** Exact physical class match (`FALL`, `COLLISION`, `CROWD_PRESSURE`, `ACOUSTIC_IMPULSE`). A hazard candidate matching a different hazard class is logged separately as a **cross-class confusion**, not a true positive.
4. **Many-to-one & overlapping episodes:** Multiple candidates overlapping a single ground-truth episode count at most **one** true positive (earliest valid match determines onset latency); duplicate unmerged candidates beyond the declared refractory window are logged as **fragmentation / duplicate alerts**. Simultaneous overlapping truth episodes are matched greedily in deterministic `(start_tick, record_id)` order (one-to-one assignment) so a single wide candidate cannot double-claim unrelated events.
5. **Censoring & invalid periods:** Episodes truncated by scenario start/end or occurring during declared model-invalid ticks are tagged `CENSORED` / `MODEL_INVALID` and excluded from primary recall denominators while still counted in audit totals.

## 7. Base-rate assumptions

Real-world public-space physical hazards are low-prevalence events relative to benign activity. Evaluating only balanced 50/50 hazard/no-event clips grossly inflates precision. Therefore:

- Every benchmark scenario declares its exact **simulated base rate** (`hazard_episodes / simulated_sensor_hour`) and **confounder density** (`confounder_episodes / simulated_sensor_hour`).
- Precision must always be reported **conditioned on each declared simulated base rate** alongside confusion counts and exposure denominators.
- Baseline v0.1 plaza development fixtures include at least three declared prevalence regimes: `high_prevalence_dev` (fast unit debugging), `moderate_confounder_stress`, and `low_prevalence_exposure` (exact numeric prevalence rates remain `UNSET` pending maintainer review; see Section 11).

## 8. Error-cost categories

Per [EXPERIMENTS.md](../../EXPERIMENTS.md), Civic Safelab reports harms as an **uncollapsed vector** rather than an invented scalar score:

| Category | Meaning | Primary unit |
| --- | --- | --- |
| `MISSED_HAZARD` | Ground-truth physical hazard episode with no matched candidate (disaggregated by class and synthetic condition). | Count & miss rate (`1 - recall`) |
| `FALSE_ALARM_QUIET` | Hazard candidate emitted during quiet no-event exposure. | Count & rate per simulated sensor-hour |
| `FALSE_ALARM_CONFOUNDER` | Hazard candidate emitted during a benign confounder episode. | Count & rate per simulated sensor-hour, by `confounder_type` |
| `LATE_DETECTION` | Matched candidate whose onset-to-availability or onset-to-candidate latency exceeds the declared ceiling. | Count & median / p95 latency (ticks & seconds) |
| `LOCALIZATION_ERROR` | Spatial centroid/region error between matched candidate and truth region. | Metres (with frame & uncertainty) |
| `REVIEW_BURDEN` | `UNKNOWN` and `review_needed` emissions requiring human review. | Count & rate per simulated sensor-hour |
| `INFORMATION_EXPOSURE` | Retained bytes, retained fields, retention duration, and measured reconstruction/linkability probe outcomes. | Bytes, ticks, and attack metric vector |
| `INVALID_RUN` | Schema violation, truth leakage, frame mismatch, or missing provenance. | Binary gate failure (blocks promotion) |

## 9. Invalid cases

The contract validator and evaluator fail closed (`INVALID`) on any of the following:

1. **Identity or biometric fields** anywhere in an episode or candidate (`actor_id`, `person_id`, `face_embedding`, `biometric`, `watchlist`, `demographic`, etc.).
2. **Intent, criminality, or enforcement labels** (`intent`, `criminality`, `suspicion`, `threat_score`, `dispatch_action`).
3. **Evaluator-only truth leakage** (`world_truth_id`, `actor_handles`, `generation_explanation`, `partition_role`, `ground_truth_class`) inside an `event_candidate`.
4. **External capture or real-world provenance** (`media_path`, `camera_url`, `stream_uri`, `gps_lat`, `gps_lon`).
5. **Malformed time intervals** (`start_tick < 0`, `end_tick <= start_tick`, non-integer ticks, or non-positive `tick_duration_seconds`).
6. **Malformed or unframed geometry** (missing `frame_id`, non-metric units, inverted `bounds_m` where `x_max <= x_min` or `y_max <= y_min`).
7. **Unexplained abstention** (`event_class == "UNKNOWN"` with missing or unknown `abstention_reason`).
8. **Out-of-range candidate confidence** (not in `[0.0, 1.0]`) or missing `evidence_channel`.

All representative invalid cases are encoded in [plaza-event-examples-v0.1.json](plaza-event-examples-v0.1.json) and enforced by `tests/test_event_contract.py`.

## 10. Evaluator-only fields

The following fields belong strictly to `WorldTruth` / `event_episode` records inside the trusted generator and protected evaluator boundary:

- `world_truth_id` — unique episode ID inside `WorldTruth`.
- `partition_role` — `"development"`, `"selection"`, or `"confirmation"`.
- `generation_explanation` — human-readable description of which generator rule produced the episode.
- `actor_handles` — optional run-local synthetic simulation handles used purely for advancing kinematics and scoring aggregate geometry (never exported to observations, candidates, metrics, or reports).
- `confounder_type` — ground-truth benign confounder label for `NO_EVENT` episodes.
- `ground_truth_class` — authoritative truth label inside evaluator matching records.

Any appearance of these fields in `SensorObservation` or `EventCandidate` triggers an immediate contract failure.

## 11. Unresolved decisions (`UNSET`)

Per [TASKS.md](../../TASKS.md) and [ROADMAP.md](../../ROADMAP.md), numeric thresholds without a reviewed modeling rationale remain explicitly **`UNSET`** here and block confirmatory experiments until reviewed and locked by the maintainer:

| Threshold / parameter | Current value | Rationale needed before locking |
| --- | --- | --- |
| `max_onset_latency_ticks` | `UNSET` | Needs declared plaza tick duration (`CS-003`) and per-class physical onset envelope (`CS-004`/`CS-005`). |
| `min_spatial_iou` | `UNSET` | Needs declared coarse visual/acoustic grid cell size (`CS-005`/`CS-006`) so coarse policies are not unfairly penalized by pixel-tight IoU. |
| `max_centroid_error_m` | `UNSET` | Needs fictional plaza dimensions and sensor localization uncertainty budget (`CS-003`–`CS-006`). |
| `duplicate_refractory_ticks` | `UNSET` | Needs per-class episode duration bounds so multi-peak events are not misclassified as duplicate false alarms. |
| `low_prevalence_base_rate_per_hour` | `UNSET` | Needs explicit synthetic simulation exposure budget (`CS-009`) to keep CI runtime bounded while reflecting low prevalence. |
| `acoustic_impulse_min_peak_level` | `UNSET` | Needs the synthetic acoustic level scale and background noise floor (`CS-005`); separates `ACOUSTIC_IMPULSE` truth from `DROPPED_OBJECT_OR_BACKFIRE` confounders. |
| `acoustic_impulse_min_onset_slope` | `UNSET` | Needs the synthetic acoustic onset model (`CS-005`); separates `ACOUSTIC_IMPULSE` truth from `DROPPED_OBJECT_OR_BACKFIRE` confounders. |
| `error_cost_weights` | `UNSET` | Remains uncollapsed vector by default; scalarization is prohibited unless stakeholders explicitly approve weights. |
