# EXP-20261126-049 — stack two unchanged source-specific Scott laws

Prepared before scores,26November2026. Hypothesis: one learned recent-history
mixture weight can combine complementary predictive distributions without
changing either source law. This is narrower than adaptive daily expert routing
and does not promise30percent or any coverage gain.030pooled fixed weights
from three contexts with5%uniform shrinkage BEFORE a common Scott smoothing.
Here there are two exact KDE laws with separate bandwidths, and a scalar learned
from causal archived log-likelihoods. No weight pooling followed by one new KDE.

Sources fixed before metrics:022/smooth_scott__deviations and
027/smooth_scott__native_compact, original columns/hyperparameters. Source027
also changes context; a gain would not identify a causal effect of native inputs
alone. Existing nativev18cache contains every original v8snapshot unchanged,
including contracts, anchors, ATR, observed prefix, targets and eligibility.
Use that cached source only, no new raw prices or current TradingView chart.
Native5s timestamps require timestamp+5s+assumed60s<=cutoff. Real receipts
remain uncertified; missing native values use the original imputation policy.

All four methods timesW1/W2 =eight evaluations: mixture_reference exact022,
mixture_native exact027compact, mixture_fixed alpha.5, mixture_learned alpha.
Same monthly leaf forests128/depth6/leaf20/maxfeatures.8/seed271828, last504
closed scorable rows, min60and original neighbor fallback below180. Each source
keeps its own paired support/weights, weighted variance, effective support and
original Scott bandwidth. Minimum source bandwidth is .25/ATR; PDF helper also
applies the same1e-8numerical floor as interval_mass. No smoothing parameters
or source features are chosen anew. Current query excludes outcome information.

Declare common normalized coordinates u=(HOD-observed_H)/ATR and
v=(observed_L-LOD)/ATR using the same CURRENT ATR for both source laws.
Dominating measure is (delta0+Lebesgue on positive reals) squared. Source centers
and realized coordinates<=1e-9select atoms, matching existing interval_mass/states.
For a realized zero coordinate, select kernels whose corresponding center is an
atom and contribute factor1. For positive coordinates select positive centers and
use Gaussian PDF divided by bandwidth*Phi(center/bandwidth). Weighted sum over
compatible paired kernels gives mass at(0,0), one-dimensional density on an axis,
or two-dimensional density in the interior. Log-sum-exp/log-normalizers avoid
underflow. A numerically nonfinite density with compatible positive-weight
kernels is an error, not silently labeled structural zero. Finite log-densities
are NEVER floored, including values below log(1e-12).

Both experts are comparable under this same measure and coordinate convention.
Physical-price Jacobians are state-dependent but constant in alpha, so they do
not change its optimum. This is a declared continuous/atom predictive model,
not the exact probability of each discrete market-price tick. Its source-specific
interval masses integrate the same kernels. f_alpha=alpha*f022+(1-alpha)*f027,
alpha in[0,1], is normalized under the mixed measure and its state masses are
the same convex combination. No fabricated pairs or Cartesian-state support.

PhaseA archive is private data/processed/kernel_likelihood_archive_v41.json,
all2065midnight rows2017–2024. Build source forecasts before attaching current
labels; likelihood-at-truth becomes usable only after session end. Preserve
source availability versus target certification as distinct fields. Complete
pre2019causal forecasts from existing caches, and independently replay source
2019–2024to verify original source zones/mass/state probabilities/bandwidth and
fit chronology. This does not alter the immutable source journals. Public manifest
records hashes/counts/lineage, no licensed prices or raw payload redistribution.
Archive code/schema/hyperparameters are frozen BEFORE generation; no049mixture
scores until PhaseA finishes and verified archive/manifest/model hashes are put
into config and a second freeze committed. Do not hash a self-referencing mutable
PhaseBconfig into its own archive manifest; capture frozen generation inputs instead.

Schema top-level rows: session,mode,contract,cutoff,end,label_available_at,
forecast_available_at,feature_source_latest,target_certifiable, optional realized_state,
sources. Source keys exactly022_deviations/027_native_compact, each with
forecast_available, log_density_at_truth, log_density_is_zero and original training/
model-fit chronology. Finite likelihood is a JSONnumber; exact-minus-infinity is
None with log_density_is_zero=True. Missing forecast or unknown target is None
with zero=Falseand its availability/certification flagFalse, not structural zero.
Target certification is physical raw-label/prefix quality independent of ATR;
paired forecast availability separately guarantees valid source scale for density.

