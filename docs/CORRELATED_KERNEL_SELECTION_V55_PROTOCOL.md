# V55 — synthetic whole-publication selection gate

2026-11-26. Status: **synthetic integration gate implemented; end-to-end renderer remains blocked**. This is not a frozen statistical experiment, predictor or publication system. Only new files `src/numerics/correlated_selection_v55.py`, `tests/test_correlated_selection_v55.py` and this protocol belong to this step. [V0](CORRELATED_KERNEL_NUMERICS_V55.md), [R1](CORRELATED_KERNEL_NUMERICS_V55R1.md) and their source/tests are unchanged. Frozen R1 source SHA256: `6e7d00aed4f57017fbff0037170271611dd697c25ad6fa6cc6f904d6ddcb8ac0`.

No source prices, market caches, labels, scores, model/config, fitted forest, statistical rho estimator or real prediction was accessed or changed. Unrelated reserve manifests and NQ2025+ remain closed. All values and support shapes in this work are invented. Scott diagonal scale parameters remain the intended invariant; correlated positive-quadrant truncation changes marginal laws, as already documented.

## Fixed engineering specification

- R1 tail-event cutoff: 12 standard deviations.
- Correlation domain: `abs(rho)<=0.95`.
- Requested absolute analytic series-plus-tail tolerance: `1e-10`; R1 chooses degree analytically, up to 1024.
- A **separate fixed engineering floating-point allowance of `1e-8` per candidate** is added for selection. It is not a rigorous IEEE rounding certificate or a calibrated empirical probability interval.
- Both W1/W2 grids must resolve before either may be requested for correlated publication. Otherwise request **intact original022 for BOTH caps**. No per-cap partial publication, grid refinement, fallback donor removal or session omission.
- Exact rho zero requests the original022 route directly. No correlated contender check may replace original tie behavior.

These numbers and rules are engineering choices made without outcome access. They cannot be altered after evaluating a future predictive experiment. This module does not select a statistical rho or implement that future experiment.

## Pure interface and input identity

`CapInput` contains finite nonnegative candidate starts, a finite nonnegative span, finite nonnegative both-positive donor means, two finite positive diagonal scales, nonnegative donor weights and an invented/supplied unchanged `other_state_scores` grid. It has at most 49 starts on each axis and 504 donors, following the existing 022 code/config budget definitions. It does not construct or change candidate locations, caps, tick rounding, Scott scales, forest weights or state classification.

The supplied donor weights retain their state-3 mass S; they need not sum to one. Other-state rectangle contributions must be nonnegative and no larger than `1-S`. The module adds them unchanged to the state-3 result. A synthetic fixture explicitly constructs state0 both-atoms, state1 positive-X/zero-Y, state2 zero-X/positive-Y and state3 both-positive contributions. This is not a replacement for auditing the actual model's four-state logic.

`evaluate_publication` requires exactly W1 and W2, with identical donor means, scales and weights on both caps. Candidate grids/spans and other-state rectangle contributions may differ. Input arrays are copied during validation. Returned decisions are frozen dataclasses containing only scalar/tuple snapshots; they do not retain mutable caller grids. This prevents a later caller-array mutation from rewriting an already returned decision. No publication or mutation API exists here.

The decision is a **request**, not an actual forecast: `correlated_publication_requested=True` is allowed only when both caps resolve; otherwise `use_original022_for_both=True`. The module neither calls the intact baseline predictor nor saves a forecast, journal or score.

## Schema errors and recoverable numerical errors

`SchemaError` covers invalid shapes, missing/extra caps, inconsistent shared inputs, NaN/infinite original inputs, invalid means/scales/weights, scores exceeding other-state mass or unsupported rho. These raise before cap evaluation. They are not a silent fallback justification and must not lead to dropping a session. Any future integration must stop and resolve an input-contract failure globally.

`RecoverableNumericalError` covers arithmetic failure on valid finite inputs: standardization overflow, an R1 numerical failure, nonfinite output, negative error bounds or a probability outside its disclosed allowance. These request intact original022 for both caps. The error and affected cap remain in the immutable decision. The other cap is still evaluated for diagnostics; no output is committed early.

Before R1 sees a grid, the wrapper checks, with overflow/division/invalid exceptions enabled, every finite arithmetic operation needed for its endpoints:

`upper = start+span`,

`lower_z = (start-mean)/scale`,

`upper_z = (upper-mean)/scale`,

