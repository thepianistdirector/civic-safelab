# Civic Safelab Synthetic Privacy Threat Model (`v0.1`)

- **Task:** `CS-002` (Wave 1 — Event and privacy contract)
- **Contract ID:** `privacy-threat-model-v0.1`
- **Machine-readable policy manifest:** [privacy-policy-v0.1.schema.json](privacy-policy-v0.1.schema.json)
- **Synthetic valid & invalid policy fixtures:** [privacy-policy-examples-v0.1.json](privacy-policy-examples-v0.1.json)
- **Status:** Specification contract (`MODEL ASSUMPTION` per [EXPERIMENTS.md](../../EXPERIMENTS.md)); measures information flow inside wholly synthetic worlds only—never real-world anonymity or legal compliance.

## 1. Scope and claim boundary

This threat model specifies the privacy properties, data-minimization rules, retention/disposal lifecycles, evaluator-only truth boundaries, export allowlists, and registered synthetic adversaries for Civic Safelab's `v0.1`–`v1.0` simulation testbed.

- **What this governs:** Every data artifact crossing the boundary between the trusted scenario generator (`WorldTruth`), trusted sensor renderers (`SensorObservation`), candidate detectors and fusion modules (`EventCandidate`), protected evaluator (`EvaluationRecord`), and exported research bundles (`RunResult`).
- **What this never claims:** Passing synthetic privacy probes does **not** prove anonymity in the real world, does **not** authorize real-world camera/microphone deployment, and does **not** guarantee defense against a hostile user who controls the host machine.

## 2. Trust boundaries and artifact lifecycle

Every artifact passes through five explicit lifecycle stages (`generation`, `observation_rendering`, `candidate_inference`, `protected_evaluation`, `export_and_disposal`):

| Artifact | Producer | Authorized readers | Forbidden readers | Retention boundary |
| --- | --- | --- | --- | --- |
| `WorldTruth` | Trusted scenario generator | Trusted sensor renderers, protected evaluator | Candidate detectors, proposal agents, public reports, minimal exports | Run-local protected workspace only; deleted on disposal unless explicitly retained in local protected archive |
| `SensorObservation` | Trusted sensor renderers | Candidate detector for declared policy tier, protected evaluator | Exported minimal research bundles (for `raw_synthetic_baseline`) | Bounded to policy observation window; temporary caches purged after run |
| `EventCandidate` | Candidate detector or event-only fusion | Protected evaluator, approved report builder | None beyond declared schema allowlist | Aggregate episode records only; no rolling person history |
| `EvaluationRecord` | Protected evaluator | Approved report builder | Candidate detectors, proposal agents | Must omit hidden confirmation fixture payloads from public reports |
| `RunResult` (export bundle) | Export builder | Researchers and independent auditors | Undeclared files, credentials, `WorldTruth`, raw baselines | Strict export allowlist manifest; verified deletion of temp caches and logs |

**Isolation entry gate:** Single-account directory separation prevents accidental leakage for reviewed built-in policies on `development` fixtures only. Before any untrusted candidate/agent code executes or any `confirmation` partition is read (Wave 4 / Wave 6), enforced process, filesystem, credential, device, network, and resource isolation must pass.

## 3. Sensing policy tiers and allowed feature inventories

Civic Safelab's `v0.1` benchmark compares three ordered sensing policies on paired synthetic scenarios:

| Policy tier | Allowed `SensorObservation` / input fields | Explicitly prohibited fields | Exportable in minimal research bundle? |
| --- | --- | --- | --- |
| `raw_synthetic_baseline` | `observation_id`, `policy_tier`, `capture_tick`, `availability_tick`, `frame_id`, `units`, `missing_or_late`, `fidelity_profile_id`, `synthetic_grid_frame`, `synthetic_audio_frame` | All `WorldTruth` fields, actor handles, scenario/partition labels, real media URIs, biometrics, identities | **No** (retained metrics/summaries only; raw synthetic baseline frames stay inside run workspace) |
| `coarse_features` | `observation_id`, `policy_tier`, `capture_tick`, `availability_tick`, `frame_id`, `units`, `missing_or_late`, `fidelity_profile_id`, `cell_occupancy_counts`, `cell_motion_energy`, `acoustic_band_energy`, `acoustic_onset_slope` | Raw synthetic frames, persistent IDs, trajectories/tracklets, actor handles, truth labels, demographics | Aggregate policy metrics and redacted manifests only |
| `event_only_fusion` | Validated `EventCandidate` inputs only (`record_id`, `event_class`, `start_tick`, `end_tick`, `tick_duration_seconds`, `region`, `confidence`, `evidence_channel`, `abstention_reason`, `review_needed`) | Raw observations, cell grids, persistent IDs, rolling actor histories, truth labels | Yes (redacted aggregate candidates + evaluation summary) |

Every schema boundary operates as a **strict allowlist**: unknown fields fail closed (`INVALID`) before candidate execution.

## 4. Retention and disposal contract

Privacy risk grows with both **granularity** and **retention duration**:

