# Midnight close drawdown v53: bounded source protocol

Status: synthetic implementation only. No numerical source cache build or predictive run is authorized by this document before the root Phase A freeze. The accepted source review remains unchanged in `MIDNIGHT_CLOSE_DRAWDOWN_SOURCE_REVIEW_V53.md` (SHA256 `2383351fd29c86d6d582c3a3ec6503148f0737bd11698053b7d061b78a1bebd2`). This is a new summary of existing price information, with no guaranteed predictive gain.

## Frozen definition

The only feature columns, in order, are `close_drawdown_available`, `close_drawdown_atr`, and `close_drawup_atr`, in group `close_drawdown`. For midnight NY cutoff t, use exactly the 72 five-minute bars whose starts run from t−6h (18:00 NY) through t−5m (23:55 NY). Their closes become available from 18:05 through 00:00. Do not prepend an opening price or include the bar starting at 00:00.

For closes c[0..71], DD = max over i≤j of (c[i]−c[j]); DU = max over i≤j of (c[j]−c[i]). The implementation uses running peaks and troughs. Divide both by the original snapshot row's positive finite closed-session ATR; never recompute ATR or rollover TR. Flat paths have available=1 and DD=DU=0. No intrabar high/low order or tick extremum time is inferred. Max(DD,DU) equals the close range before normalization.

## Admission and publication

The source allowlist is exactly `timestamp`, `available_at`, `contract`, `close`. Metadata selects the snapshot's current contract, timestamps in [t−6h,t), and availability≤t before any close conversion. Require 72 unique starts matching the exact UTC nanosecond grid and each nominal availability=start+5m. Finite positive closes and positive finite original ATR are required. Missing, duplicate, off-grid, late, or invalid data yields flag=0 and both values=None. There is no older-session or alternate-contract fallback. Current target, `valid`, and `training_valid` do not gate this context.

Original v8 rows, order, fields, feature values, and eligibility are preserved: 4,130 rows, including 2,065 midnight and 2,065 globex-open rows. Globex-open rows always receive missing context; no artificial preceding six-hour midnight path is constructed. This adds no calendar flags and does not revise the original calendar or closed-ATR admission.

Available provenance uses `close_drawdown_contract`, `close_drawdown_bar_count`=72, `close_drawdown_grid_complete`=true, `close_drawdown_grid_start`=t−6h, and `close_drawdown_grid_end`=t−5m. Both `close_drawdown_source_latest` and `close_drawdown_available_at` equal t: source_latest denotes the latest nominal availability, not the final bar start. `close_drawdown_reason` is None on success and explanatory metadata on missing context. Non-None provenance timestamps must never exceed the row cutoff; missing context may retain inspected metadata, never invented values.

## Build and freeze

The builder requires a full 40-hex Phase A Git commit. It compares frozen helper, builder, tests, CLI, and this protocol to Git blob bytes before source I/O. Only the declared parent-group JSON permits CRLF-to-LF byte equivalence, additionally requiring exact parsed JSON equality; no other whitespace or semantic normalization is permitted. Both original Git and working raw hashes are retained. Source code and protocol remain strict byte comparisons.

The original v8 parent manifest must bind the exact parent examples and source bar-cache hashes. Before decoding any close column, every Parquet row group's timestamp and available_at footer statistics must exist, be non-null, timezone-aware, and remain strictly before 2025-01-01 UTC. Snapshot sessions and cutoffs receive independent pre-2025 fences. No NQ 2025+ price access is allowed. Actual availability counts and source hashes must come from the eventual frozen build, never estimates.

Outputs are immutable: `data/processed/close_drawdown_examples_v53.json`, `configs/close_drawdown_feature_groups_v53.json`, and `data/manifests/close_drawdown_features_v53.json`. Existing different bytes abort. The manifest records raw input/output/code hashes, freeze transport checks, allowlist, counts by mode, missing reasons, and lineage without predictive metrics. A successful source build needs independent audit and recorded hashes before the subsequent predictive freeze. No actual source build has been performed during preparation.

## Bounded predictive plan

Use the original EXP022 matched baseline, blank, quality, and values controls for W1 and W2: eight evaluations, ALL 1,551 validation sessions with missing forecasts counted as failures. Retain the original deviations and predictor settings (128 trees, depth 6, minimum leaf 20, max features 0.8, seed 271828; monthly training, 504-session history, minimum 60; original Scott bandwidth and width constraints). Root owns the model/config freeze and must verify exact correspondence. Blank isolates dimension effects; quality exposes availability only; values adds the two summaries. Final test remains closed.

There is no window, lag, clock, source-resolution, stage, or parameter grid. No 30% result is assumed. A negative matched result closes this bounded branch. This protocol does not authorize production use.

## Synthetic verification

Tests compare running DD/DU with all ordered close pairs, including flat, monotone, reversed, and irregular paths; check range identity, overflow handling, DST dates, and UTC timestamp units; poison excluded future/late/foreign closes and target fields; verify missingness, original-row preservation, globex missingness, complete-grid admission, every-row-group footer fences, freeze-before-I/O, immutable outputs, and parent-group CRLF equivalence versus semantic/other-byte rejection. Separate model tests validate provenance and matched controls. Earlier 058/059 suite results do not include these new tests; only newly executed test results may be reported for v53.
