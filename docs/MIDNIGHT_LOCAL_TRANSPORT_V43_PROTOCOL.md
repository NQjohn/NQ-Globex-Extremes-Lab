# EXP-20261126-051 — state-preserving local LOO log-positive transport

Prepared before scores,26November2026. One narrow representation hypothesis:
piecewise-constant forest weights may leave a local geometry mismatch between
query and historical neighbors. Correct positive severity locations by a small
within-state local regression while keeping original022weights and state masses.
There is no empirical proof that this mismatch explains the observed misses,
and no promised gain or30percent result.

This is NOTthe first residual transport in the lab.021fits globalLGBMmeans on
earlier history and transports uniform suffix residuals under log1p/root transforms,
with clipping that can change atoms.031uses archived forecast level errors;
024changes kernel coordinates;025changes partitions;037generatesGMMscenarios;
042transports future excursions across prefix barriers. Here the distinctive
mechanism is local original-forest weighting, state-specific logPOSITIVEseverity
and leave-one-out response exclusion, with no state-mass correction. A negative
result does not authorize a new ridge/predictor/transport grid under this ID.

Three methods timesW1/W2=six evaluations using ORIGINALv8deviations context:
local_baseline exact022, local_zero plumbing control, local_loo adjustment.
The zero control returns original y directly with no exp/log roundtrip, retaining
bitwise baseline zones/masses/probabilities. It is a software control, not a
statistically independent experiment. No new archive, prices, calendar or features.

Original022MonthlyDistribution unchanged:128trees,depth6,leaf20,maxfeatures.8,
seed271828, monthly last504closed scorable rows,min60and original neighbors
below180. Save support rows/order at the ORIGINALMONTHLYFIT. Assert target_pairs
of those rows equals base.y at fit boundary. Keep their covariates throughout
that month even when the incoming rolling history slides. Never pair cached y
with a newer history's rows. Below180, return original neighbor support exactly;
do not guess its row mapping or introduce a different regression fallback.

Three fixed causal covariates, independent of width cap:

    x_raw = [(observed_H-anchor)/ATR,
             (anchor-observed_L)/ATR,
             log(ATR/anchor)]

Finite positive anchor/ATR and prefix containing anchor are required. Fit median
and IQR on ORIGINALmonthly support rows only; IQR STRICTLY<1e-6 becomes1,
otherwise use IQR. Standardize query using this cached scaler. No query-derived
scaling, extra path predictor or variable selection. Current labels, future
extremes, realized state and target certification are never covariates.

For each original historical state s=1,2,3, use only same-state positive-weight
rows. Active target axes are Hfor1,Lfor2,bothfor3. Let z=log(y_positive), not
log1p. State0and all zero-weight rows stay EXACTLYunchanged. For each row i,
remove its response/covariates/weight from the regression. Normalize OTHER
positive weights v tosum1and effectiveN=1/sum(v^2). Require effectiveN>=20;
otherwise that point gets slope0and direct original values, no log/exp roundtrip.

The numerical guard has a fixed operation order, not a tunable tolerance:
normalize the FULLstate weights u once, then for excluded i compute

    remaining = 1-u_i
    square = sum(u*u)-u_i*u_i
    effectiveN_other = remaining*remaining/square

Compare this computed value DIRECTLY>=20. Algebraically equivalent explicit
renormalization can straddle20by a few floating-point ulps (21equal weights is
the test fixture); the frozen rank-deletion formula governs admissibility.
No new epsilon threshold is selected after metrics. Audit compares both formulas
within floating error and reports boundary straddles, not false data failures.

On the OTHERrows, center standardized x and z by their normalized weights.
Solve the local ridge slope

    B = solve(effectiveN*Cov_v(x,x)+10I,
              effectiveN*Cov_v(x,z))

This minimizes effectiveN*weightedSSE+10||B||^2 with an UNPENALIZEDintercept.
The intercept cancels in the adjustment. The research implementation uses rank-deleted moments,
symmetrizing covariance for numerical precision. Independent audit can explicitly
exclude i and solve the equivalent4*4intercept-design system with diagonal
penalty[0,10,10,10]. Regularization10and effective-size20are frozen validity/
method definitions, not selected by validation or expanded into a grid.

