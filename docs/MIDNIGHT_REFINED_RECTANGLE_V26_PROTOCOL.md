# EXP-20261125-034 — numerical placement refinement

Frozen before scores,25November2026. Hypothesis: the approximate24quantile
candidate grid misses useful rectangle mass maxima of the existing022 Scott
distribution. No change of forest, targets, bandwidth, source or context.
Same022 deviations context, existing v8 cache only. Two methods×W1/W2=four
results: exact Scott control and refined selector.

Start from original selected rectangle; preserve it as incumbent. Rebuild the
same quantile grid, rank joint model mass and keep4highest seeds. Optimize
the interior and each one-zero face separately; both-zero also included.
L-BFGS-B with exact CDF mass gradient, maxiter30,ftol1e-10,gtol1e-8,maxls20.
Free coordinates bounded from1tick/ATR to max(historical extension,1tick/ATR).
Atoms atzero retain their exact point mass; their derivatives arezero away
from the discontinuity. Zero faces treated explicitly. No claim global optimum.

For each optimizer endpoint and incumbent, examine rounded tick offsets±1
on each axis, evaluate SAME mixture mass, accept only >incumbent+1e-12.
Original full width and probability vector retained. Final model mass never
decreases, but this need not improve actual coverage or calibrated probability.
No optimizer convergence or missing score can remove an evaluation date.
Optimization uses predicted distribution only, never current labels or hit flags.

Forest128trees/depth6/leaf20/maxfeatures.8/seed271828,monthly,window504,min60,
neighbor fallbackunder180, original Scott bandwidth all unchanged. Primary
all1551eligible2019–2024, absences and23uncertifiable targets fail. W1total50
points,W2total50*anchor/27000,tick.25,one contiguous zone per extreme.
Original journals immutable; refinement produces new retrospective as-of
research forecasts. Final2025+closed, no within034 tuning or production.

Before scores: CDF/analytic gradient vs finite differences, synthetic tick
enumeration and pure atoms, exact control parity, current-label poisoning,
mass monotonicity, cap/tick/future/final guards and full tests. After scores:
all lineage/metrics/year/state/future audits, exact022 control journals,
per-row mass monotonicity and unchanged state probabilities, changed-zone
counts, optimizer convergence and mass gains, paired block intervals vs022W1
and031W2. Validation reused; no independent confirmation, inherited source
calendar/ATR/IV-vintage limits, no success claim based on predicted mass.
