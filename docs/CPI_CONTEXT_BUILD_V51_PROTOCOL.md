# CPI context builder — v51 Phase-A preparation

26 November2026. This document specifies the offline cache builder for the already frozen pure CPI helper/model and EXP058 plan. Preparation permits code review and **synthetic tests only**. Root must separately freeze this builder, tests, protocol, exact external source approval and a complete preflight before any real feature build. There is no real ledger parsing, source fetching, model fitting or score in this preparation. No real build preflight is created by this task.

The builder never certifies the source. A private version-ledger candidate and its public proof can remain `readiness=False` and `global_audit_passed=False` while a separate independently reviewed approval authorizes the next stage. Those source artifacts are not mutated or promoted. Approval means conditional R1 historical-dated-content evidence, not forensic publisher bytes, historical receipts, visual PDF attestation or an08:30first-print certificate.

## Exact frozen preflight

CLI requires all three: `--build`, `--preflight <workspace-relative-file>`, and `--frozen-preflight-sha256 <exact64hex>`. The explicit `--build` switch alone is insufficient. The preflight schema is `CPI_CONTEXT_BUILD_FROZEN_PREFLIGHT_V51`, with an explicit full40hex `freeze_commit`, raw `frozen_code_hashes`, exact production `expected_counts`, seven `inputs` roles and fixed `outputs` below. All names are workspace-relative; path escapes and redirected paths outside the workspace are rejected. No line-ending, whitespace, JSON, numerical or source repair is performed: hashes bind raw working-file bytes.

Production expected counts are fixed, never a smaller cohort chosen from source readiness:

    parent_rows: 4130
    midnight_rows: 2065
    validation_rows: 1551
    events: 99
    selected_initial_releases: 97

The required code inventory includes this builder/test/protocol; frozen `src/features/cpi_context_v51.py`, `src/models/cpi_context_v51.py`, their tests/config/context protocol; the frozen causal event/resolver module and dated-URL guard; and original Scott/distribution/indicator-research dependencies. Additional source-code bindings may be included. Source payloads cannot be disguised as code inventory entries. Root records the actual hashes only after review; no unknown generated hash is invented here.

| Input role | Fixed path |
|---|---|
| parent_input | data/processed/market_math_examples_v8.json |
| parent_manifest | data/manifests/market_math_features_v8.json |
| parent_groups | configs/market_math_feature_groups_v8.json |
| private_ledger | data/processed/cpi_version_ledger_v51r1.json |
| ledger_proof | data/manifests/cpi_version_ledger_v51r1.json |
| global_verification | results/CPI_VERSION_LEDGER_V51_GLOBAL_VERIFICATION.json |
| required_midnights | data/manifests/cpi_required_midnights_v51.json |

Every role has `path` and raw `sha256`. No alternate ledger revision, current CPI API or new numerical source can be substituted through a CLI argument.

## External approval before private decoding

After checking the preflight SHA and frozen code, decode the **public external approval first**. Its schema must be `CPI_VERSION_LEDGER_GLOBAL_VERIFICATION_V51`, and `global_audit_passed` must be the literal Boolean `True`: integer1, strings, null and false are rejected. Until this gate passes, even the private ledger is not hashed or read. Its `evidence_level` must equal `conditional_R1_historical_dated_content_assumption`, and its counts must be exactly:

    initial_captures: 108
    selected_initial_releases: 97
    events: 99
    midnight_joins: 2065

Then hash every preflight input before private JSON decoding. External `approved_artifact_sha256` must bind the exact private ledger, public proof, original v8 input, and required-midnight metadata. All paths in that approved map are rehashed, including source-capture/corroboration transports. Every one of the proof's six `frozen_inputs` roles—candidates, capture_manifest, classifications, catalogue_review, midnights, positive_corroboration_manifest—must also appear with exactly the same approved raw hash. This propagates the source proof without extracting source values or trying to recertify documentary routes.

The public proof must have schema `CPI_VERSION_LEDGER_PROOF_V51`, unchanged false candidate readiness/gate fields, the same declared evidence level, exact private-ledger byte binding, and counts108captures/97initials/99events/99catalogue classifications/2065joins. Its midnights input must equal the preflight required-midnight role. That metadata must bind the exact parent v8 hash and have2065rows. The original v8 parent manifest's output SHA must equal the preflight parent-input SHA. Parent manifest and feature groups are preflight-bound; they need not falsely appear as independently approved source-evidence artifacts.

Only after all these checks may the private ledger JSON be decoded. Immediately before each JSON decode, hash that exact newly read byte buffer again and decode the **same buffer**; a file changed after initial gate verification must not be decoded under an older hash. The builder does not rerun a release parser, infer a correction's scope from its title, or interpret false candidate readiness as missing daily information. Missing, contradictory, stale or unapproved proof aborts the **whole build** before forecasts, with no retrospective quarantine, subset fit, day mask or older-good-source substitution.

## Lazy version payloads

Construct the original frozen `ReleaseEvent` objects from ledger metadata: canonical reference month, initial monthly release date, event date, documented order if any and literal `terminal_day_proven=True`. Verify unique event IDs, chronology, pre2025initial-release scope and each metadata boundary against the next **civil** NY midnight. Do not read `headline_yoy_pct` when creating these objects.