For an eligible point, apply only its active axes:

    z_i_adjusted = z_i + (x_query-x_i) @ B_minus_i
    y_i_adjusted = exp(z_i_adjusted)

Skip an exactly zero shift by returning original values directly. No clipping,
tick-flooring of centers, widening or rejection of observations. Nonfinite slope,
shift or exp, or changed numerical state at the original1e-9threshold, reverts
the ENTIREstate to its original values, including previously adjusted points.
Record reason. This preserves states/atoms exactly rather than silently clipping
a positive extension into zero. Positive extensions preserve prefix support and
H>=L, but do not guarantee arbitrary price support or absence of extrapolation;
an unbounded Scott law does not guarantee every implied LODprice is positive.

Finite exp alone is insufficient: transformed values must also have finite
squares under float-domain overflow checks for downstream Scott moments. When
publication data are supplied, Hknown+extension*ATR and Lknown-extension*ATR
must remain numerically finite too. These are machine-domain safety checks,
not learned magnitude caps, price thresholds or extra performance gates. Any
failure rolls back the whole state; a finite1e200scenario is not accepted merely
because its exponential itself fits in float64.

Diagnostics eligible_rows/sparse_rows and min/max_other_neff describe ONLY
attempted rows before any early whole-state numerical fallback; attempted_rows
and explicit counter_scope make that limitation visible. A failing numerical
solve may stop before returning its neff. adjusted_rows counts the FINALchanged
points after rollback, so an eligible attempt does not imply retained adjustment.
Sparse states and query extrapolation remain limitations even with ridge.

Record compact FINALdiagnostics after rollback: maximum absolute log-positive
shift and maximum absolute support displacement in ATRunits (identity/fallback0),
plus whether query standardized geometry lies outside the fixed monthly support's
coordinate-wise min/max range. The range flag is diagnostic only, not a fitting
gate or new feature. Below180neighbors have no retained geometry mapping, so
the range flag isNone; the baseline also has no new geometry diagnostic fit.
Zero-control has shift/displacement0and can share the cached range check.

Point identities/order and weights remain, but their POSITIONSchange: these are
estimated predictive scenarios, not new market observations or unchanged empirical
support. Pairing is retained, not necessarily ranks or the original severity copula.
Four state probabilities and effective support remain exactly022. Weighted variance,
Scottbandwidth and candidate quantiles/grid are recomputed under the SAMErule.
No calibrated-density or success-probability claim follows from transport.

Leave-one-out excludes ownresponse from the additional local regression only.
Original forest partitions/weights still use closed historical labels, so this
is NOTa fully honest out-of-sample density estimator. Resubstitution shrinkage,
sparse effective support and correlated predictors can still impair uncertainty.
No current realized state is used to choose a component; states are historical
scenario labels, and all remain in the current predictive mixture.

All1551eligible2019–2024sessions remain denominator; missing forecasts and23
uncertifiable targets fail. One contiguous immutable zone per extreme, tick.25,
W1total50points,W2total50*anchor/27000. Daily volatility uses closed history;
no raw rollover TR, new market data, completed midnight-start candle or final
NQ2025+price. Calendar/ATR/vintage/receipt limits inherited. No production or
execution. Validation repeatedly reused, no independent confirmation or parameter
search. Original v8input already exists; one code/config/modelhash freeze before
any051scores suffices, with no feature/archive generation step.

Before scores: independent weighted4*4intercept solve, ownresponse poisoning,
other-neff rather than raw count and fixed boundary ordering; atom/state/weight
immutability, whole-state numeric rollback without clipping, monthly support/
scaler alignment, direct current-label poison, exactbaseline/zero controls,
small-history passthrough, cutoff/backward/final fences and caps/ticks. Nine
targeted synthetic tests passed; parent records full-suite total before freeze.
After scores: exact022andzero parity, independent LOO slopes/covariates/state
diagnostics/transformed points, p4/climatology/neff preservation, source/support/
weight hashes, original-rule bandwidth/grid/CDF/zone audit and allmetrics/year/
state/future/fence checks; paired temporal intervals on all eligible dates.
Preserve negative outcomes; no predictor, threshold, ridge or transport variant
retuning after051scores. No licensed prices or proprietary source redistributed.
