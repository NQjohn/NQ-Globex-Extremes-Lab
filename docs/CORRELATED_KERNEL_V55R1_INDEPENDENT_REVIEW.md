# Independent mathematical review: correlated kernel v55 R1

26 November 2026. Scope: `src/numerics/correlated_kernel_v55r1.py`, its imported V0 implementation, synthetic tests, and numerical/review documentation. No market prices, labels, caches, predictor, correlation estimator, model, configuration, or fit was accessed or changed. V0 remains preserved at `1489c8550ea99fb6a7ac9b95072faaf655e196fa`.

Disposition: the stated real-arithmetic Mehler, proxy-event, and conditional-ratio bounds are consistent on the declared domain. No mathematical blocker was found in those derivations. R1 is an acceptable synthetic numerical prototype; it is **not approval for a predictor**. Floating-point score enclosure, deterministic selection, independent complete-grid verification, whole-publication failure handling, and practical integration costs remain approval blockers.

## Coefficients and remainder

For the standard-normal orthonormal basis h[n]=He[n]/sqrt(n!), define a[n](l,u)=integral[l,u] h[n](z) phi(z) dz. Then a[0]=P(l<Z<u), and for n≥1,

`a[n] = (phi(l)*He[n−1](l) − phi(u)*He[n−1](u))/sqrt(n!)`.