`quadrant_lower_z = -mean/scale`.

Every result must remain finite. Thus a finite input that produces infinity cannot masquerade as a native infinite endpoint and escape an R1 tail-event charge. Only the known mathematical upper infinity of the quadrant is introduced later by R1. Tests distinguish start-plus-span overflow, interval standardization overflow and denominator standardization overflow. Million-sigma finite endpoints remain permitted and follow the charged proxy route.

Underflow, loss of significance in very narrow intervals and all floating-point rounding are not formally certified. The fixed allowance is disclosed engineering padding, not a proof that every finite binary64 input is covered. The module does not claim relative tail accuracy.

## Deterministic all-contender selection

For each candidate c, let its total score be `s_c`, its R1 real-arithmetic series-plus-tail bound be `a_c`, and fixed engineering allowance be `f=1e-8`. Construct

`L_c=s_c-a_c-f`, `U_c=s_c+a_c+f`.

Choose the candidate with largest lower bound in deterministic array order. It resolves **only if**

`L_candidate > max(U_rival)` over every other grid cell.

The test is strict. Ties, touching or overlapping intervals are unresolved. A grid with one candidate has no rivals and resolves vacuously. No interval is silently clipped into `[0,1]`, which could otherwise create an unjustified separation.

Checking all contenders matters: a low-ranked point score can have the largest upper bound. A dedicated adversarial test demonstrates that comparing only the two highest scores is insufficient. Choosing the maximum lower bound is complete for this rule: if any candidate strictly separates from every rival upper bound, its lower bound must exceed every rival lower bound too.

If W1 or W2 is unresolved, or either has a recoverable numerical failure, the sole final request is original022 for both. There is no outcome-dependent refinement. In a future predictor, this decision must occur before either immutable cap is published; the intact fallback must retain the session in ALL-session accounting. This prototype does not relax source/availability, validation or cap rules.

At exact rho zero, schema validation still applies, but `evaluate_publication` directly requests original022 without evaluating correlated grids, standardization, new tie rules or a reconstructed substitute baseline. Separately, synthetic `evaluate_cap(...,rho=0)` and the independent grid implementation match the original product operations bitwise on valid fixtures. The future baseline call itself is not implemented here.

## Independent full-grid validation

The independent implementation does not call R1's proxy, coefficients, grid evaluator or V0's recurrence. It independently maps endpoints beyond ±12 to signed infinities and evaluates the same specified proxy law. For clipped finite endpoints, density-weighted Hermite values can be recurred directly without raw polynomial overflow or remote density underflow:

`g_0(z)=phi(z)`, `g_1(z)=z*phi(z)`,

`g_n(z)=z*g_(n-1)(z)/sqrt(n)-sqrt((n-1)/n)*g_(n-2)(z)`.

The interval coefficient of order n is `[g_(n-1)(lower)-g_(n-1)(upper)]/sqrt(n)`. Native infinite endpoints contribute zero. Unlike R1's production exponent/mantissa recurrence and flattened one-shot matrix product, the validator streams coefficients, computes each donor denominator with direct accumulation, then sums a separate weighted axis-matrix product at every degree. The same specified degree is used; no convergence tuning occurs.

