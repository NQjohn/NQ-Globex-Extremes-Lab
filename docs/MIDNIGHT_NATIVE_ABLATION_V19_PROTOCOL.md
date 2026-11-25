# EXP-20261125-028 — compact control without native texture

Frozen before028 scores, after027 analysis,25November2026.027's compact Scott
configuration beats prior W2 by one session, but it both removes path/liquidity/
deviations and adds32native features. That comparison does not isolate native
contribution. Hypothesis: evaluate the exactly matching compact context without
the32native columns to separate removal of legacy groups from native additions.

One unchanged smooth_scott model, columns base+market+external, train504,
monthly refits,128trees,depth6,leaf20,maxfeatures.8,seed271828,min60,
fallback neighbors below180. Original immutable v8 snapshots; their selected
legacy fields were verified identical to027. Two evaluations,W1/W2. No new
feature, source, hyperparameter search or temporal window selection.

All1551eligible2019–2024 rows;23uncertifiable targets and missing forecasts fail.
W1=50points,W2=50*anchor/27000,tick.25,one contiguous immutable zone per side.
Final NQ2025+ closed. Compare all metrics/annual/state/future and paired temporal
block differences with027/native_compact, plus022W1 and027W2 best observed.
If an ablation wins, retain it as an exploratory config only. No post-score
change under028, production activation, or independent-validation claim.

The source/ATR/calendar/vintage limitations remain.027's60second native delivery
assumption is irrelevant to the control, which uses no native texture columns;
it remains a limitation of the native side of the paired comparison.175tests
passed before this prespecified configuration; no new model implementation.
