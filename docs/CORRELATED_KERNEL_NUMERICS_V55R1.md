# V55R1 — explicit remote-tail event replacement

2026-11-26. **Synthetic engineering only; no predictor authorization.** R1 adds `src/numerics/correlated_kernel_v55r1.py`, `tests/test_correlated_kernel_v55r1.py` and this document. [V0](CORRELATED_KERNEL_NUMERICS_V55.md), its source/tests and the original [review](CORRELATED_KERNEL_REVIEW_V55.md) remain unchanged. V0 was preserved at commit `1489c8550ea99fb6a7ac9b95072faaf655e196fa`; its numerical source SHA256 remains `121aba0d62f5fcfd1fb9c608b1b12fd55e99bc33e92d6eb102382b847f225940`.

No market prices, caches, labels, forecasts or scores were read. No model, config, fit, statistical rho estimator, state classifier or source integration was implemented. Scott diagonal scales are the intended invariant; correlated quadrant truncation still changes marginal laws.

## Problem and decision

V0 rejects intervals whose probability rounds to zero and standardized finite endpoints beyond 100. Such combinations can arise harmlessly when a rectangle is far from a donor. R1 replaces remote **events** with explicitly bounded proxies instead of rejecting them or silently declaring their coefficients zero. Invented inputs spanning standardized endpoints to one million now evaluate, while insufficient denominator bounds and unachievable tolerance requests still fail.

