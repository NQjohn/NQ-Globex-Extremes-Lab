# EXP-20261125-040 — ordered prefix analogues

Frozen before scores,25November2026. Hypothesis: elastic similarity of the
observed six-hour trajectory provides different conditional analogues from
flattened forest features.023tested ordered hourly inputs in a forest;
this trial tests sequence distances on the SAME immutable hourlyv13cache.
No new price source or hourly extraction rule. All bars must be closed and
available under the original source policy at publication, no midnight-start
completed bar. Historical receipt/availability limitations remain inherited.

Three methods×W1/W2=six evaluations. Exact022full-context Scott baseline;
aligned sequence analogue; DTW sequence analogue. Each sequence has6ordered
hours and4fixed channels:close_z,range,rv,volume_share, normalized by original
publication ATR/anchor and observed prefix volume as in the source builder.
No aggressor/order-book claim. Hour incomplete/missing selected channel is
not imputed into a sequence. Missing sequence never removes an evaluation date.

Daily last504closed scorable candidate sessions. Retain complete6×4prefixes
for analogue matching, then choose max(60,ceil(complete_count/4)) nearest
sessions; equal conditional mass on ORIGINAL extension pairs. At least60
complete candidates and complete current query required; otherwise use the
unchanged full-context Scott forest as explicit fallback. Baseline forest
is prepared on EVERY valid query, even when analogue prediction is used, so
its monthly fit schedule and fallback forecasts reproduce the exact control.
Settings identical022(128trees/depth6/leaf20/maxfeatures.8/seed271828,monthly).
Analogues/scales update daily, a declared difference vs monthly baseline;
aligned vs DTW isolates geometry under identical data/cadence/K/scales.

Channel scale=IQR over all6hours of the closed complete candidate prefixes,
constant spread<=1e-6uses1. Input-only scaling, never labels/current future.
Local cost=mean of4squared channel-standardized differences. Aligned
distance=sum diagonal costs/6. DTW start/end fixed, steps horizontal/vertical/
diagonal, Sakoe-Chiba band1hour, minimum cumulative nonnegative cost/6;
not normalized by variable path length. Band0equals aligned. Repeated alignment
indices are distance operations, not added/altered market observations.
Stable chronological order breaks ties. No distance/warp/K parameter search.

Record complete counts, chosen historical session IDs, scaling and distance
limits in private journals. Current realized HOD/LOD/state not used; historical
target modifications cannot change selected IDs. Analogue support targets are
read after selection, from already closed cases. Separately the fallback
forest reads closed historical targets during preparation; its outputs are
not inputs to the sequence ranking. Scott kernel/candidate grid and caps
unchanged. Four-state mass from selected pairs, not current realized state.

All1551eligible2019–2024 primary denominator, missing forecasts and23unknown
targets fail. W1total50points,W2total50*anchor/27000,tick.25,single contiguous
zone per extreme,immutable journals. Final2025+closed,no live activation.
No040retuning, expanding039/L1038/mixture037/regime036/refinement034.

Before scores: exact aligned distance identity, known shifted-pattern DTW,
band cost bound, direct-sampler current poison, historical-label-independent
selection, original-pair support, baseline/incomplete fallback parity, guards/
caps/ticks/mass and full tests. After scores: full hourly source lineage,
022baseline parity, chosen IDs/time/completeness/target-independent ranking
reconstructed from source inputs, metrics/year/state/future and paired block
intervals vs aligned and best022W1/031W2. Validation reused, probabilities
uncalibrated, inherited calendar/ATR/vintages, no improvement presumed.
