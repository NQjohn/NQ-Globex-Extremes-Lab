# EXP-20261126-059 — prior closed-session extrema-bar phases

Phase-A preparation, 26 November 2026. Source helper, builder and synthetic tests only until the root commits and verifies the source/model/protocol freeze. No actual source-price cache has been decoded for this hypothesis, no real feature cache has been built, and no fit or score is authorized by this preparation. Generated source counts, availability rates and hashes are unknown until the frozen builder runs; none is fabricated here.

## Bounded information hypothesis

The first five-minute bars containing the previous session's high and low may carry timing context beyond its price levels and the current observed prefix. This is a measurable input hypothesis, not a claim of persistent extrema times, a causal mechanism, or a guaranteed coverage gain. The project remains statistical HOD/LOD research, never an execution system.

Code and existing-study review distinguish this representation from v8 prior high/low/body/range levels, its averaged historical variance clock, current-prefix high/low age, and EXP050's prior-session realized-variance phase shares. These already contain related information; the novelty is the individual last session's two extrema-bar ranks. This does not assert that all related timing information was absent from prior research. No error-oracle, successful-day selection or missing-forecast repair is proposed.

## Actual prior calendar session, before quality

Use the original v8 snapshots and existing pre-2025 five-minute same-contract bar cache. Reuse the frozen product-specific calendar and its historical pause/early-close segments exactly. For a current open calendar session, select the latest **open calendar session ending no later than the current session's calendar start**, before examining source profile, data quality or contract. For a valid publication within the current open session this is the actually previous closed session at both 18:00 and midnight. An absent/invalid current calendar interval yields missing context, without modifying the original snapshot eligibility.

Only then inspect that one selected prior session. Inherit EXP050's original prior `globex_open.training_valid` admission as a **closed prior quality flag**, including its inherited ATR/input restrictions even though the new clock formula does not need ATR. Read its session/mode/end/contract and training-valid flag only: prior HOD/LOD label values, ATR, anchor, returns and future labels are not clock inputs. The selected prior contract must equal the current snapshot's contract. A bad, missing or different-contract prior session is never replaced by an older good or matching one. Scheduled closed days do not count as open sessions; weekends and holidays are handled by the product calendar rather than a weekday fallback.

Keep all original current rows, flags, labels, features and targets. Current valid/training-valid/HOD/LOD/future values do not determine the added context. A context can be available even when the current target is unknown. No day is deleted or silently backfilled.

## Source admission and exact grid

The sole source-column allowlist is `timestamp`, `available_at`, `contract`, `open`, `high`, `low`, `close`. Open/close are decoded only to check finite positive coherent OHLC; the phase calculation itself uses high and low. No volume, record counts, target columns or other cache fields are decoded for this source helper.

Before real numerical bar decoding, the builder opens only the Parquet footer, requires aware timestamp/availability fields and complete non-null row-group min/max statistics, and rejects any timestamp or availability at/after 2025-01-01T00:00Z. Every row group is fenced before the allowlisted read. The parent v8 input/bar-cache hashes must match the existing parent manifest. No final-test source or reserve-price slice is opened, and no source is fetched.

For the selected prior session and contract, filter timestamp to `[calendar_start, calendar_end)` and nominal `available_at <= calendar_end` before numerical OHLC inspection. Sort admitted trading bars chronologically, require the exact full five-minute grid over active calendar segments, and compare UTC nanosecond integer instants without rounding. Duplicate grid timestamps, missing bars, unexpected non-grid bars, or availability different from timestamp plus five minutes make the context missing. Bars strictly inside a documented calendar pause are ignored, including their prices; no interpolated bars or pause-time slots are created. Post-close/late observations do not change the profile available at the declared close. Require the final grid bar to end exactly at the session close.

All admitted OHLC must be finite and strictly positive, high at least open/close, low at most open/close, and high at least low. Unexpected schema/calendar mismatches abort rather than manufacturing a quality result. Missing temporal metadata is rejected. Original calendar `verified` flags and early-close uncertainty are propagated unchanged; an unverified shortened session is not promoted to certified and is not excluded solely for this flag.