The Mehler series, normalized Hermite recurrence and matrix factorization remain those reviewed in V0. R1 imports the frozen V0 coefficient implementation; it does not edit it. The primary mathematical references remain [NIST DLMF Mehler's formula](https://dlmf.nist.gov/18.18.E28) and [Hermite orthogonality definitions](https://dlmf.nist.gov/18.3). R1's event and ratio bounds are derived below. Analytic bounds do not certify floating-point evaluation.

## Tail-event rule, fixed before outcomes

The numerical cutoff is **T=12 standard deviations**. An interval endpoint below `-T` maps to `-infinity`; one above `T` maps to `+infinity`. Endpoints exactly at ±T stay finite. Native infinities remain unchanged. The map is monotone. Both endpoints on the same remote side therefore produce an explicitly empty proxy; opposite remote sides produce the full line; one remote endpoint produces a half-infinite interval. The rule changes the interval event itself before coefficient construction.

For standard normal Z and positive T,

`P(Z>T) = integral[T,infinity] phi(z) dz <= integral[T,infinity] (z/T)*phi(z) dz = phi(T)/T`.

Define `q=phi(12)/12 = 1.7886531130525504e-33` in this installation's float representation. In exact arithmetic, Mills' inequality supplies the bound; this printed binary64 value is not an outward-rounded certificate. Every replaced finite endpoint changes its interval event by at most q. Summing the endpoint charges bounds the symmetric difference even if they overlap. An exactly empty original interval is known empty and needs no charge.

The symmetric difference of original and proxy rectangles is contained in the union of the changed univariate interval events. Therefore **regardless of correlation**, the original rectangle numerator and its proxy differ by at most the sum of their endpoint charges: at most `4q`. The positive-quadrant denominator has one lower endpoint on each axis, so its charge is at most `2q`. Native upper infinities cost nothing. No assumption of independent tail events is used.

Remote empty proxies have exactly zero coefficients because their **proxy events are empty**, not because a density-weighted polynomial was assumed negligible. Their original-event probability is retained through a nonzero tail error charge. A narrow interval crossing the cutoff can become a much larger half-infinite proxy in relative terms; only the small **absolute** error is guaranteed. No relative-tail-accuracy claim is made.

## Series, denominator and combined error

Let the original conditional mass be `N/D`, and the exact proxy mass `Np/Dp`. Nonnegative donor means imply the same original quadrant lower bound as V0:

`D >= m(rho) = 1/4+asin(rho)/(2*pi)`.

The numerical domain remains `abs(rho)<=0.95`, so `m>=0.05054131205212997`. Monotonic endpoint replacement preserves rectangle containment in its quadrant proxy; consequently `0<=Np<=Dp`. Let `deltaN,deltaD` be the event charges, and `eN,eD` be the finite-series truncation bounds for the proxy numerator/denominator. The code requires `deltaD+eD<m` and a positive computed denominator.

First compare original and exact proxy laws, using `N<=D` and `Dp>=m-deltaD`:

`abs(Np/Dp-N/D) <= (deltaN+deltaD)/(m-deltaD)`.

Next compare the finite-series ratio `Nhat/Dhat` with the exact proxy ratio, using `Np<=Dp` and `Dhat>=m-deltaD-eD`:

`abs(Nhat/Dhat-Np/Dp) <= (eN+eD)/(m-deltaD-eD)`.

R1 reports these **separately** as `tail_error_bound` and `series_error_bound`; `total_analytic_error_bound` is their sum. These are real-arithmetic derivations. Each donor has its own normalization and error charges. A grid report sums the bounds with the original supplied nonnegative donor weights; state-3 weights need not sum to one and are not renormalized.

The proxy series bound remains

`eN <= abs(rho)^(N+1)*sqrt(pX*(1-pX)*pY*(1-pY)) <= abs(rho)^(N+1)/4`.

For broad intervals, the complement is computed directly as `Phi(lower)+Phi(-upper)` rather than `1-p`: the latter may round to zero while the complement is representable. This improves numerical evaluation of the variance bound without claiming full rounding certification.

## Analytic degree selection and unresolved cases

The engineering default absolute analytic tolerance remains `1e-10`. It is chosen without source inputs or outcomes. For state mass S, reserve the conservative worst tail ratio

`tail_budget = S*6q/(m-2q)`.

The remaining budget is `epsilon-tail_budget`. With `t=abs(rho)^(N+1)`, select the smallest supported N satisfying

`S*(t/2)/(m-2q-t/4) <= epsilon-tail_budget`.

Equivalently, solve

`t <= (epsilon-tail_budget)*(m-2q)/(S/2+(epsilon-tail_budget)/4)`.

As in V0, the logarithmic degree selection is checked at the integer boundary, with a maximum degree of 1024. The worst unit-state tail ratio at rho -0.95 is about `2.12340e-31`; requests below that conservative budget fail. Requests requiring more than the maximum degree fail. Undefined intervals, invalid means/scales/weights, unsupported rho and insufficient positive normalization bounds fail. These are explicit numerical errors, not dropped forecasts or silent fallbacks. No predictor exists here to implement a session policy.

At the default tolerance, unit-state worst-case orders remain 493 at rho -0.95 and 450 at +0.95. Data-specific analytic bounds can be much tighter than the conservative degree-selection bound. No degree is chosen by inspecting a score, outcome, fitted correlation or validation result.

## Exact zero route and numerical limits

At **exact rho=0**, conditional and grid functions delegate to the unchanged V0 product route, with no endpoint replacement or Hermite expansion. Synthetic ordinary and million-sigma mixed grids are bitwise identical to that route. Both-positive zero-route compatibility includes legacy CDF subtraction, clipping and denominator operations. Numerical means zero still mean the continuous boundary limit, not the model's atom state. Full predictor atom/state/grid identity remains outside this module.

R1's analytic error accounting does **not** cover binary64 rounding in input subtraction/division, endpoint comparison, normal CDFs, Hermite recurrence, matrix multiplication, bound evaluation or final ratio division. Extremely narrow representable intervals can still suffer cancellation; arithmetic overflow and invalid standardized inputs are not a proven domain. No relative error guarantee, certified probability enclosure, score-order certificate or near-tie policy is claimed. The tail proxy solves V0's specific remote-event rejection gate, not all numerical questions.

For nonzero rho, numerical masses are not silently clipped. The prototype never selects a rectangle. A future integration still needs an independently reviewed absolute error and argmax/refinement policy before forecasts, with no unlogged approximation, session removal or outcome-driven tuning.

## Independent synthetic validation

The independent test oracle evaluates the **original event**, not the R1 proxy, using conditional-normal one-dimensional quadrature. It shares SciPy standard-normal CDF infrastructure but no Hermite coefficients, series, endpoint cutoff or factorized grid. Integration is restricted to `[-14,14]`, with a separately charged omitted original-event probability at most `2*Phi(-14)`, and split at zero. This is needed because adaptive quadrature over a million-sigma range can miss the central peak. The oracle's 14-sigma integration restriction is different from R1's 12-sigma event rule. [SciPy's QUADPACK documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.quad.html) describes its estimated integration error; the tests do not treat that estimate as a rigorous enclosure or use the stochastic multivariate normal CDF.

Fixtures include positive/negative correlations through ±0.95, original endpoints to ±1e6, empty/full/half-infinite proxies, nearly empty finite intervals, cutoff-crossing narrow intervals, nonnegative means from zero through one million, small scales, normalization changes, full quadrant identities, symmetry, additivity, univariate limiting identities, exact-zero bitwise parity, weighted mixed-remote grids, conservative adaptive budgets and intentional unresolved-case failures. A cutoff-crossing fixture checks the absolute tail bound without relying on the general floating-point comparison allowance. V0's source hash is checked as immutable.

The combined V0/R1 targeted command is:

```powershell
rtk proxy python -m pytest -q tests/test_correlated_kernel_v55.py tests/test_correlated_kernel_v55r1.py --basetemp D:/Projets/nq_globex_extreme_lab/tmp/pytest_v55r1_delivered
```

Result: **190 passed in 15.54 seconds**, exit 0 (103 preserved V0 tests plus 87 R1 tests). No market cache or source values are involved.

## Invented benchmark

Reproduce with:

```powershell
rtk proxy python -m src.numerics.correlated_kernel_v55r1
```

The original 022 code/config budget definitions remain at most 49 starts per axis and a 504-session window. These are shape definitions, not actual donor counts. The ordinary invented workload uses seed551, 504 means uniformly in `[0,3]^2`, positive weights summing to `.65`, scales `(.4,.6)`, span `.3`, and 49 starts on `[0,3]`. The mixed workload replaces the first 168 invented donor means with `(1e6,1e6)`. Single BLAS thread; default analytic tolerance `1e-10`. Python 3.12.10, NumPy 2.5.0, SciPy 1.18.0, Windows. One measured run:

| workload | rho | N | seconds | maximum series bound | maximum tail bound | maximum total analytic bound |
|---|---:|---:|---:|---:|---:|---:|
| ordinary | -0.95 | 485 | 1.633 | 1.59020e-11 | 0 | 1.59020e-11 |
| ordinary | 0 | 0 | 0.00225 | 0 | 0 | 0 |
| ordinary | +0.95 | 442 | 1.374 | 1.62290e-11 | 0 | 1.62290e-11 |
| mixed remote | -0.95 | 485 | 1.497 | 1.11694e-11 | 4.40034e-32 | 1.11694e-11 |
| mixed remote | 0 | 0 | 0.00278 | 0 | 0 | 0 |
| mixed remote | +0.95 | 442 | 1.348 | 1.13991e-11 | 4.94815e-33 | 1.13991e-11 |

The total column includes the tail charge mathematically; adding that tiny value to the much larger series bound rounds back to the displayed series value in binary64. Separate fields retain the tail budget. These are single-call timings with several-hundred-MB intermediate arrays, not end-to-end throughput or peak-memory guarantees. No claim about actual state-3 support, forecast quality or practical whole-run cost follows.

## Disposition

R1 resolves the specified remote-event numerical gate on invented inputs while preserving V0. The tail and series bounds remain explicit and separate from empirical floating-point validation. Stop at this engineering deliverable. Predictor integration, statistical rho specification, causal source/label audit, independent argmax verification and all predictive comparisons require separate authorization and freezes.