1. **Zero cross-window person memory:** `coarse_features` and `event_only_fusion` detectors must not store actor-level state across windows. Retention duration is measured in logical ticks (`max_retention_ticks`) and byte footprint (`retained_bytes`) per lifecycle stage.
2. **Ephemeral observation buffers:** Observation buffers for `raw_synthetic_baseline` and `coarse_features` must declare an explicit expiry tick or post-run disposal step; expired caches, scratch files, and debug logs must be verified unreadable after disposal (`CS-021`).
3. **Export-manifest allowlist:** Any artifact not explicitly listed in the approved export manifest—including `WorldTruth`, confirmation fixtures, raw synthetic baselines, credentials, or host paths—causes export verification to fail closed.
4. **Unresolved numeric retention ceilings:** Exact maximum `max_retention_ticks` and `max_retained_bytes` ceilings per policy tier remain `UNSET` until measured against the first deterministic plaza scenario (`CS-003`–`CS-006`; see Section 8).

## 5. Adversary models

Civic Safelab evaluates five explicit synthetic threat actors aligned with [ARCHITECTURE.md](../../ARCHITECTURE.md):

| Adversary ID | Capabilities & access | Attack objective | Primary controls |
| --- | --- | --- | --- |
| `ADV-CURIOUS-RESEARCHER` | Reads exported `RunResult` bundles and published coarse features. | Infer individual synthetic actor trajectories or reconstruct high-information synthetic frames from aggregate outputs. | Data minimization, coarse quantization, export allowlist, reconstruction & linkability probes. |
| `ADV-MALICIOUS-CANDIDATE` | Runs as a candidate detector or Wave 6 proposal agent receiving `SensorObservation`. | Read `WorldTruth` or `confirmation` holdouts via path traversal, hidden fields, side files, or network exfiltration. | Schema allowlist, separate directories/process args, negative leakage tests, Wave 4/6 sandbox isolation. |
| `ADV-COMPROMISED-ADAPTER` | Modifies a sensor adapter output before candidate execution. | Smuggle truth labels, actor handles, real media paths, or undeclared metadata inside observations. | Trusted-renderer boundary, strict allowlist validation before detector invocation, synthetic-origin attestation. |
| `ADV-ARTIFACT-RECIPIENT` | Receives an exported research bundle or CI artifact. | Recover raw baselines, confirmation scenarios, local host paths, or expired cache remnants. | Export-manifest allowlist, disposal/deletion tests covering caches and logs, zero secrets policy. |
| `ADV-OPERATOR-MISCONFIG` | Misconfigures CLI flags, mounts a real file path/URL, or mixes confirmation data into selection. | Accidentally ingest real media, mix coordinate frames, or contaminate confirmation partitions. | Reject real media paths/URLs/device IDs at schema load, fail closed on frame/unit mismatch, log every confirmation access. |

## 6. Registered synthetic privacy probes

Every sensing policy is evaluated against four measurable privacy probes (implemented incrementally across Waves 1, 3, and 4):

1. **Prohibited-field & truth-leakage probe (`PROBE-TRUTH-LEAK`):** Injects evaluator-only fields (`world_truth_id`, `actor_handles`, `partition_role`, `ground_truth_class`) and prohibited fields (`person_id`, `biometric`, `camera_url`, `gps_lat`) into scenarios, observations, and candidates; must fail closed 100% of the time.
2. **Feature-reconstruction probe (`PROBE-RECONSTRUCTION`):** A registered adversary attempts to reconstruct high-information synthetic actor positions or raw grid frames from each policy's allowed `SensorObservation` stream, compared against a calibrated negative control (random/prior-only baseline).
3. **Cross-event linkability probe (`PROBE-LINKABILITY`):** A registered adversary attempts to link aggregate `SensorObservation` or `EventCandidate` windows belonging to the same synthetic actor across separated space-time intervals, compared against a chance negative control.
4. **Retention & export-boundary probe (`PROBE-RETENTION-EXPORT`):** Verifies retained byte/field inventories, confirms `raw_synthetic_baseline` frames and `WorldTruth` are excluded from minimal export manifests, and tests post-run cache/log deletion.

## 7. Prohibited data and stop rules

The following are permanently forbidden across all code, fixtures, tests, and bundles:

- Real camera, microphone, or external network streams (`media_path`, `camera_url`, `stream_uri`, `device_id` fields, and any string value starting with `rtsp://`, `rtmp://`, `http://`, `https://` or `file://`, listed as `prohibited_value_prefixes` in the policy manifest).
- Geographic coordinates (`gps_lat`, `gps_lon`, street addresses, real map layouts).
- Identity, biometric, demographic, or tracking fields (`actor_id`, `person_id`, `identity`, `face_embedding`, `biometric`, `watchlist`, `persistent_tracklet_id`, `demographic`).
- Intent, criminality, suspicion, or enforcement fields (`intent`, `criminality`, `suspicion`, `threat_score`, `dispatch_action`).

**Hard stop rule:** Any truth leak to a detector, any confirmation-partition contamination, any prohibited field passing validation, or any privacy probe exceeding its predeclared boundary immediately halts promotion and preserves the failure record as evidence.

## 8. Unresolved decisions (`UNSET`)

Exact numeric thresholds without empirical baseline measurements remain visibly **`UNSET`** until calibrated and reviewed:

| Parameter | Current value | Rationale needed before locking |
| --- | --- | --- |
| `max_retention_ticks_by_policy` | `UNSET` | Needs declared tick duration and event duration windows from `CS-003`–`CS-006`. |
| `max_retained_bytes_per_window` | `UNSET` | Needs concrete serialized observation sizes measured in `CS-005` and `CS-006`. |
| `max_reconstruction_advantage` | `UNSET` | Needs calibrated negative-control variance from the Wave 4 attack suite (`CS-010`). |
| `max_linkability_advantage` | `UNSET` | Needs calibrated chance baseline across fictional-plaza actor densities (`CS-010`). |
