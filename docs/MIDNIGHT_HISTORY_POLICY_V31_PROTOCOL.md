# EXP-20261125-039 — expanding historical support

Frozen before scores,25November2026. Hypothesis: retaining older normalized
observations across more regimes improves conditional support versus dropping
everything beyond504sessions. Motivated by036 concentration losses, not a
window sweep. Expanding windows appear in the original project methodology;
this is a matched test under022 full context, Scott and unchanged sourcev8.

Two policies×W1/W2=four evaluations. Control selects last504closed scorable
rows; expanding selects ALL such rows available in the existing cache from
2017through publication. Runner train_window=100000 is an effectively uncapped
delivery limit, asserted larger than the entire source archive; not100000
synthetic observations. The model guards the entire delivered history before
truncation; future rows even in a discarded prefix are rejected. Never append
current/future outcomes, duplicate or fill observations, or open2025+.

Same128trees/depth6/leaf20/maxfeatures.8/seed271828,n_jobs1,monthly refits,
log1p original paired extensions, equal original training weights, unchanged
neighbors under180 and minimum60. Existing full022deviations context;
same Scott bandwidth rule/grid and caps. More support changes learned splits,
conditional weights and bandwidth, not only count. No capacity retuning.
Daily ATR/features remain their immutable publication values; no recomputing
daily volatility using future sessions, or TR across roll gaps.

Track available/selected counts at publication and earliest/latest selected
end, plus earliest end of the monthly fit. Cached fit count may lag current
available count within month. State climatology reference uses the selected
history for each policy, explicitly preserving original rolling504reference.
This is a benchmark statistic; no current realized state is an input.

All1551eligible2019–2024 primary denominator, absences and23uncertifiable
targets fail. W1total50points,W2total50*anchor/27000,tick.25,single contiguous
zone per extreme, immutable forecasts. No evaluation-date removal, numerical
034refinement,035coordinates,036reweighting,037mixture or038L1. Final2025+
closed, no production, no additional window/cap choice after039scores.

Before scores: synthetic>504history rolling exact parity including state
climatology, expanding support650 and direct sampler current-truth poison,
full-history future/order guards, scopes/caps/ticks and full tests. After
scores: source chronology and selected/fit history rebuilt per cutoff,
full022control parity including climatology, metrics/year/state/future/source
audits and paired block intervals vs control and conserved best022W1/031W2.
Report training count/effective support by policy. Repeated validation,
nonstationary old regimes and calendar/ATR/vintage limitations inherited.
More old data is a hypothesis, not a guarantee of30%or independent validation.
