# v41 — paired source-kernel likelihood archive

Prepared before archive generation. Freeze this builder, tests, helper math and
protocol before invoking main. No archive generation is authorized by this
document alone: the parent launches it only after the freeze is committed.
This phase fits no mixture, calculates no mixture coverage and opens no final
NQ 2025+ prices. It prepares private closed-outcome inputs for a separately
frozen research experiment. No 30 percent result is presumed.

## Exact source identities

1. 022 `smooth_scott__deviations`: immutable v8 inputs and original groups
   base, market, external, path, liquidity, deviations.
2. 027 `smooth_scott__native_compact`: immutable native-texture v18 inputs and
   original groups base, market, external, native_texture.

The native augmentation must preserve every v8 snapshot field and legacy
feature value; keys, session order and all midnight dates must align. Verify
both source-input hashes, feature-group/configuration hashes, original journal
hashes and feature/bar provenance. Native receipt times remain uncertified:
closed native 5s inputs use the original assumed sixty-second availability lag.
Keep both the original minute timestamp and native assumed availability in the
source lineage. The archive's per-source latest timestamp is the maximum of
those applicable timestamps, and the row latest timestamp is the maximum over
the two sources; all must be no later than cutoff.

## Causal reconstruction and immutable controls

Replay both original Scott sources once per query, retaining all 2,065 midnight
rows from 2017–2024, including cold-start and invalid-input absences. Historical
eligibility first requires end<=current cutoff, then source.training_valid.
Take the last 504 such rows, minimum 60. Preserve monthly leaf-forest fitting,
128 trees, depth6, leaf20, max_features .8, seed271828, no bootstrap, n_jobs1,
and the original under-180 neighbor fallback. Median imputation uses the original
closed training rows. The two sources retain separate weights and separate
Scott bandwidths; there is no bandwidth recomputation after pooling.

Each source's SmoothRectangle caches its kernel across the W1/W2 calls, so its
sampler is called once for a publication and both cap renderings use that same
kernel. Finish both caps for both sources before attaching the current truth
likelihood. The current model query strips HOD/LOD, future extrema, realized
state and target-certification metadata. No completed midnight-start bar or
future fit label is introduced.

On every 2019–2024 row, require exact reconstruction of the immutable 022 or
027 forecast for both W1/W2, including zones, caps, rectangle masses, four-state
probabilities, Scott bandwidth, effective support, training metadata, missing
reason and closed-history climatology. Compare source snapshot fields too.
There are 1,551 parity rows per source/cap, 6,204 in total; missing rows are not
discarded. This replay is a technical control, not independent validation.

## Truth likelihood, mixed measure and structural zeros

Only after all source forecast calls, derive the existing physical extreme
state directly from finite HOD/LOD and a compatible finite observed prefix.
This physical target availability does not require ATR, usable features or
source.training_valid. It changes no source target admission or quality flag.
Log density is evaluated only when the source forecast exists and that target
is known; a published source kernel necessarily requires a valid current ATR.
Use the common current ATR coordinates
`[(HOD-observed_H)/ATR, (observed_L-LOD)/ATR]`.

The dominating measure is `(delta_zero + Lebesgue_positive)^2`. A source center
coordinate <=1e-9 is an exact zero atom. For a target zero coordinate, only
source atoms contribute, with mass one on that coordinate; a positive-center
Gaussian does not assign point mass to zero. For a positive target coordinate,
only positive source centers contribute through the original Gaussian density
truncated above zero, with the source's own Scott bandwidth and normalization.
Preserve the interval helper's numerical bandwidth floor. Sum weighted paired
components with logsumexp. The two coordinates stay from the same historical
support row. No independent marginal product or invented sample is used.

A finite log density is never clipped or floored. If no positive-weight support
component matches the target's atom/continuous state, log density is exactly
minus infinity. Serialize that as `log_density_at_truth=null` together with
`log_density_is_zero=true` and reason `structural_zero`. Unknown truth and
missing forecasts also have null density, but the zero flag is false and the
reason is respectively `unknown_target` or `missing_forecast`. Numerical
failure with theoretically positive density is an error, not a structural zero.
These log densities are not calibrated event-success probabilities.

## Private row schema and public manifest

Private output: `data/processed/kernel_likelihood_archive_v41.json`.
Public output: `data/manifests/kernel_likelihood_archive_v41.json`.
Each of the 2,065 private rows records session/mode/contract/cutoff/end,
label_available_at=end, forecast_available_at=cutoff, latest source time,
physical target_certifiable, realized_state and sources keyed exactly
`022_deviations` and `027_native_compact`. Each source contains forecast
availability, finite-or-null log density, structural-zero flag and reason,
training end/fit cutoff, source latest/native assumed availability, four-state
probabilities, bandwidth and missing-forecast reason. No raw prices, input
features, historical support centers or support weights are serialized.

Availability timestamps are nominal assumptions, not receipt certificates.
label_available_at governs use of a closed outcome; it does not make an unknown
label usable. forecast_available_at is nominal even for missing forecasts, so
the boolean is mandatory. A later consuming model must first enforce the
closed-outcome availability fence, then physical-target and paired-forecast
eligibility, before reading any stored log densities. No unavailable label
may select a current mixture weight.

The public manifest contains source/code/protocol/archive hashes and aggregate
counts, not log-density values or a new mixture score. Record counts by
2017–2018 and 2019–2024 phase, physical known/unknown targets, source forecast
availability, finite/structural-zero likelihoods, and paired one-source versus
both-source structural zeros. Count those pair-zero categories only when both
forecasts and the target are available. Preserve all four parity counts and
zero publication/training-fence violations. Hash source bar caches as binary
without decoding price rows. Writes are deterministic byte-immutable JSON:
rebuilding an existing artifact must match exactly. No runtime clock or
unrelated Git HEAD identity enters the manifest.

## Before generation and limits

Pure fixtures verify hand-computed atom/continuous densities, finite extreme
tails without density floors, exact structural zero versus unknown/missing,
current-label poison invariance, one cached kernel per source for both caps,
raw physical target availability without ATR, native alignment/availability,
immutable source forecast parity and byte-immutable output. Real row-count
assertions live in main rather than constraining fixture helpers.

The parent records full tests and the freeze before generation. Original width
caps, tick policy and reference journals remain unchanged. No licensed raw data,
proprietary Pine source or private archive is committed. Calendar, ATR proxy,
capture integrity, native assumed receipt and external-vintage limitations
remain. No production activation or independent performance claim follows.
