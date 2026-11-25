# EXP-20261125-030 — combine predictive mass before selecting zones

Frozen before scores,25November2026. Hypothesis: mixing distributions from fixed
feature contexts can reduce conditional-mass estimation variance without the
discontinuous expert-zone selection tested in017/019/020. No union of zones,
retrospective expert choice, or widening of the published intervals.

Three prespecified contexts from the same v8 snapshots: reference deviations
(base,market,external,path,liquidity,deviations), compact(base,market,external),
and volatility/path(base,path,vol_math). Three ordinary leaf forests share the
same closed training rows, targets and monthly fit dates. Assert exact support
and training metadata alignment before combining weights.

Each member mass is mixed with5%uniform mass on the historical paired support.
Compare equal arithmetic pooling and equal logarithmic pooling (normalized
geometric mean). A third control uses only the reference mass with the SAME5%
uniform shrinkage, separating pooling from regularization. No tuning of the
prior share or member set after scores. Fallback below180 uses reference neighbors.

All underlying models and placement remain unchanged:128trees,depth6,leaf20,
maxfeatures.8,seed271828,monthly fit,train504,min60,Scott smoothing with exact
zero atoms and the existing candidate grid. Source only original v8 features,
no native-receipt assumption or Powell geometry added in this experiment.
State probabilities derive from pooled historical pairs; kernel mass is not a
calibrated success probability. Logarithmic pooling can become too concentrated:
this is a testable risk, not a promised improvement.

Three methods×W1/W2=six results. Same1551eligible2019–2024 sessions; missing
forecasts and23uncertifiable targets fail. W1=50total points per zone,
W2=50*anchor/27000,tick.25,one contiguous immutable zone per extreme.
Final NQ2025+ remains closed, no new raw source opened. Source/ATR/calendar/
vintage limitations inherited; repeated validation remains exploratory.

Tests before scores: exact pooling formulas, normalized positive mass, current
truth poison, future labels/holdout rejection, support alignment, tick/cap.
After scores: all journals/hashes/fences/metrics/annual/state/future audited;
paired temporal block differences versus022W1/027W2 and shrinkage control.
Record every failure, no model promotion or production activation.
