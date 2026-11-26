# EXP-20261126-055 — signed intersession opening gap

26 November 2026. Frozen single hypothesis: the signed price revaluation during
the closure between the prior Globex session and current opening may provide
information about remaining HOD/LOD beyond the six-hour current prefix. This
is not a claim that gaps fill, nor that30percent coverage will be reached.
Original022 prior_body measures prior close minus prior open; prior high/low/mid
and current session_open_z do not encode the prior close relative to current
open. Prior phase050 increments deliberately excluded interruptions. Historical
Kestrel Yang-Zhang volatility is not the current signed gap. No additional curve
features, model-stage changes or search are combined with this hypothesis.

Use only the existing frozen pre2025 all-contract5m cache, original v8 snapshots
and unchanged NQ calendar. The builder first hashes the source against v8, then
checks every Parquet row-group timestamp maximum before decoding any price.
Missing timestamp statistics or any timestamp2025+ aborts. No original file
containing final-test prices is opened. Calendar reconstruction must equal the
frozen CSV, without changing its partial certification status.

For the current calendar session, choose the latest OPEN calendar session whose
end is at or before current start, BEFORE any quality inspection. Never search
backward for an older acceptable session. It must have an original globex_open
snapshot with training_valid true and exactly the current contract. Original
admission inherits capture, ATR and target-input restrictions; no new relaxed
quality cohort is created. Unknown quality or mismatch leaves the context missing.

The prior contract's full expected5m calendar grid must be present once each;
duplicates and unexpected bars invalidate it, except bars in explicitly declared
internal calendar pauses are ignored. Prior bars must be available by prior end
and each availability must equal timestamp+5minutes. Last timestamp must equal
prior end−5minutes; no last observed earlier close is substituted. The current
first bar must have timestamp exactly current start, occur once, and have
availability exactly start+5minutes at or before publication. No later first
observed bar is substituted. At globex_open that completed bar is unavailable,
so the feature is unavailable; research evaluates midnight only. Every numerical
price is read after these timestamp, contract and availability filters. The
current outcome and incomplete current bars cannot contribute. Late/post-end
observations do not retroactively change availability at prior close.

Define three fixed features, group intersession_gap:

| Field | Definition |
|---|---|
| intersession_gap_available | One when boundary prices and current ATR are finite positive and all guards pass; zero otherwise |
| intersession_gap_closed_hours | (current calendar start−prior calendar end)/3600; known even if price context fails; None when calendar link absent |
| intersession_gap_signed_atr | (current exact first5m open−prior exact final5m close)/current publication ATR, else None |

Zero signed gap is valid. These bar prices are not official settlement,
auction prints or certified first/last transaction times. This is a deliberately
measured SAME-contract closure gap, not raw-roll TrueRange or a roll-adjusted
return. No threshold, clipping, gap-fill indicator or gap-related target is added.
Nominal5m availability follows v8/050; no new60second delay is introduced.
Actual receipts are not certified. Missing data are not filled or zero trades.
Calendar uncertainty, weekends, holidays and interruptions retain their inherited
limitations. Record prior session/contract/end, current start, maximum contributing
availability, calendar verification and reason in separate intersession_gap_
metadata; global legacy feature_source_latest and all existing fields remain
unchanged. All own contributing times must be at or before publication.

Four frozen methods, each W1/W2, use the original022 feature groups plus these
three columns. gap_baseline removes all three and must exactly reproduce022.
gap_blank supplies three None columns. gap_quality keeps true availability and
closed_hours while replacing a KNOWN signed gap by zero, retaining None when
missing. gap_values uses the real gap. Main contrast values−quality preserves
all missingness and closure information. Quality−blank combines availability,
closure duration and missingness; blank−baseline measures added dimensions/RNG.
There is no per-weekend, year, gap sign, threshold or cap selection after scores.
If negative, no signed-gap field/window/grid ablation follows.

Scott and original leaf forest are unchanged: monthly fits, last504 closed
training rows, min60, existing neighbor fallback below180;128trees, depth6,
leaf20, maxfeatures.8, seed271828. Every eligible1551validation session2019–24
remains; missing forecasts and23unknown targets fail. W1 total50points per zone,
W2 total50*anchor/27000, ticks0.25 and immutable contiguous zones remain.
Test final NQ2025+ closed, no production. Reused validation means exploratory
evidence only; fitted kernel mass is not a calibrated success probability.

Two freezes: first commit code/tests/protocol before running the separate
build_intersession_gap_v47.py entry point; then independently reconstruct source
selection/arithmetic, verify legacy4130 rows unchanged, fill real feature/manifest/
model hashes in config, freeze again before any scores. No cache generation or
price fit is permitted during code preparation. Synthetic tests cover exact
formula, sign, prior selection before quality, same-contract roll guard, fullgrid
and both boundaries, missing/duplicate/delayed bars, incomplete globex opening,
future/current-label poison, immutable augmentation, footer reserve guard,
baseline parity, value-invariant controls, missingness, source fences and caps.
Parent runs full tests and independent source/model/output audits before reporting.

## Source revision1 before any scores

The phaseA30f2ce7 source build produced zero available midnight contexts because
DatetimeIndex.equals rejected equal timestamps represented through Arrow with
different timezone/unit metadata. The real2019-01-03 example had273 expected
and273 observed timestamps, no set differences, and valid050 admission; this
was a representation-comparison bug, not missing price data. No coverage or
model fit was calculated from that cache. Original v47 output, manifest and
groups remain preserved with SHA256 in results/INTERSESSION_GAP_V47_SOURCE_REVISION.json.

Revision1 compares UTC-normalized integer nanoseconds for exact ordered grid
equality. It performs no rounding, tolerance, price-dependent decision or guard
relaxation; a1nanosecond timestamp deviation still fails. Arrow conversion and
mixed source/calendar units are covered by a regression fixture. The model,
quality policy, hypothesis and other source guards are unchanged. New immutable
paths use intersession_gap_examples_v47r1.json, intersession_gap_features_v47r1.json
and intersession_gap_feature_groups_v47r1.json. New source-code and feature freezes
are required before generation and scores respectively. The original cache is
never overwritten and its all-missing run is not a predictive experiment result.
