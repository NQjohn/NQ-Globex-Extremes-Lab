# EXP-20261125-038 — robust split impurity with full context

Frozen before scores,25November2026. Hypothesis: squared-error partitions
on positive log extensions emphasize large label deviations even after log
compression. L1 absolute-deviation impurity may allocate partitions better
for narrow modal rectangle coverage. This is NOT a direct joint-coverage loss
and no improvement is presumed. Historicalv4 used absolute-error boosting of
central predictions; this trial changes ExtraTrees partitions of conditional
paired distributions, not central prediction loss or a residual correction.

Two methods×W1/W2=four evaluations: exact squared_error control and
absolute_error split criterion. Same original log1p(Hextension/ATR),log1p
(Lextension/ATR) targets and full022 deviations context. No compact context,
target-coordinate035change, mixture037, reweight036 or refinement034.
128trees/depth6/leaf20/maxfeatures.8/seed271828,n_jobs1,bootstrapFalse;
monthly,window504,min60,unchanged neighbors under180. No criterion/cap grid.

ALL closed original label pairs are retained after fit, including extremes
with large deviations. Query weights remain the same inverse matching-leaf
count rule, normalized across original observations. L1 affects partition
geometry only; never delete/downweight a label from the retained reservoir
because it missed a forecast or because its target was hard. No forest point
prediction is substituted for the historical support. Four-state probabilities
and Scott bandwidth respond to changed weights, same Scott rule/grid/caps.

Only closed history can fit split criteria; query realized HOD,LOD,state or
joint predictability is never read. No observed future target chooses an
experiment, a criterion or a date subset. Evaluation all1551eligible2019–2024,
missing forecasts and23uncertifiable targets fail. W1total50points,W2total
50*anchor/27000,tick.25,one contiguous zone per extreme, immutable journals.
Final2025+closed, originalv8 cache only, no activation or within038retuning.

Before scores: exact synthetic Scott control, all-pair support including a
large closed outlier retained, direct-sampler current-label poison without
selector cache, warmup parity, fences/caps/ticks/mass and full tests. A small
synthetic fit checked runtime/API only, no historical performance inspected.
After scores: source/journal/metric/year/state/future audits, full022control
parity, original support row counts, changed-zone/state-mass and effective
support diagnostics; paired block intervals vs exact control and best022W1/
031W2. Validation reused, probabilities uncalibrated, original calendar/ATR/
IV-vintage limitations inherited. No universal claim about all robust methods.
