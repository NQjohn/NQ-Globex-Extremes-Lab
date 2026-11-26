# EXP-20261126-053 — observed next-maturity prefix bar context

Prepared before feature generation/scores,26November2026. One information
hypothesis: the observed current-prefix relationship between selected front and
next-maturity NQcontracts can add context beyond the single-contract022features.
No expectation of a gain or30percent. This is not a new architecture, alpha,
state calibration or calendar-year grid. Source agent fixes the exact feature
and maturity parser protocol before generation; original022model remains fixed.

Only existing hash-verified pre2025all-contract5minute cache and selected-primary
native5second cache are used. Contract maturity parsing is an approximation,
NOTa certified security master or exact historical listing universe. Preserve
this limit even if the signal appears useful. Raw unadjusted contracts are
compared as cross-maturity features; do not treat their gap as TrueRange,
stitched return, rollover adjustment or target-price change.

Feasibility already documented separately:1543of1551sessions have an anchorable
next-contract observation,34585observed pair candidates. Naively pairing five-
minute closes had median95second trade-event skew. The fixed design instead
uses the primary5second bucket containing the next bar's last_event. These
counts describe source feasibility, not forecast performance or final availability.
The sixty-second lag was fixed BEFORE price analysis; no post-score coverage
threshold, lag or pairing search is permitted.

Source pairing: next5mclose minus front native5sclose in
floor(next.last_event,5seconds)'s primary bucket, then divide by CURRENTclosed-
history ATR. Both observations must satisfy their assumed availability with
fixed60second lag<=cutoff. Full source bucket completion is required. This is
a WITHIN5SECOND BUCKET BARPROXY; underlying trade events can differ within
that bucket. It is not a contemporaneous bid/ask quote spread, sentiment,
fair value, carrying-cost estimate, order flow, delta or tradeable signal.
Actual receipt timestamps are not certified. No completed midnight-start candle
or final NQ2025+price is consulted.

Seven new columns only, source groupnext_curve:

    next_curve_available
    next_curve_pair_fraction
    next_curve_bucket_age_minutes
    next_curve_last_gap_atr
    next_curve_mean_gap_atr
    next_curve_gap_change_atr
    next_curve_log_paired_volume_ratio

Pair fraction is observed aligned_count/71expected prefix opportunities under
the fixed lag/window design, in[0,1]. Bucket age is nonnegative and may be large;
there is no model-side five-minute age cap or minimum coverage. Last/mean gap
use only observed alignable pairs, never price-filled bars. Gap change requires
two observations; with one pair it staysNone. Paired-volume ratio uses sums
from the SAMEobserved five-minute pair opportunities, log(next/front); it is
not total-prefix relative volume. Zero paired volume leaves ratioNone while
valid gap context can stayavailable. No quote or transaction-size information
is inferred from OHLCVvolumes.

Minimum pair count isone, not a performance-selected threshold. Invalid scale/
price/volume context makes available0and all FOURvalue fieldsNone; observed
pair fraction/age can remain known. An unavailable context does not remove the
current forecast. Last/mean gaps must be finite when available; drift/ratio
are optional as defined above. Detailed duplicate/invalid-source/bucket rules
belong to the feature protocol; no partial bad data silently filled or dropped
to choose a more favorable source. Quality/missingness explicitly preserved.

Feature snapshots retain every original v8field, target, contract, ATRand
eligibility. Metadata includes next_curve_source_latest/source_available_at,
next_curve_next_contract,aligned/expected counts and reason. Those source times
are maxima of ASSUMEDobservation availability (5m+60/native5s+60), not receipt
certifications, and must be<=that snapshot's cutoff. Original global
feature_source_latest is preserved; own source fences are checked separately.
No extra age/counter/contract covariate beyond the seven declared columns.

Four methods timesW1/W2=eight evaluations, feature setcurve_context equals
exact022deviations plus next_curve:

1. curve_baseline drops all seven: exact022control.
2. curve_blank keeps dimensions but masks all seven toNone.
3. curve_quality keeps true available flag,pair fraction,bucket age; every
   known nonmissing value among the four other fields becomes0while missing
   values stayNone.
4. curve_values keeps actual seven fields.

Values-minus-quality is the primary content contrast. Dimensions AND all
missingness indicators match, including single-pair drift and zero-volume ratio.
Quality-minus-blank adds the flag/fraction/age PLUSmissingness encoding, not
an isolated flag coefficient. Blank-minus-baseline measures dimension/forest
randomness effects. Values-versus-baseline mixes these effects; do not attribute
it alone to cross-maturity information. No individual gap-versus-volume ablation
or source-pair/expiry subset selected after scores.

Same Scott placement and leaf forest128trees,depth6,leaf20,maxfeatures.8,
seed271828, monthly last504closed scorable rows,min60and original fallback.
No new target transform, ridge, sample weight, kernel, predictor architecture,
learned alpha or loss. Mask copies dictionaries without mutating originals.
Only closed historical labels train the model. Current HOD/LOD/future/state/
target-certification remain absent from the publication query.

All1551eligible2019–2024sessions remain denominator, including sparse or
unavailable next-contract context. Missing forecasts and23uncertifiable targets
fail. Single contiguous immutable zone per extreme,tick.25,W1total50points,
W2total50*anchor/27000unchanged. Daily volatility stays closed-history only;
no cross-roll raw TR, production or execution. Calendar/ATR/vintage/receipt
limits inherited. Validation repeatedly reused, no independent confirmation.

Two freezes: fixed source/model/feature rules before generation; actual cache/
manifest/model hashes frozen before053scores. Placeholders are not invented
hashes. Any post-generation method/source correction requires explicit
invalidation/rebuild. No further lag, quality, pairing, phase, feature or model
grid after observing053results. Public artifacts contain permitted aggregate
evidence/hashes, not raw licensed prices or proprietary source redistribution.

Before scores: independent source pairing/bucket/lag/contract tests in feature
package; nine synthetic model tests passed for exact022baseline, equal dimensions/
missingness, fresh masked-value poison, current-target poison, source/cutoff/final
fences, monthly cache, sparse drift/volumeNone and invalid-context-known-quality
forecasts, caps/ticks. These tests are not predictive performance evidence.
Parent records full-suite count before PhaseA. After generation: legacy4130row
identity and all pairing/quality/value formulas independently reconstructed;
after scores exact022control, mask/forest/support/bandwidth/neff/grid/CDF/zone,
allmetrics/year/state/future/missing/fence/hash audits and paired temporal
comparisons. Report validation-only context availability/coverage without
changing the1551primary denominator. Preserve every negative result.
