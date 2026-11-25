# EXP-20261125-025 — distribution-sensitive forest partitions

25 November2026, frozen before scores. Hypothesis: squared error on two
log-extensions fails to distinguish conditional distributions sharing a mean.
Learn feature partitions from joint distribution embeddings while keeping the
conditional empirical support, weighting and Scott rectangle forecast unchanged.

Two objectives only. Fourier: log1p paired ATR extensions projected onto48
fixed Gaussian frequency vectors,16 at each scale .125/.25/.5, seed271828;
concatenate cosine/sine divided by sqrt48 (96 outputs). Coverage: binary joint
membership at the64 Cartesian start pairs from GRID=[0,.0625,.125,.25,.5,.75,
1.25,2] ATR, under each historical W1/W2 cap, ticks rounded exactly (128 outputs).
Train ordinary multi-output ExtraTrees squared loss on these vectors. No rare
label balancing or per-output scaling selected from validation.

Both use128 trees, depth6, leaf20, maxfeatures.8, seed271828, monthly fits,
504 ended sessions, min60; neighbor fallback below180. Same deviations context
as022. The targets are used for closed training rows only. Predictive sample
weights average inverse leaf sizes; original historical extension pairs remain
the support. Same Scott bandwidth, zero atoms,49-candidate-per-side approximate
grid and known-prefix constraints as022. Widths remain W1=50 points total,
W2=50*anchor/27000, floor to .25 tick. No activation or execution.

Two methods × two caps = four evaluations on all1551 eligible2019–2024 rows.
Missing predictions and23 unknown targets fail. Same frozen pre2025 cache,
no final2025+ prices, no added sources. Source/calendar/ATR/vintage limits inherited.
Report HOD/LOD/joint, missing, annual, realized-state and future-only metrics,
temporal block intervals and paired deltas versus013/009 and022. Validation
already consulted: exploratory comparisons, no independent confirmation.

Before scores test equal-mean/different-joint embeddings, fixed dimensions and
determinism, exact ticked coverage labels, current-label poisoning, future and
holdout rejection, normalized mass and caps. Full journal/hash/metric audit after.
