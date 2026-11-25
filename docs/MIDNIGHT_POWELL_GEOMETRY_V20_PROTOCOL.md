# EXP-20261125-029 — observed Powell-port geometry

Frozen before scores,25November2026. Hypothesis: recently formed, not yet fully
traversed OHLC gaps/reversal-candle ranges condition remaining HOD/LOD locations.
This tests features beyond the standalone delayed-ATP projections in NahomV17.
Current ATP remains unavailable at midnight and is not used or partly substituted.

Reference is the existing research port src/features/nahom.py, originating at
8f9bfc5, derived from the user's personal PowellV11 rebuild, Pine blob
1cd665dc79dde1de72b48ef0347339e095d3081a. Preserve its exact source hash. No new
inspection or parity certification of the historical original or TradingView.
No proprietary source is copied; the existing reference function is imported.

Only same-contract, calendar-filtered, closed5m bars with source available_at<=
cutoff and timestamp+5m<=cutoff. Up to80h inventory plus10m pattern warmup.
Two contiguous bars required for OB flags, three for FVG. This continuity guard
is a documented research adapter, not a claim of exact original-script behavior.
Bull/bear FVG uses the port's explicit gap bounds and strong third candle.
For OB flags, our research zone is the preceding full candle high/low, not an
unverified Powell drawing. A zone is called active only when no later CLOSED
input bar has crossed its far edge (bull low<=lower, bear high>=upper).
This is a cutoff-known descriptor, never inferred live orders or resting liquidity.

30features: observed bar count/staleness, then for each FVG/OB bull/bear family:
24h signal count,80h active count, nearest active center signed ATR distance,
width/ATR, normalized known-age, nearest center above/below anchor. No active
candidate means missing distances, not zero prices. No current/future labels read.
Counts are of observed bars, not a claim of complete order-book history.

Two contexts: original deviations+Powell, compact base+market+external+Powell.
Unchanged smooth_scott only,128trees,depth6,leaf20,maxfeatures.8,seed271828,
monthly fits,504closed rows,min60,fallback neighbors below180. Four results
(2contexts×W1/W2). Matched legacy controls022/deviations and028/compact are
available; also compare with current best022W1/027W2. No within029 tuning.

All1551 eligible2019–2024 rows, missing forecasts and23unknown targets fail.
W1=50points total, W2=50*anchor/27000,tick.25,one contiguous immutable zone
per extreme. Source only the same hash-verified2017–2024 cache. Final2025+ closed.
Existing calendar/ATR/vintage/nominal-availability limits inherited. No production.

Before scores: third-close availability, later-cutoff traversal, future price and
target poison, foreign contract, gaps, delayed source, no18h prefix; reconstruct
all4130 features and preserve legacy values. After: full journal/hash/fence/tick/
cap/metric audit, annual/state/future metrics, paired block intervals and matched
incremental comparisons. Repeated validation remains exploratory.