This is an independent numerical implementation of the same mathematical law. SciPy normal CDFs, NumPy matrix products, floating-point hardware and the mathematical Mehler identity remain shared limitations. Agreement is not full independent hardware/library certification. The underlying identity and Hermite normalization are referenced in [NIST DLMF Mehler's formula](https://dlmf.nist.gov/18.18.E28) and [DLMF orthogonality definitions](https://dlmf.nist.gov/18.3).

An additional oracle integrates the **original unmodified event** by deterministic conditional-normal quadrature. It does not use either recurrence or proxy evaluator. Its integration range is restricted to ±14 sigma with a separate omitted-tail charge `2*Phi(-14)`, split at zero so that a million-sigma original interval cannot cause the integrator to miss the central peak. [SciPy's primary QUADPACK documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.quad.html) describes its estimated integration error. This estimate remains distinct from the analytic omitted-tail charge and the fixed floating-point allowance. The stochastic multivariate normal CDF is not used.

The quadrature fixtures verify full small-grid probabilities, resolved winners, exact duplicate-candidate ties and distinct close contenders whose probability difference remains inside the fixed allowance. The streamed recurrence also validates all cells of both maximum-size invented benchmark grids at each tested rho.

## Tests and benchmark

Targeted command:

```powershell
rtk proxy python -m pytest -q tests/test_correlated_selection_v55.py tests/test_correlated_kernel_v55.py tests/test_correlated_kernel_v55r1.py --basetemp D:/Projets/nq_globex_extreme_lab/tmp/pytest_v55_selection_delivered
```

Combined result: **233 passed in 18.11 seconds** (43 selection tests plus 190 preserved kernel tests). After representing the single-candidate absent rival as `None` rather than an infinite metadata sentinel, the final selection-only check passed **43 tests in 2.79 seconds**, exit0, using `tmp/pytest_v55_selection_final`. Fixtures cover finite/schema errors, charged remote endpoints, arithmetic overflow, typed recoverable failure, independent recurrences/quad, all four invented states, winner and unresolved probabilities, deterministic cap order, either-cap failure, exact-zero bypass/identity and immutable decisions. An R1 source-hash assertion verifies preservation.

Reproducible two-cap benchmark:

```powershell
rtk proxy python -m src.numerics.correlated_selection_v55
```

Seed551 generates 504 invented means on `[0,3]^2`, replaces the first168 with `(1e6,1e6)`, and generates positive donor weights summing to `.65`. Both grids have 49 starts on `[0,3]`, scales `(.4,.6)`, spans `.3` and `.5`, and zero supplied other-state contributions. Single BLAS thread. Python3.12.10, NumPy2.5.0, SciPy1.18.0, Windows. A measured run including validation/snapshot/standardization/decision overhead:

| rho | degree per cap | two-cap gate seconds | traced peak bytes | independent maximum absolute grid difference | decision |
|---:|---:|---:|---:|---:|---|
| -0.95 | 485 | 3.692 | 391,264,243 | 8.674e-17 | both resolve |
| +0.60 | 44 | 0.314 | 37,412,840 | 2.776e-17 | both resolve |
| +0.95 | 442 | 3.291 | 356,758,200 | 1.319e-16 | both resolve |

All six independently reconstructed grids selected the same indices as production. Independent validation occurs after the timed gate and took about3.66/.40/2.96 seconds respectively, including a fresh production evaluation for comparison. The tracked peak comes from `tracemalloc`, includes tracked Python/NumPy allocations, and is **not total process RSS or a peak-memory guarantee**. Timings include tracing overhead and are single runs, not throughput predictions. Caps are evaluated sequentially, avoiding simultaneous full coefficient tensors for both. These measurements say nothing about actual donor states, real fallback frequency or forecast outcomes.

## Remaining block before end-to-end work

Independent review hardening before freeze: standalone contender endpoint construction now runs under overflow/invalid guards and rejects nonfinite derived bounds with `RecoverableNumericalError`, including single-candidate grids. Finite inputs alone no longer imply finite computed intervals. Three focused overflow regressions cover upper, lower and multiple-candidate cases.

The quadrature test oracle now retains each numerator and denominator integration error estimate (already including the explicit omitted-event tail charge), requires its approximate denominator to exceed its error estimate, and propagates the conservative ratio allowance `(eN+eD)/(Dhat-eD)` with donor weights. Grid comparisons include that oracle allowance separately from R1 analytic errors and engineering FP padding. Resolved and unresolved oracle contender grids are checked with their own propagated errors. A controlled nonzero-error fixture verifies both numerator and denominator contributions. These estimated-error intervals remain empirical, not rigorous QUADPACK or IEEE enclosures.

Final post-review targeted validation: **237 passed** (47 selection plus 190 preserved V0/R1 tests), with `rtk pytest -q tests/test_correlated_selection_v55.py tests/test_correlated_kernel_v55.py tests/test_correlated_kernel_v55r1.py --basetemp=data/processed/checkpoints/EXP-SYNTHETIC-v55-selection-final-review`. No market sources were involved. `git diff --check` passed; both kernel source hashes remained unchanged.

This gate supplies a frozen candidate policy for review, not a complete renderer. End-to-end work remains blocked pending a separately authorized statistical rho definition and freeze, original022 support/forest/band/state/grid/tick/cap identity integration, exact-zero whole-predictor parity, causal closed-donor and historical-cutoff audit, independently frozen numerical/argmax verification and prospective experiment protocol. The fixed1e-8 allowance remains an explicitly limited engineering choice. No numerical result authorizes source access, a market fit, tuning, session removal or a performance claim.
