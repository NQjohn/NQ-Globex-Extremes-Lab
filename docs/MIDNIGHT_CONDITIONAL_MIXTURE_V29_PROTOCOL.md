# EXP-20261125-037 — conditional parametric severity density

Frozen before scores,25November2026. Hypothesis: conditional smooth severity
distributions can interpolate/extrapolate beyond a small reservoir of paired
historical labels. Distinct from016 quantile/copula and021 residual transport:
joint Gaussian mixtures of observable context and positive log extensions,
conditioned analytically at the current observable context. No return forecast
or execution. Scenarios are model predictions, NEVER market observations.

Three methods×W1/W2=six evaluations: exact022 baseline; Scott forest with
compact six-feature context; conditional hurdle mixture with the SAME compact
context. Six inputs fixed:log_atr_price,observed_high,observed_low,path_rv,
path_position,return_360. Changes vs baseline alone mix context and density;
use compact control to isolate the density-family comparison.

Monthly last504closed scorable sessions,minimum60. Under180 use unchanged
compact neighbors. For mixture at>=180: median imputation plus missing flags,
median/IQR standardization from closed fit only, constant spread->1, flag
scale1, standardized input clip[-10,10]. Four extension states classified
with LogisticRegression C=.1,max_iter500,lbfgs,seed271828, no class balancing.
Absent historical states get zero mass; one-state fit uses empirical class
constant. No current realized state, total range, HOD or LOD is a feature.

For each positive state use its closed positive extensions only. Log-positive
severity axes standardized by state medians/IQR, constant spread->1. Fit a
joint full-covariance GaussianMixture of12input values/flags and1or2severity
axes, reg_covar=.05,max_iter100,n_init1,seed271828. Use1component for30–59
state samples,2for>=60. These are prespecified sample-size guards, no BIC or
validation search. Under30state samples or unconverged mixture: original
state-specific empirical pairs with equal conditional mass. Never drop a date.

Analytic Gaussian conditioning: update component weights by input likelihood,
conditional means/covariances via Schur complement. Symmetrize conditional
covariance and floor eigenvalues at1e-10 for numerical sampling. Integrate
with64fixed2D scrambled Sobol normal nodes per component,seed271828; a1D
severity uses first coordinate. Reuse same deterministic nodes across dates.
Back-transform state log severities with exp(clip(logy,-20,20)), record every
clipped value. This numerical range is NOT a cap/width change. Positive
scenario extensions remain>1e-9, preserving state bits; state0is an exact atom.

Scenario weights=state probability×conditional component mass/64. Empirical
fallback weights=state probability/state sample count. Renormalize and derive
the reported four-state mass from actual scenarios. Same original Scott
selector/grid and widths for all three methods. Monte Carlo/quadrature and
additional kernel smoothing are approximation limits, not independent data.

Primary all1551eligible2019–2024 sessions; absences and23uncertifiable targets
fail. Total capW1=50points,W2=50*anchor/27000,tick.25,single contiguous zone,
immutable journals. Final2025+closed, sourcev8 only, no037retuning or production.
Baseline forest128trees/depth6/leaf20/maxfeatures.8/seed271828,n_jobs1,
monthly504window and compact control share these original settings.

Before scores: Gaussian conditioning closed-form identity, exact baseline and
compact synthetic controls, direct-sampler current-label poison without a
selector cache, deterministic nodes/state masses, small-state empirical and
warmup fallbacks, scopes/fences/caps/ticks and full tests. After scores:
all source lineage/metrics/year/state/future checks, full022baseline parity,
scenario/clip/fallback/convergence counts, paired block intervals vs compact
control and best022W1/031W2. Validation repeatedly used, model class/state
probabilities uncalibrated, inherited calendar/ATR/vintage limits. No claim
that Gaussian conditioning or generated scenarios makes30%likely or achieved.
