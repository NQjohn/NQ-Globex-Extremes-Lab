# EXP-20261126-054 — observed curve context for archived forecast errors

26 November 2026. One hypothesis is frozen before this experiment's scores:
the seven already defined053 curve fields may identify conditional errors of
published source zones, rather than conditional raw extensions. This changes
the residual-conditioning stage of031. It adds no new market information and
crosses two already consulted experiments; it is adaptive exploration, not an
independent confirmation of the W2 result in053. No curve field, cap, threshold,
ridge, cadence, frequency or window search follows this experiment. If negative,
this curve/stage ablation branch stops.

The original `forecast_residual_v23.py` is reused without edits. W1 always uses
immutable022 Scott/deviations publications; W2 always uses immutable027
Scott/native_compact publications. It never uses031 predictions recursively.
The paired residual is `(realized HOD/LOD - source zone centres)/source ATR`.
Only records whose session end is at or before the fit publication can expose
truth. Keep the last252 closed, known paired residuals, min60; below60 copy
the original source zones. Monthly fitting, uniform weights below180 samples,
and the existing conditional forest at180 or more samples are unchanged.
There are no invented pre2019 forecast errors, even though the feature cache
contains earlier sessions. The original imputation, missingness indicators,
tree_model, residual-to-extension translation and Scott renderer are unchanged.

Eight evaluations use W1/W2 and four frozen methods:

| Method | Raw residual-conditioning vector |
|---|---|
| residual_curve_baseline | Exact031 original12 fields |
| residual_curve_blank | Original12 plus seven missing fields |
| residual_curve_quality | Original12 plus true availability/fraction/age and four observed values replaced by zero, preserving every None |
| residual_curve_values | Original12 plus all seven true053 fields |

The original12 fields are the eight v23 CONTEXT fields plus normalized source
centre-to-observed barriers, source cap/ATR and source rectangle mass. The
augmented19 fields become38 columns after the unchanged imputation/missingness
encoder, versus24 for baseline. The primary comparison is values minus quality
on all1551 sessions and both caps; blank minus baseline measures dimension and
random-feature effects. Quality minus blank adds quality and missingness
information together, not an isolated availability flag effect.

The feature input is the frozen053 next_curve cache, SHA
`eab944923ca3c78a224b5ec81b3771c558cca2b06dd11b597b3dad7cead632ba`.
The seven fields and source semantics remain exactly those defined in
`NEXT_CURVE_V45_PROTOCOL.md`: available, pair_fraction, bucket_age_minutes,
last_gap_atr, mean_gap_atr, gap_change_atr and log_paired_volume_ratio, each
prefixed next_curve_. The last four measure observed aligned records only.
Same5s bucket is a bar proxy, not synchronous quotes, sentiment, order flow,
fair value or complete-prefix volume. Raw outright prices are unadjusted;
there is no cross-roll TR. Fixed60second lag is an assumption, not certified
receipt time. The as_of expiry parser is not a certified security master.
Age is not capped at5minutes; one pair may have missing drift, zero paired
volume may have missing ratio, and unavailable values retain quality fields.

Each requested historical context is joined by session, cutoff, contract,
anchor, ATR, observed pair and end to both cap-specific immutable SourceForecast
headers. Its own source_latest and source_available_at must be at or before
that historical publication, not merely before today's fit. The constructor
indexes session headers without reading future numeric curve values or labels.
Historical numerical context is read only when v23 has selected closed residuals
for a monthly fit. Current context is checked even during cold fallback, but
current outcomes are never accessed. Original v8 context contributes the original
twelve coordinates; only the seven joined fields are appended. No archive,
context cache or input dictionary is mutated. Three original source manifest
entries remain; augmented methods append the053 feature file with its origin
manifest and recompute the library SHA. Baseline retains original provenance.

All1551 eligible2019–2024 sessions remain in the primary metric; absent forecasts
and23 unknown targets are failures. W1=50points, W2=50*anchor/27000, ticks0.25,
immutable contiguous zones and existing caps remain unchanged. Final NQ2025+
stays closed; no production activation. Fitted scenario masses are not calibrated
success probabilities. Repeated validation, source choice, calendar, ATR,
external vintages, receipt assumptions and partial source coverage remain limits.

One code/config freeze precedes scores; existing input needs no regeneration.
Config records actual input, manifest and031 result hashes; root fills the model
hash before freeze. Tests use synthetic data only: exact031 baseline, warmup,
mask dimensions/missingness, direct current-target poison, fresh future-label and
unreadable future-context poison, current/historical snapshot and source fences,
both caps/ticks, monthly cache and input immutability. Independent audit reconstructs
the same closed dates, original centres/errors, joined matrices and leaf weights;
shared forest and Scott implementation must be disclosed. No predictive gain is
assumed or asserted before evaluation.
