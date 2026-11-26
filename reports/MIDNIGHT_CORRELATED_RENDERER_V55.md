# Midnight correlated renderer v55

Frozen experiment `EXP-20261126-062`, source commit `46eccb2f04931fbc9d2ad4d355dd4a465bfacd93`.

**GLOBAL INVALID / UNRANKED.** Generic audit passed; the frozen independent numerical audit failed on9 sessions. The strict failure policy is retained. No repair, tolerance change or rerun occurred.

| Diagnostic method | Cap | Joint successes / ALL1551 | Diagnostic joint coverage |
|---|---|---:|---:|
| original022_identity | W1 | 291/1551 | 18.762089% |
| correlated_pearson | W1 | 291/1551 | 18.762089% |
| original022_identity | W2 | 76/1551 | 4.900064% |
| correlated_pearson | W2 | 79/1551 | 5.093488% |

Validated30% target by cap: {'W1': False, 'W2': False}.

Descriptive paired changes only when globally invalid; circular ten-session blocks,2000 repetitions,seed271828:

- W1: +0.000000 percentage points;95% interval [-0.515796,+0.515796].
- W2: +0.193424 percentage points;95% interval [-0.193424,+0.580271].

Publication decisions on1545 available forecasts: `{'both_caps_resolved': 1545}`. Six missing forecasts remain failures;23 unknown targets remain failures in ALL1551.

The numerical audit completed1536 both-method published-query checks and6 missing-query diagnostics. Nine control-first failures prevented the corresponding correlated checks. The readonly incident identifies only9 control mass scalars differing by1–2ULP (maximum1.3877787807814457e-17); all3102 control-cap zones, widths, probabilities, Scott scales, effective supports and lineage metadata match. The underlying floating-point mechanism is unproven. See `results/CORRELATED_RENDERER_V55_PARITY_INCIDENT.json`.

Both caps fall back together to intact original022 on an unresolved/numerical decision. Correlated positive-quadrant truncation changes marginal laws; Scott diagonal scales remain fixed. Numerical agreement uses disclosed engineering padding and independent grids/quadrature, not a formal IEEE certificate.

This fixed contrast is complete; no rho, bandwidth, window, seed, cap or subgroup tuning follows these results. Validation has been reused and remains exploratory. Inherited closed-session ATR proxy, partly certified calendar and uncertified IV vintages remain limitations. Final NQ2025+ stays closed; production remains prohibited.30% is a target, never an assumed result.
