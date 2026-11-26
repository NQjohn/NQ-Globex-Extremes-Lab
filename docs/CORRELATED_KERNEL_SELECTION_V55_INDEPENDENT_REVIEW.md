# Independent review: V55 synthetic selection gate

26 November 2026. Reviewed `src/numerics/correlated_selection_v55.py`, its tests and protocol alongside the earlier R1 mathematical review. Subsequent root-authorized hardening changes only the unfrozen synthetic selection module/tests; frozen V0/R1 remain unchanged. No market data, labels, predictor, rho estimator, fit, configuration or score was accessed. This is a synthetic engineering review, not predictor approval.

The intended two-cap gate is internally consistent on its admitted probability-grid path. All-contender intervals, strict resolution and atomic fallback meet the stated engineering policy. Root authorized narrowly scoped hardening after the two findings below: both have now been addressed in the unfrozen selection module/tests, preserving V0/R1. End-to-end approval remains blocked by the protocol's existing integration and numerical-proof requirements.

## Selection, identity and error accounting

`all_contender_winner` constructs each candidate's lower and upper endpoints using its own analytic error plus the fixed 1e-8 allowance. Choosing the greatest lower bound and requiring it to exceed **every** rival upper bound is sufficient and complete for this strict-separation policy. It does not merely compare the two largest point scores. Touching, duplicate and close contenders fail; single-candidate grids resolve vacuously. Candidate order is deterministic. The fixed allowance is engineering padding, not a verified universal floating-point enclosure, so “resolved” remains conditional on its adequacy.

Schema validation occurs for both caps before computation, including identical donor centers/scales/weights and disjoint other-state mass. Copied arrays prevent caller mutation from changing an already computed decision. A recoverable numerical failure or unresolved winner on either cap produces a single original022-for-both request. Neither cap is actually published by this module, and evaluation continues for diagnostics without an early commit. A future caller must execute this request atomically before immutable forecasts; the dataclass alone cannot enforce external publication order.

Exact rho zero requests the intact original renderer after schema checks, bypassing standardization, correlated grids and the new tie rule. This preserves the intended dispatch. It does not yet prove actual original022 support/forest/state/grid/tick/cap/output identity; the module does not call that predictor. Separate zero-grid parity fixtures are useful numerical checks, not a substitute for whole-renderer parity.

Finite original inputs are checked for overflow in start+span, numerator standardization and quadrant lower standardization before R1 introduces a genuine mathematical positive infinity. These failures trigger whole-publication fallback, rather than becoming uncharged native infinities. Million-sigma finite endpoints still follow R1's explicit event proxy. Original NaN/infinite inputs raise schema errors instead of becoming fallback cases. Loss of significance and underflow remain expressly outside a rigorous arithmetic guarantee.

R1's numerator/denominator tail and series errors remain separate and are summed for candidate bounds; the gate adds other-state scores unchanged and adds one fixed floating allowance per **total** candidate. This is reasonable as the declared engineering policy but does not independently bound other-state computation, all state additions, interval construction or BLAS errors. No rigorous probability enclosure can be claimed from the analytic bounds plus this unexplained numerical constant alone. Fixed Scott diagonal scales also continue to allow changed marginal laws after correlated quadrant truncation.

## Actionable findings

**Standalone interval-arithmetic guard.** `all_contender_winner` accepts any finite score/error arrays but does not check the finiteness of the derived endpoints. A synthetic reproduction,

```python
all_contender_winner([[1e308]], [[1e308]])
```

previously overflowed the upper endpoint to infinity and returned a resolved singleton with nonfinite metadata. Current `evaluate_cap` constrains scores near probabilities and analytic errors remain small, so this was not evidence of an incorrect winner on that admitted path. The authorized fix now guards endpoint construction and raises typed recoverable failure on arithmetic overflow or nonfinite derived bounds. Three new regressions cover upper/lower and multiple-candidate cases.

**Oracle error propagation.** The independent `quad_full_grid` test helper previously discarded numerator and denominator quadrature error estimates. The authorized fix retains donor-weighted ratio uncertainty `(eN+eD)/(Dhat-eD)` with a positive denominator margin; each integration error already includes the separately stated omitted-original-event tail charge. Comparisons now include these oracle errors, and oracle contender intervals are checked for the expected resolved/unresolved decisions. A controlled nonzero-error fixture verifies that both error contributions survive. These remain empirical quadrature estimates, not rigorous enclosures. A candidate whose comparison depends on an unresolved oracle margin must trigger the predeclared whole-publication fallback or abort policy. The tests do not establish an all-case certification.

## Independent implementation and remaining gates

The streamed full-grid implementation is meaningfully independent of the production exponent/mantissa coefficients and flattened contraction: it directly recurs density-weighted normalized Hermite values, accumulates donor denominators, and sums degree-by-degree axis products. Its n=1 initialization and n≥2 recurrence have the correct normalization. It uses independent endpoint-proxy code and no R1 coefficient/grid calls. Shared Mehler mathematics, SciPy normal CDFs, NumPy products and hardware are disclosed limitations. The original-event conditional-normal quadrature is a second numerical route; truncating integration at ±14 with an omitted-tail charge avoids missing a central peak in remote intervals.

Independent grid and quadrature computations currently run in tests/benchmarks, not inside `evaluate_publication`. This is consistent with a prototype, but a future independent audit must actually reconstruct the complete fixed grid and compare all contenders, denominators, winners and fallback decisions. Winning-rectangle quadrature alone validates a value, not global optimality; unresolved contenders need corresponding checks. Bind tolerances and any audit-triggered failure policy before source/predictive access.

Reported maximum-shape benchmark results support feasibility of this synthetic gate, not a full run budget or a memory guarantee. Traced allocation is not peak RSS. Runtime must include both caps, production and independent grids, quadrature, restartability and future real support shapes without reducing the frozen grid or changing the law. No actual fallback frequency or forecast benefit follows.

Before any predictor approval, independently freeze and verify the statistical rho rule, causal closed-donor chronology, original022 identity across all states and widths, exact-zero whole-renderer parity, finite numerical domain, logged atomic fallback, and complete-grid/contender audit at practical cost. This review chooses none of those statistical specifications and grants no source or fit authorization.

Final targeted validation after hardening: **237 passed** (47 selection tests plus 190 preserved kernel tests), using `rtk pytest -q tests/test_correlated_selection_v55.py tests/test_correlated_kernel_v55.py tests/test_correlated_kernel_v55r1.py --basetemp=data/processed/checkpoints/EXP-SYNTHETIC-v55-selection-final-review`. `git diff --check` passed. Frozen V0/R1 source hashes remain unchanged.
