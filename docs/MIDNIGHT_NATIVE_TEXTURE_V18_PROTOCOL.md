# EXP-20261125-027 — native five-second texture

Frozen before scores,25November2026. Hypothesis: five-minute OHLCV and rejection
counts lose intrabar return texture and candle-volume concentration which may
condition the distribution of remaining HOD/LOD extensions.

Only existing hash-verified Databento native5s cache2017–2024 is streamed,
never the original file containing final-test prices. Exact session and outright
contract, timestamp+5seconds+60seconds<=midnight, timestamps>=cutoff-6hours.
The60second delay is an explicit conservative research assumption: the cache
does not retain receive timestamps, so actual historical delivery is not certified.
No production/real-time-availability claim results. Report this limitation even
if scores improve. No forward fill or cross-gap close differences in RV.

Sixteen features over1h and6h windows (32total): observation coverage, signed
candle-volume ratio, close-location-volume ratio, RV, positive RV/bipower gap
share, uncentered lag1 return correlation, nonzero sign reversal rate, adjacent
return efficiency, volume near observed window high/low, top-decile candle-volume
share, return skew, RV share of last15minutes, unchanged-candle share, mean
bar range and log mean bar volume. Near-extreme distance=max(.25,.05*ATR).
At least120bars and60adjacent return pairs per window; otherwise values missing.
Daily ATR is inherited past-only. Gap share is a statistical proxy, not identified
jumps; signed candle volume is not buyer/seller aggressor delta, not CVD, and
large candle volumes are not transaction print sizes. No order-book inference.

Preserve every legacy field, eligible session and target. Missing native inputs
are imputed by the same model policy, never remove a session. Compare two contexts:
deviations+native and base+market+external+native. Fixed original leaf_forest and
smooth_scott;128trees,depth6,leaf20,maxfeatures.8,seed271828,monthly fits,
504closed rows,min60,neighbor fallback below180. Eight results (2×2×W1/W2).

W1=50total points per zone,W2=50*anchor/27000,tick.25. One contiguous immutable
zone per extreme. All1551eligible2019–2024 rows;23unknown targets and missing
forecasts fail. Final2025+ closed. Source/calendar/ATR/vintage limits inherited.
No tuning within027. Repeated validation remains exploratory.

Before scores: formula examples, current/future and foreign-contract poison,
gap/roll protection, duplicate rejection, no18h current prefix. Tests normalize
timestamps to ns to support pandas us-resolution dates. Reconstruct all feature
snapshots before scoring; full source/cache hash and legacy lineage audit.
After: metrics/annual/state/future, all journal fences/caps/ticks, paired block
intervals vs013/009 and022. Native missingness visible. No production activation.
