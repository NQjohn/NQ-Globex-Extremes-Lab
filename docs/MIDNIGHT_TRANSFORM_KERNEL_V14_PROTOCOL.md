# EXP-20261125-024 — transformed positive-extension kernels

25 November2026, frozen before scores. New hypothesis: uniform smoothing in ATR
coordinates over-spreads density near zero and under-resolves multiplicative tail
heterogeneity. Compare kernels in log1p(extension/ATR) and sqrt(extension/ATR),
preserving exact zero atoms. No model choices are adapted from current labels.

Same conditional forest, 504 closed rows, monthly fits, deviations features and
candidate starts as022. Scott bandwidth in transformed coordinates: weighted
standard deviation times effective support to -1/6, with floor T(.25/ATR).
For each candidate rectangle calculate transformed Gaussian CDF differences,
normalized on the positive half-line. Paired mixture weights unchanged. Original
extension-state probabilities unchanged because zero atoms are preserved.
The transform changes density estimation only, never the width or target.

Two methods × W1/W2 = four evaluations on all1551 sessions2019–2024.
W1=50 points total per zone, W2=50*anchor/27000, tick.25. Missing forecasts
and23 unknown targets fail. Same frozen pre-2025 cache; final NQ2025+ closed.
No hourly features from023 are used; this hypothesis was specified independently
of that experiment's scores. No parameter tuning within024 after scores.

Tests before scores: numerical density integration including transform Jacobian,
zero atoms, total mass, cutoff/current-label poison and width/tick constraints.
Report all metrics, annual/cohort/future-only, and paired temporal block intervals
against013/009 and best022. Repeated validation and inherited source/calendar/ATR
limitations remain explicit. Estimated masses are not calibrated probabilities.
No independent confirmation, production activation or execution system.
