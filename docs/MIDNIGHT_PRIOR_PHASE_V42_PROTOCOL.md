# EXP-20261126-050 — last closed session's phase variance concentration

Prepared before feature generation and scores,26November2026. One information
hypothesis: the temporal concentration of variance in the LASTclosed session may
help distinguish the remaining-extreme distribution beyond existing level and
current-prefix summaries. It does not assert persistence or a causal economic
effect. This is new context, not another density/alpha/architecture retuning.

Code/registry review: v8daily_vol_features exposes full-session RV1/5/20 and
other daily levels. clock_features averages up to60closed clock profiles;
032uses clock normalization.023/027/040and044–047describe the CURRENT
observed prefix. Prior-day high/low/body and weekly VWAP do not expose the
last session's separate phase variance shares. The raw prior clock profile
already contributes to some internal averages; its individual three-share shape
is not directly supplied. Novelty is this specific lagged representation, not
universally new market data or proof that other features contain no related signal.

Stored error evidence does not justify a missing-forecast repair as a route to30:
only6missing predictions and23unknown targets, with overlap, remain failures.
022state calibration already reasonable and048did not improve joint coverage.
Many measurable misses lie far outside zones. These facts motivate looking for
conditional input information; they do NOTprove that prior phase shape predicts
those misses or will improve any score. No new error-oracle correction is used.

Features use only existing2017–2024same-contract five-minute source bars and
the frozen product-specific NQcalendar/quality policy. At each publication choose
the last OPENcalendar session whose end<=cutoff BEFORE checking its quality.
Require the selected prior session's original globex.training_valid status,
same outright contract as current snapshot, exact admissible bar grid and closed
availability. If the last candidate is bad, missing, different-contract or has
zero/nonfinite total variance, context is missing; NEVERskip to an older usable
session. Keep every current eligible session/prediction and all original targets.
The feature builder's own protocol fixes detailed grid/quality and provenance.

Reuse exact v8log_increments: log(close/previous_close) for contiguous5minute
same-contract bars, otherwise log(close/open). Thus no cross-gap or rollover
return enters. Let totalRV=sum of squared increments over the selected complete
prior session. Attribute each increment by its CURRENTbar timestamp in NYtime
to four fixed clock phases:18–00,00–09:30,09:30–16,16–session_end.
Only active NQcalendar bars count. These boundaries define observational windows;
they are not assertions of official NQor cash-equity trading hours. Holidays,
early closes and pauses follow the product calendar, not a weekday proxy.

Four new columns only:

    prior_phase_available
    prior_phase_00_0930_share
    prior_phase_0930_1600_share
    prior_phase_1600_end_share

Each share is phaseRV/totalRV. The18–00share is implicit1minus the three
others. No ATR normalization of targets or width is changed. A phase with no
active bars under the declared calendar has zero variance; this does not certify
the holiday window. Missing required bars remain missing, not fabricated zero.
Available flag1requires all three finite shares in[0,1]and
sum<=1. Flag0leaves three sharesNone. No extra age, volume or calendar covariate.
Past phase age/quality/contracts remain metadata for audit only.

Append four columns to legacy-preserving snapshots; do not change old features,
labels, contracts, ATRor eligibility. Source metadata includes prior session,
contract,end,latestbar availability,context available_at=end,reason,expected/
observed bars and calendar status. Both current/historical contexts require
own source_end/source_latest/available_at<=that snapshot cutoff. Source contract
must match whenever available. Original feature_source_latest is preserved;
new context has its own explicit fences. No raw licensed prices are published.

Four methods timesW1/W2=eight evaluations, original022deviations context:

1. phase_baseline drops the four new columns entirely: exact022control.
2. phase_blank keeps their dimensions but masks ALLfour toNone.
3. phase_availability keeps true availability flag; each KNOWNshare becomes0,
   while each missing share staysNone. Its missingness indicators match values.
4. phase_values retains the actual four new inputs.

All methods use original Scott/leaf forest128trees,depth6,leaf20,maxfeatures.8,
seed271828,monthly last504closed scorable rows,min60and existing fallback.
No new architecture, target loss, sample weighting, kernel, grid or optimizer.
Histories and current feature dictionaries are copied when masking, never mutated.
Current HOD/LOD/future/state/target-certification remain unavailable to prediction.

Primary contrast values-minus-availability isolates share content with equal
dimensions AND missingness patterns. Availability-minus-blank diagnoses known
missingness/availability information; blank-minus-baseline diagnoses dimension/
forest-randomness changes. Extra constant dimensions can change splits; do not
attribute that effect to new market information. Comparing values directly with
baseline also combines these effects and is not the sole attribution test.

W1total50points,W2total50*anchor/27000,tick.25,one contiguous immutable zone
per extreme. All1551eligible2019–2024sessions remain denominator. Missing
forecasts and23uncertifiable targets fail. Final NQ2025+closed; no completed
midnight-start candle, cross-roll raw TR, production or execution. Daily ATR
remains closed-history-only. Calendar/ATR/vintage/receipt limits inherited.

The last session's shape can be noisy or stale after long closures, and its
calendar/contract-driven missingness may be predictive without containing price
information. Controls isolate those possibilities. The three shares cannot
represent arbitrary prior paths or identify an economic mechanism. No global
optimum/coverage promise follows from adding observable inputs. Validation has
been repeatedly consulted; all differences remain exploratory, not independent
confirmation. No rolling-window, phase-boundary or feature-selection grid.

Two freezes: PhaseA source/model/feature code and parameters committed before
cache generation; immutable feature manifest/counts/hashes then frozen before
PhaseBscores. No generated hashes invented beforehand. Feature generation never
reads NQ2025+prices. Any post-generation source-method mutation requires explicit
invalidation/rebuild rather than silently updating an old manifest.

Before generation/scores: gap/roll/cutoff/calendar tests in feature package;
baseline exact022; equal dimensions and availability/values missingness; fresh
masked-value poisoning; direct current-target poisoning; own source timing/
contract fences, monthly cache/backward guard, missing-context predictions and
caps/ticks. Six model tests passed on synthetic fixtures. Parent records full
test total before PhaseA. After generation: alllegacy features/targets unchanged,
source selected before quality, same-contract/gap-safe phase formulas and valid
availability counts independently reconstructed. After scores: exact022control,
all methods/years/states/future/missing metrics, weight/support/bandwidth/CDF/
zone/fence/hash audit and paired temporal intervals for the matched contrasts.
Preserve negative results. No phase, source-eligibility, window or model retuning
under050after reading results.