The imported recurrence tracks normalized He polynomials, with the additional sqrt(n) division at the integration boundary; its n=1 and n=2 initialization and subsequent recurrence have the correct normalization. Infinity contributions are zero. Mehler gives rectangle mass `sum[n≥0] rho^n*aX[n]*aY[n]`, with signed powers essential for negative correlation. This follows from the [NIST Mehler identity](https://dlmf.nist.gov/18.18.E28), converted to probabilists' normalization using the [Hermite definitions/orthogonality](https://dlmf.nist.gov/18.3). The interval-integral and remainder derivations here are this review's mathematical reasoning, not additional claims from the reference pages.

Parseval gives sum[n≥1] a[n]^2=p−p² for an indicator. For truncation after N≥0, Cauchy–Schwarz therefore bounds the remainder by

`abs(rho)^(N+1)*sqrt(pX*(1−pX)*pY*(1−pY))`.

No geometric factor 1/(1−abs(rho)) is missing: the tail factor is bounded once by abs(rho)^(N+1), then the coefficient tails are controlled in l². This is conservative because retained coefficient energies are not subtracted. R1 computes the complement directly rather than subtracting a rounded p from one, which addresses the documented broad-interval rounding weakness; it does not prove the computed p, complement, or resulting bound is outward rounded.

For nonnegative means, the original positive-quadrant denominator is at least the centered probability m=1/4+asin(rho)/(2*pi). Thresholds are nonpositive, so their quadrant contains the centered quadrant even for negative rho. The declared abs(rho)≤0.95 gives a positive uniform lower bound. Per-donor normalization before weighting is correct; normalizing the whole mixture once would change weights.

## Proxy events and two error budgets

Mapping endpoints strictly outside ±12 to signed infinity is monotone; exact-boundary endpoints remain finite. It changes events, not merely coefficients. Mills' inequality bounds each changed finite endpoint by q=phi(12)/12. Rectangle symmetric difference is contained in the union of the changed marginal interval events, so numerator error is at most 4q without assuming independence. The quadrant denominator changes at most two lower endpoints, hence at most 2q. Empty original intervals are exactly empty and need no charge. Same-side remote intervals have empty proxies but retain original-event tail charges.

The monotone map also preserves inclusion of a raw positive rectangle inside its quadrant: proxy numerator Np remains between zero and proxy denominator Dp. If original D≥m and event errors are deltaN,deltaD, then

`abs(Np/Dp−N/D) ≤ (deltaN+deltaD)/(m−deltaD)`.

For finite series errors eN,eD, separately,

`abs(Nhat/Dhat−Np/Dp) ≤ (eN+eD)/(m−deltaD−eD)`.

The denominator positivity condition is necessary and present. Summing these two errors is valid. The grid factorization retains donor-specific denominator errors and nonnegative supplied weights, including state mass below one. Its separable numerator-tail terms plus denominator-tail sum agree with these weighted formulas. Tail charges are not permitted to disappear merely because they round away when added to a much larger series error; R1 retains separate fields as required.

## Degree and zero correlation

For state mass S, the worst tail budget S*6q/(m−2q), followed by solving `S*(t/2)/(m−2q−t/4)≤remaining` for t=abs(rho)^(N+1), yields exactly the implemented target. Logarithmic degree selection with an integer-boundary increment guard is appropriate in real arithmetic. Unsupported degrees and tolerances below the conservative tail floor fail explicitly. Negative rho uses abs(rho) only for bounds/degree and signed rho powers for values.

Exact rho=0 bypasses proxies and delegates conditional/grid evaluation to V0's legacy product operations. The current synthetic test proves bitwise parity for those helpers, including remote donors. This is compatibility with legacy floating-point behavior, including legacy clipping/CDF cancellation, not exact Gaussian probability or whole-predictor identity. Zero analytic error fields mean no Mehler/proxy approximation on that route; they do not imply zero roundoff. No near-zero threshold should silently replace this exact-zero dispatch.

## Floating-point and validation limits

The real-arithmetic reasoning does not certify floating-point standardization, density exponents, normal CDF differences, recurrence rescaling, dot products/BLAS cancellation for negative rho, normalizer division, or the bound values themselves. The floating q constant is not an outward-rounded Mills certificate. A fixed positive test allowance may conceal error larger than an extremely small analytic bound; it must not be recast as a universal enclosure. Overflow in finite input standardization or x+span, extremely narrow intervals, and nonfinite intermediate scores require an explicit admitted domain and fail-closed validation before integration. An overflow-generated infinity is not automatically a legitimate native infinite endpoint.

The independent conditional-normal integral is a genuinely different route from Hermite expansion. Its finite integration range has an explicit original-event omitted-tail charge and its quadrature error is an estimate, not a rigorous enclosure. It shares SciPy CDF infrastructure, as disclosed. The grid test currently compares the factorized grid to repeated production scalar calls: useful algebraic verification, but not independent full-grid computation. Existing coverage is substantial; no additional test was added solely to mirror the implementation.

## Gates for any future renderer

1. Freeze a numerical acceptance policy separate from any statistical rho choice. For each candidate total score, propagate state-3 mass errors plus an independently justified floating-point allowance. An analytic Mehler tail alone cannot certify a float argmax.
2. Retain the exact original deterministic candidate ordering/tie rule. A sufficient winner certificate is its lower score bound exceeding every competitor's upper bound. Exact ties and unresolved near ties need a predeclared deterministic refinement policy; agreeing rounded scores or refining only the apparent winner is insufficient. All possible contenders must be covered. No outcome-driven tolerance changes.
3. On unresolved normalization, domain, numerical comparison, or argmax, use a predeclared whole-publication identity fallback, consistently bound across required caps, or abort before scores. Do not silently drop donors/cells/days or selectively fall back only the unfavorable cap. Log the reason and preserve ALL-session accounting. The exact policy belongs to the future freeze; none is chosen here.
4. Independently compute the entire fixed candidate grid through a separately written recurrence/contraction, not imports of production coefficients or scalar calls. Compare all masses, denominator handling, ordering and winner. Independently integrate original-event winning rectangles and every unresolved contender with conditional-normal quadrature; winning-only quadrature checks a reported value but cannot prove global optimality. Bind any empirical quadrature/FP tolerances before source access.
5. Prove whole-renderer rho=0 identity: support chronology, weights, Scott scales/floors, four state masses/atoms, candidate grid, deterministic winner, tick rounding and width caps. Helper-level parity is necessary but insufficient. Keep all non-state-3 behavior exact. No current/future outcome may determine state or rho.
6. Establish peak memory and end-to-end runtime on synthetic workloads before predictor approval. Reported 49×49/504-donor calls take roughly 1.3–1.6 seconds at high absolute correlation and allocate several-hundred-MB intermediates. Multiplication across publications/caps, audit reconstruction, refinements and run restartability matters; these single-call measurements are not a throughput guarantee. Chunking/caching may preserve the law but must pass independent grid/winner checks. No replacement approximation or smaller candidate grid is authorized to meet a deadline.

Finally, unchanged Scott diagonal scales do **not** imply unchanged truncated marginal laws. For standardized z on the positive x support, the correlated quadrant-truncated marginal is proportional to `phi(z)*Phi((muY/bY+rho*z)/sqrt(1−rho²))/D`. Thus rho changes both dependence and truncated marginal shapes. Any requirement of literally fixed marginals would reject this hypothesis; introducing a fixed-marginal copula would be a separate proposal.

No rho estimator or threshold is recommended. Statistical specification, future source/label chronology audit, predictor freeze, and any exploratory comparison remain separate work.