## Exactly three feature columns

Let the complete active grid contain N bars ordered from zero to N−1. Let iH be the **first** index whose bar high equals the maximum bar high, and iL the **first** index whose bar low equals the minimum bar low. Equality is exact source-value equality: no tolerance, later-tie choice, price interpolation or intrabar estimate.

    prior_extrema_clock_available = 1
    prior_extrema_clock_high_phase = (iH + 0.5) / N
    prior_extrema_clock_low_phase  = (iL + 0.5) / N

The half-bar convention describes a midpoint rank within active trading bars. It does **not** locate the tick extremum or assert that the extremum occurred at a wall-clock midpoint. Both phases are strictly between zero and one. Pauses, weekends and closed intervals do not enter N. Shortened sessions use their own complete N; the representation is deliberately relative trading time rather than a fixed NY clock fraction.

Flat or repeatedly tied sessions remain available when otherwise admitted: both clocks can select the first bar. There is no positive-RV requirement, because this is not a variance-share feature. The convention is frozen now and will not be selected after scores. A missing context has flag zero and **both phases None**; missing/invalid extrema are never synthetic zero-valued phases. No added age, duration, ordering, tie-count, range, sign or interaction feature is authorized.

The private helper profile retains first-bar indices/timestamps, tie counts, grid counts and provenance for reconstruction. Added snapshot metadata records selected prior session/contract/end, source latest, context `available_at=end`, grid counts, reason and calendar status. Counts not inspected because original prior admission failed remain None, not an invented zero observation. Metadata are audit provenance, not additional model columns. Each available context requires source end, latest availability and available-at no later than its own publication cutoff. Source contract must match; original `feature_source_latest` is preserved with separate explicit new-source fences. Nominal bar-end availability is not a certified delivery receipt.

## Immutable builder and freeze boundaries

The builder is implemented but must not run on real inputs before Phase A. It requires `--phase-a-freeze` with the explicit full commit SHA, checks its source/helper/tests/protocol and frozen calendar/parent groups against that commit **before source cache I/O**, then performs hash/footer admission. Root additionally freezes the planned model/config/tests in the same overall phase. The helper's `reconstruct` accepts injected synthetic data for tests and performs no I/O or model fit.

Planned output paths, created only after Phase A:

    data/processed/prior_extrema_clock_examples_v52.json
    configs/prior_extrema_clock_feature_groups_v52.json
    data/manifests/prior_extrema_clock_features_v52.json

The cache keeps all 4,130 original snapshots, 2,065 per mode, with original values and order preserved. Real counts remain unmeasured during preparation. Writes are immutable: a matching deterministic rebuild is accepted; any differing existing output aborts. The public manifest records input/source/code/calendar/protocol/output hashes, column allowlist, source/mode quality counts, dependency versions and limitations, not raw licensed OHLC. Phase B requires independent full source/legacy reconstruction and an immutable feature manifest/hash freeze before any fit or score. Any source-method change invalidates the old freeze; it cannot silently update a generated manifest.

## Planned matched predictive test

Root owns separate model/config preparation. The bounded plan is original022 Scott/leaf-forest/deviations with baseline, blank, quality and values, each under frozen W1/W2: eight saved evaluations. Baseline drops the three columns entirely and must exactly reproduce022 after independent audit. Blank keeps all three dimensions but masks them to None. Quality retains the availability flag and uses zero for each **known** phase while preserving None for each missing phase. Values retain the actual three features. Histories and current dictionaries are copied before masking.

Primary contrast is values minus quality, with identical dimensions and missingness. Quality minus blank diagnoses availability information; blank minus baseline diagnoses representation/forest-dimension effects. Values minus baseline alone cannot attribute gains to the clock content. Original monthly fitting cadence, last504closed valid training rows, min60, forest128/depth6/leaf20/maxfeatures0.8/seed271828, Scott rendering, targets and fallback remain unchanged. All source/context fences are tested on each publication, not reconstructed from future current outcomes.

