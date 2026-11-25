# EXP-20261125-021 — honest support and residual transport

Frozen before scores on 25 November 2026. Hypothesis: reusing labels both to
partition feature space and to estimate leaf mass overstates narrow local modes.
Separate partition fitting from density estimation, and test whether transporting
chronological calibration residuals removes conditional location bias.

Six methods: honest or transport, each with log1p ATR-normalized extensions,
log1p point extensions, or square-root point extensions. This separates the
fixed point-width objective from ATR-dependent target geometry. Same deviations
feature group as reference 013. Up to 1260 closed training sessions, min 60;
monthly fits, nearest-neighbor fallback below 180. Honest fitting uses alternating
closed rows for partition fitting and support; transport fits first two-thirds
and calibrates on the final third (minimum 60). No current label enters either.
Parameters are fixed in src/models/honest_density_v11.py and the config before
execution. No within-experiment tuning after scores.

128 ExtraTrees, depth 6, leaf 20, max features .8. Transport uses two LightGBM
regressors, 120 iterations, learning rate .04, 7 leaves, depth 3, minimum 30,
L2 10. Seed 271828. Residuals are paired, inverse transformed and clipped at zero.
Transport scenarios are estimated predictive distributions, not market observations.
Exact weighted rectangle selection, one contiguous zone per side, tick .25,
W1 50 points, W2 50*anchor/27000. No widening or mutable forecasts.

All 1551 eligible 2019–2024 sessions; missing predictions and 23 uncertifiable
targets fail. Final NQ 2025+ closed. The existing cache is the only market input.
Report HOD/LOD/joint, missing, annual, extension state, future-only and temporal
block uncertainty. Compare paired against 013 W1 and 009 W2; repeated validation
and six-model selection remain exploratory. No production activation.

Tests before scores: future-label rejection, current-label poisoning, transform
roundtrip, normalized finite mass, backward-fit rejection, cap/tick constraints.
After scores independently audit journal metrics, timestamps, widths and hashes.