Each payload is a closure over its original private event row. Only when the frozen resolver selects that event at a publication cutoff does the closure read its signed one-decimal string and construct a finite `Decimal`. No future or unselected event payload is called. No index reconstruction, threshold, trend, difference, surprise, core measure, log transform or value repair is added. Declared negative zero is preserved through Decimal and the existing helper's float conversion.

The frozen pure helper resolves versions **within reference month**, then chooses the latest eligible reference month. Thus a later correction to an older month cannot displace a newer headline. An08:30release on the current query day is still future; every dated eventD is eligible at the following civil NY midnight, including weekends and DST. Source age remains NY calendar days from the INITIAL release, never reset by reissue. The builder delegates these mechanics; it does not alter the frozen model/helper/resolver.

## Exact midnight subset and legacy preservation

Read the original parent only after proof admission. Validate the complete4130-row original two-mode pre2025 parent, then retain **only its2065midnight rows in their original order**. Globex-open rows are omitted because they are not eligible for this midnight-only experiment; this is a fixed mode boundary, not an availability filter. Require unique chronological aware NY-midnight cutoffs matching session dates, and exactly1551validation rows spanning the declared2019–2024scope. Do not filter by current valid/training-valid flags, price targets, source availability or numerical values. All original missing forecasts and uncertifiable targets remain for the unchanged downstream evaluation.

Reject any existing CPI columns or provenance keys rather than overwrite an old field. Delegate augmentation to frozen `src/features/cpi_context_v51.py` with the externally established literal gate. Verify every original row field and feature after augmentation, including target values, truth-quality flags, contract, ATR and legacy source provenance. No original parent value, order or label is changed. Exactly the existing three new fields are supplied: `cpi_available`, `cpi_initial_release_age_days`, `cpi_headline_yoy_pct`. Provenance is metadata, not additional predictors.

Reproduce all2065independently approved ledger joins: ordered session/cutoff keys, selected event ID/reference month, initial release date, effective availability and source age. The declared graph has a proven preceding source at every required midnight, so an unexpected absence is a global inconsistency, not a zero-availability replacement. Counts of available context by year are diagnostic source counts, never predictive metrics or session-selection rules.

## Fixed immutable outputs and post-build boundary

The only builder outputs are:

| Output role | Fixed path |
|---|---|
| examples | data/processed/cpi_context_examples_v51.json |
| groups | configs/cpi_context_feature_groups_v51.json |
| manifest | data/manifests/cpi_context_features_v51.json |

The examples cache is private/ignored because it retains original research data. Groups preserve the parent mapping and append only `cpi_context` with the frozen three column names. If any destination already exists, the build refuses before private ledger decoding; writes use exclusive creation and never replace an existing artifact. A partial output from an interrupted write is preserved for explicit incident review, not silently overwritten. Inputs/code/proofs are rehashed again before output persistence.

The public feature manifest binds the preflight, code/protocol, external QA, exact input and source-proof hashes, output/groups hashes, row counts, availability by year and evidence limits. It contains no headline values, copied release prose, labels or predictive metrics. The immutable ledger's readiness remains false and the parent/source bytes remain unchanged. No source-availability mask, price-source query, model fit, score or production action is performed by the builder. FinalNQ2025+stays closed and W1/W2 remain unchanged.

Actual feature generation and its complete independent reconstruction/hash freeze are a separate phase before any experiment. The already frozen baseline/blank/quality/values plan remains original022 Scott/deviations, window504/min60 and all1551validation sessions. Quality masks BOTH present numerical age and rate, so values-minus-quality measures their joint content, not an isolated inflation-level effect. No additional age/rate ablation or source/threshold/grid retuning is authorized by this builder protocol. Repeated validation remains exploratory;30% is a target, never an assumed result.

The original `configs/midnight_cpi_context_v51.json` remains an immutable implementation-only source-freeze artifact, with `implementation_only=True`. The builder pins that original configuration; it must not be edited in place after feature generation. After independent feature audit, root may prepare a **separate** `configs/midnight_cpi_context_v51_frozen.json` for actual EXP058, carrying feature/proof/lineage hashes and run-readiness fields. Predictor parameters, fields, controls, methods, cohort, caps and target definitions must remain identical. A new run-lineage configuration is not a source-code or feature-formula change, and it cannot silently rewrite the original configuration's recorded raw hash.

## Synthetic verification and current status

Tests fabricate all proof/code/input files in isolated temporary storage; no real ledger, source capture, v8 cache or preflight is decoded. Tests cover literal pending-gate poison before private reads, complete approved raw bindings, drift/corruption failures before ledger decoding, frozen-code inventory restrictions, source/proof/parent matching, future and old-month payload poison, release-day midnight exclusion, preserved initial age across correction, signed zero, full fixed-mode subset/legacy preservation, cohort/order/join/provenance contradictions, unproven terminal days, immutable outputs and the explicit CLI guard. Custom small counts exist only in the pure injected reconstruction test API; the real CLI preflight enforces the full fixed production counts.

Preparation does not create or certify a real preflight. Root must freeze this implementation with the exact independent approval and all required source bindings before invoking it. Any future unknown proof/version or hash drift keeps the entire candidate blocked before forecasts; nothing is repaired or dropped to obtain a usable subset.
