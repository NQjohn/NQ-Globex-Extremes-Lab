# EXP-20261125-022 — smooth predictive mass, frozen before scores

25 November 2026. Hypothesis: exact optimization over a sparse empirical paired
sample overfits its discrete local masses. Smooth the same conditional forest
distribution with two prespecified bandwidth rules. No new data or width changes.

Source estimator: the reference monthly ExtraTrees leaf distribution, 504 ended
training sessions, same deviations features, min 60, neighbor fallback below180.
For each extension coordinate, use a nonnegative truncated Gaussian centered on
each historical normalized extension; zero extensions retain an exact point atom.
Conditional joint components have independent kernels, mixed using paired forest
weights. Bandwidth is weighted coordinate standard deviation times effective
sample size to power -1/6, floored at one tick in ATR units. Compare Scott and
half-Scott only; rule frozen before scores. Zero atoms are not smoothed.

Candidate starts: zero plus 24 weighted quantiles 0 through .95 shifted by half
or a full allowed width, clipped at zero and rounded to valid ticks. Rank their
Cartesian product by analytic kernel rectangle mass. This is an approximate search
over candidate zones, not a global optimum or calibrated success probability.
One immutable contiguous zone per side; W1=50 points, W2=50*anchor/27000, tick .25.

All 1551 eligible 2019–2024 sessions, unknown targets and absent forecasts fail;
final NQ 2025+ unopened. Same cache, calendar, ATR proxy and external vintages as
v8; all limitations inherited. Repeated validation and model selection exploratory.
No production activation. Report all four evaluations, annual/cohort/future metrics,
temporal block intervals and paired comparisons with 013 W1 / 009 W2.

Tests: analytic interval mass, atoms, numerical integration, known-label poisoning,
future history rejection through the wrapper, ticks/caps and mass in [0,1].
