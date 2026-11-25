# EXP-20261125-036 — closed-history regime weighting

Frozen before scores,25November2026. Hypothesis: conditional mass based on a
uniform rolling504-session reservoir adapts too slowly to changing regimes.
Separate a simple age effect from an observable covariate-distribution shift.
No current/future outcome or historical hit chooses weights.

Three fixed methods×W1/W2=six evaluations. Exact022 control; recency factor
2^(-age/63),where age=n-1-i in CLOSED TRAINING sample order at monthly fit;
or covariate ratio using last63fit samples vs older samples.63is a fixed
quarter-session convention, not a tuned half-life, verified calendar or grid.
Weights remain frozen until next monthly fit, matching forest support dates.

Ratio uses same022 deviations feature columns. Median imputation/missing flags,
median centering/IQR scale from closed fit rows only, constant spread->1;
missingness indicator scale1. LogisticRegression C=.1,class_weight=balanced,
max_iter500,solverlbfgs,seed271828 predicts recent-vs-old from features only.
Balanced posterior p clipped[1e-6,1-1e-6],odds=p/(1-p),prior=63/n.
Factor=clip(odds/(1-prior+prior*odds),.25,4),an estimate of recent/full input
density. Current query is never included in that fit. Age labels are known
without outcomes; fit may still overfit input drift. Covariate shift does
not ensure stable conditional outcome distributions or useful forecasts.

Multiply ORIGINAL conditional leaf weights by factors and renormalize.
Preserve paired target support/zero atoms; no resampling, synthetic returns,
forest retraining with sample weights, or removal of old evaluation sessions.
Recompute state masses and Scott bandwidth from resulting weights; same Scott
rule and candidate grid. This changes mass and bandwidth through weights,
not caps. Under180samples preserve existing neighbor fallback unchanged.

Original forest128trees/depth6/leaf20/maxfeatures.8/seed271828/n_jobs1,
monthly,window504,min60,original v8 cache/deviations context. No new price
source, no numerical034refinement, no target-coordinate035change.
All1551eligible2019–2024 in primary score, missing forecasts and23unknown
targets fail. W1total50points,W2total50*anchor/27000,tick.25,one contiguous
zone per extreme, immutable journals. Final2025+closed,no live activation.

Before scores: half-life identity/monotonicity, ratio factors independent of
all supplied outcomes, constant-input neutral ratio, support alignment,
unchanged warmup, exact synthetic Scott control, current-truth poisoning,
fences/caps/ticks/mass and full tests. After scores: independent lineage and
all journal metrics/year/state/future audits, full022control parity, weight
factor/support/time checks, paired block intervals vs exact control and
conserved best022W1/031W2. No reselecting63/clips/C after scores under036.
Validation reused; exploratory, no independent confirmation, source calendar/
ATR/IV-vintage limitations inherited.30%target, never assumed achieved.
