# EXP-20261125-032 — variance-clock target normalization

Frozen before scores,25November2026. Hypothesis: a closed-session daily ATR
reacts too slowly to publication-time variance conditions. The v8 variance
clock estimates remaining variance from <=60 already closed session profiles,
minimum20; its prefix ratio compares observed pre-midnight variance to the
expected prefix variance. These features already exist; no new price input.

Distinct from014 daily-scale target experiments: remaining intraday variance
and a within-session rate update, using the022 Scott selector and fixed022
deviations context (base,market,external,path,liquidity,deviations).

Three methods,each W1/W2: exact ATR control; clock sigma only; updated clock.
Factor clock=clip(clock_expected_sigma,.05,4). Updated factor=
clip(clock_expected_sigma*sqrt((1+clip(clock_prefix_ratio,.25,4))/2),.05,4).
The equal variance blend and all clips are fixed engineering stabilizers,
not validation-selected coefficients. Missing/nonpositive sigma:factor1.
Missing/invalid ratio:ratio1,flagged; zero ratio is valid. All quantities are
available at the individual historical publication. No completed midnight bar.

Normalize each closed training target by its own publication ATR*factor;
query uses its own factor. Monthly leaf forest128trees,depth6,leaf20,
maxfeatures.8,seed271828,trainwindow504,min60; under180 existing neighbor
fallback. Return samples in ORIGINAL query ATR units, then unchanged Scott
rectangle placement. Input context remains original ATR-normalized context.
Exact zeros and paired dependence retained; no source forecast selection.

Primary score all1551eligible2019–2024 sessions, absences and23uncertifiable
targets fail. W1 total50points/zone; W2 total50*anchor/27000; ticks.25;
single contiguous zone per extreme, immutable journals. Final2025+closed.
No per-year selection, tuning within032, production, or widening.

Before scores: exact synthetic control parity, current-truth poisoning,
formula/missing/clipping, conversion back to original ATR, mass/ticks/caps/
prefix, future-source/history/backwards/final reserve tests. After scores:
full control parity against022 Scott, source hashes and all metrics/years/
states/future recomputed; scale factors independently recalculated from
immutable source features. Report paired block intervals vs022 W1 and031 W2.

Clock is an estimated conditional variance, not realized remaining variance.
It inherits v8 calendar/ATR/source-vintage/receipt limitations. Validation
repeatedly consulted: exploratory only, no independent confirmation claim.