At each first valid monthly publication, filter archive end<=cutoff AND
label_available_at<=cutoff BEFORE target certification or truth-log values are read.
Then require two source forecasts and certified target, source publication/features/
training/fit timestamps<=its original cutoff. Use last252eligible paired forecasts,
min60. One alpha shared acrossW1/W2; current/future truth log-likelihood never
read. Cache fit/fallback for the month, no refit when labels close midmonth.
Nominal forecast cutoff/end-label availability are research assumptions, not
certified real receipt timestamps. Poison tests change fresh future likelihoods.

Fit the closed-data objective

    [-sum(log(alpha*f022+(1-alpha)*f027)) + 5*(alpha-.5)^2]/n

ridge10toward.5. It is convex in alpha with strictly convex quadratic penalty.
Use scipy minimize_scalar bounded[0,1], xatol1e-10,maxiter2000, deterministic,
no random start/grid. Evaluate exact endpoints0and1and prior.5explicitly along
with finite returned interior point. Select minimal objective; exact ties favor
closest to.5then smallest alpha. A zero-density endpoint has infinite objective
when it discards the only nonzero expert for any informative row, and cannot win.
Analytic derivative uses stable log ratios; forbidden endpoint signs are infinite
inward. Store finite derivative orNonewith explicit finite/sign fields, never
misreport a JSONnonfinite value as measured finite gradient. This is not a
global statistical validation; numerical success/KKT diagnostics are recorded.

If BOTHsource log-densities are minus-infinity, true mixture density is0for ALL
alpha. For optimization only use the COMMON constant-log(1e-12)penalty, derivative0;
keep these rows in the selected training set/counts and never add predictive mass.
The true aggregate training log-score then remains minus-infinity, explicitly
flagged. This finite surrogate is not an unqualified proper absolute log-score.
Do not clip finite-but-small likelihoods. If every row is double-zero, alpha.5is
determined by the prior only, recorded as fallback. Short history or optimizer
exception/nonfinite fit also retains.5. A finite returned optimizer result can be
used despite nonconvergence with status/message/iterations/evaluations recorded;
no unreported retries, larger budgets or alpha grids after observing results.

Controls retain their original candidate grids, ensuring exact source parity.
Both mixture methods use the SAMEunion of each source's original rounded high
starts and low uppers. For each pair, mass is alpha*M022+(1-alpha)*M027using
each source's own bandwidth/CDF. Choose stable first maximum; one contiguous
immutable zone per extreme, current ticked span. No averaged bandwidth or
post-mixture smoothing. Because union grid is richer, alpha1need not produce
the same zones as control022; endpoint density equivalence is not grid equivalence.
Primary contrast learned-minus-fixed.5isolates alpha fitting with matched grid.
Control contrasts also change candidate search, so attribute results accordingly.

All1551eligible2019–2024sessions stay denominator. Missing forecasts and23
uncertifiable targets fail. Unsupported realized state/zero point density does
NOTby itself imply a zone failure: actual finite-width membership is scored
separately. W1total50points,W2total50*anchor/27000,tick.25,caps unchanged.
Final NQ2025+closed, no completed midnight-start candle, cross-roll raw TR,
production or execution. Calendar/ATR/vintage/receipt limits inherited. Library
selection uses previously consulted validation; no independent confirmation.

Costs: PhaseA replays two existing monthly source models over cached2017–2024
features and calculates scalar closed-truth densities; it does not scan new raw
prices. Learned alpha is one-dimensional and monthly. Mixture publication
evaluates at most the Cartesian union of two49-per-side source menus, roughly
four times one source's candidate pairs, with two CDF matrices. This is a
bounded computational increase, not a wall-time guarantee or license to change
candidate grids after metrics. Full covariance training or new price models are
not introduced. Better log-score can still worsen primary rectangle coverage.

Before scores: mixed-measure four strata/PDF normalization, atom threshold and
tiny-bandwidth floor, finite-tail no-clipping, source grid/CDF/control parity,
two distinct bandwidths, convex objective/analytic derivative and endpoints,
double-zero constant without fabricated support, fresh-future/current-label poison,
cache/fences/native timing, caps/ticks and exact prior fallback. Fourteen targeted
synthetic tests passed. Parent records full tests/source PhaseA audit before
PhaseBfreeze. After scores: all hashes, source controls, closed log-likelihood
selection, alpha objective/gradient/KKT, separate CDFs/union selectors and state
mass, metrics/year/state/future/missing and paired temporal intervals. No archive,
bandwidth, source, penalty, window, grid or optimizer mutation after generation
without explicit invalidation and rebuild. Preserve every negative result.