Primary joint coverage uses **ALL1,551 eligible 2019–2024 sessions**, including missing forecasts and unknown targets as failures. W1 total width50 points and W2 total50×anchor/27000 stay immutable, rounded on0.25ticks without exceeding the cap. Final NQ2025+ stays closed; no execution or production activation is permitted.30% is a research target, not an assumed result. Validation has been repeatedly consulted; apparent gains and paired intervals remain exploratory, without independent confirmation or selection correction.

No alternative tie convention, session lag, rolling window, clock/phase boundary, calendar normalization, feature combination, subgroup, seed, kernel or width grid follows a negative result in this branch. Close and preserve the negative result if the bounded hypothesis fails.

## Synthetic checks and remaining feasibility limits

Source tests cover first exact ties, flat sessions, ordering, historical pause exclusion, shortened grids, DST, UTC/us/ns equivalence, incomplete/duplicate/off-grid/late/nonfinite/incoherent bars, no older-good or matching-contract backfill, actual prior selection before quality, closed weekends, current/future-profile poisoning, prior label-value poisoning, own temporal fences, immutable writes, legacy preservation, allowlist isolation and pre-decode reserve/footer rejection. A separate test proves the main entrypoint reaches no source read when Phase-A verification fails. Root records combined source/model and full-suite counts before freezing; no claimed real source availability or gain is derived from these fixtures.

Feasibility is structural: the existing five-minute source schema and frozen calendar already support this computation in related studies. This task has not newly decoded the real cache, certified every source grid or established actual v52 availability. Missing prior source at the beginning of the stored window, contract switches, inherited training admission and additional OHLC checks can remove context while retaining all forecasts. Existing product-calendar/early-close, ATR/admission, adjustment and nominal receipt limitations remain. Five-minute extrema can hide multiple intrabar touches and uncertain ordering; equal rank is not simultaneous tick formation. The independent post-generation audit must reconstruct selected calendar dates, all exact source bars, first-tie choices, N, phases, flags, legacy invariance and source hashes before accepting the feature freeze.

## Preserved Phase-A freeze incident and bounded transport revision

The first attempted full freeze279894a61cfa850a9d9ea4a4b5cb612a3a1e02d8 stopped before source-cache I/O because the tracked calendar CSV has LF bytes in Git and CRLF bytes in the Windows working file. Independent metadata-only comparison proved3,184CSVrows including header, exact row/cell equality, and byte equality after **CRLF→LF only**. The original builder SHA and both calendar byte hashes are preserved in `results/PRIOR_EXTREMA_CLOCK_V52_FREEZE_INCIDENT.json`. A preceding mistyped short SHA argument was also rejected before source I/O; neither incident is a predictive result.

A follow-up metadata-only comparison found the same Git-LF/working-CRLF issue in the165-line `configs/market_math_feature_groups_v8.json`, with exact parsed JSON contents. No second real builder attempt was needed to identify this next guard failure. Root then explicitly authorized bounded line-ending equivalence for **exactly these two declared metadata paths**, CALENDAR and PARENT_GROUPS. The original two aborted invocations remain preserved in the incident, alongside both artifacts' separate raw working-file and Git-blob hashes.

The revised verifier requires byte equality after **CRLF→LF only**, plus exact parsed CSV rows/cells for CALENDAR or exact parsed JSON contents for PARENT_GROUPS. Parsed equivalence is additional evidence, never a substitute for that narrow byte comparison. It does not strip whitespace, normalize quotes, change values or repair bare carriage returns. All code/helper/test/protocol artifacts remain byte-exact. Neither metadata file is rewritten. The eventual public feature manifest retains both raw hashes and comparison outcomes in `metadata_freeze_transport`, alongside the existing working-file hashes. Source formulas, source helper, model and parameters remain unchanged. Real output and feature manifest were still absent at diagnosis. Root must commit, push and remotely verify a new Phase-A freeze before another real builder attempt; no real source decoding or builder rerun occurs in this repair task.
