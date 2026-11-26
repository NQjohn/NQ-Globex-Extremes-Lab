# v57 scalar spline independent numerical review

26 November2026. Review-only scope: explicit scalar spline and positive transformed-normal law, invented arguments, ordinary existing NumPy/SciPy/Decimal tools. No source correction, installation, learned parameter, fit, conditional architecture, 2D law, market cache, price or model score was authorized or used. All061/PhaseA files remain unchanged.

**Disposition: ordinary-formula feasibility is supported, but two reproduced numerical/API defects block any real v57 architecture or experiment before a separately versioned correction and new review.** Passing the18 existing tests does not close those defects or define a safe parameter domain.

## Algebra and ordinary-domain checks

Using width w, height h, secant s=h/w and normalized bin coordinate t, the implemented forward segment is

`y0 + h [s t² + d0 t(1-t)] / [s + (d0+d1-2s)t(1-t)]`.

Its derivative is the correct quotient derivative. Setting v=y-y0 yields inverse coefficients `a=v(d0+d1-2s)+h(s-d0)`, `b=h d0-v(d0+d1-2s)`, `c=-s v`. The chosen algebraic root is mathematically appropriate; its floating evaluation is not uniformly stable. These expressions agree with equations4–8 of [Durkan et al., Neural Spline Flows v2](https://arxiv.org/pdf/1906.04032v2). Their paper's implementation uses identity tails; this module explicitly generalizes to affine tails matching arbitrary positive boundary derivatives, which remains a valid monotone C1 extension in real arithmetic.

For Z standard normal, T=f(Z), Y=exp(T), the stated law is correct: `F_Y(y)=Phi(f^-1(log y))` for y>0, and `log p_Y(y)=log phi(z)+log|(f^-1)'(log y)|-log y`. The exp Jacobian is present with the right sign. The map has no zero atom. The0/+infinity probability endpoints and finite-positive density restriction are coherent. The stable normal-tail subtraction uses the correct survival branch for nonnegative lower preimages and log-CDF branch otherwise, including crossing-zero intervals.

The18 existing invented-data tests passed in2.93s. Independent forward-root bracketing with Brent, followed by direct standard-normal quadrature (not the implementation's inverse or density), agreed on six ordinary intervals with maximum absolute difference3.33e-16. Knot values and declared knot derivatives matched in ordinary cases, including the boundary affine tails. Adjacent representable inputs can still map to the same float, even in ordinary cases; mathematical strict monotonicity is not a guarantee of distinct float outputs.

## Blocking finding1: finite wrong inverse accepted after cancellation

Use this valid explicit spline, with identity boundary tails and one large INTERNAL derivative:

```python
s = RationalQuadraticSpline((-1, 0, 1), (-1, 0, 1), (1, M, 1))
x, inverse_log_jac = s.inverse(-0.5)
mapped, forward_log_jac = s.forward(x)
```

| M | Returned x | Forward(returned x) | Residual from requested -0.5 |
| --- | --- | --- | --- |
| 1e8 | -7.450580596923828e-9 | -0.42695316385273796 | +0.07304683614726204 |
| 1e12 | 0.0 | 0.0 | +0.5 |

Neither call raises. Both forward/inverse log-Jacobian sums are exactly0, so cancellation of those reported Jacobians does not certify that the inverse actually solved the requested value. They are evaluated at the same wrong root.

Independent90-digit Decimal algebra checks the first-bin equation. With t=x+1, the correct root solves `(M-1)t²+(3-M)t-1=0`. It is approximately `1-1e-8` and `1-1e-12`, respectively, so the intended original x is approximately `-1e-8` or `-1e-12`. Those are representable interior values. The issue is cancellation in `-b-sqrt(discriminant)`, not merely an unavailable float endpoint or exp overflow. The unshifted equivalent first-bin calculation produced inverse-log-Jacobian errors about-0.272719 and-log(4); the positive-law density therefore also has material relative error in these regions.

Required next-stage work: separately version and review a numerically stable inverse evaluation, with an explicit representable parameter/accuracy contract and failure policy. Include independently solved forward(inverse(y)) residual checks and endpoint-interior cases, not only inverse(forward(x)) and self-cancelling Jacobians. Do not silently clamp the root or discriminant. This review does not choose a learned derivative range or authorize fitting.

## Blocking finding2: transformed-bound collapse bypasses interval validation

Use an identity spline, hence an ordinary standard lognormal law:

```python
law = PositiveSeverity(RationalQuadraticSpline((-1, 1), (-1, 1), (1, 1)))
lo = 3.0
hi = math.nextafter(lo, math.inf)  # 3.0000000000000004
```

The two float logarithms coincide. `interval_mass(lo, hi)` returns0 although the true narrow-interval probability is about3.2297833802983224e-17 and is representable. More decisively, **`interval_mass(hi, lo)` also returns0 instead of rejecting reversed original bounds**. The ordering check occurs only after the log/inverse transforms, where the endpoints have collapsed.

The same issue occurs in a far tail: lo=1e10, hi=10000000000.000002. Independent quadrature of the explicit lognormal density in the ORIGINAL severity coordinate gives5.650482035348442e-132, estimated quadrature error6.27e-146; the implementation returns0 in both the forward and reversed bound order. This is argument-resolution loss, not probability underflow below float representability. Log-survival subtraction cannot recover separation already lost in the log arguments.

Required next-stage work: validate original scalar bound ordering before any transform, and explicitly handle or fail on nonempty intervals whose transformed endpoints collapse. The eventual domain/error policy must distinguish true tail underflow from representable mass lost through endpoint transformation. A stable narrow-interval calculation may require further reviewed algebra; no implementation change or tolerance is prescribed here.

## Stress and independence limits

A deterministic invented stress pass used seed57001,1000 splines with2–5 bins, positive width/height increments drawn across1e-4–1e2 and derivatives across1e-6–1e6. There were17700 finite roundtrip evaluations and no typed arithmetic failures. Worst normalized bin-coordinate roundtrip error was0.765758 with log-Jacobian residual magnitude2.969953. This is not a proposed parameter distribution or training grid.

That worst stress case combines severe conditioning and algorithmic error. A90-digit independent bisection showed the rounded forward output's true inverse near22.3002297676, versus the implementation's22.3003156416; the original forward input was97.6601217744. Most of the huge roundtrip loss came from forward quantization of a very flat segment, so it must not all be blamed on the quadratic inverse. The simpler finding1 isolates a clear finite inverse-evaluation failure.

The supplied quadrature test integrates the implementation's own log density, which shares its inverse with the CDF. It is useful consistency evidence but does not independently certify that inverse. This review's Brent-forward/normal-quadrature and Decimal-root checks add distinct evidence. Adaptive quadrature error estimates and finite-difference checks are engineering checks, not interval/IEEE certificates.

Overflow/underflow-to-zero in direct exp sampling is appropriately a typed arithmetic failure; invalid/nonfinite spline arguments are rejected. In exact affine/linear-degenerate bins the root formula is algebraically valid. Extreme finite parameters can nevertheless overflow or underflow intermediates, as the feasibility note correctly disclaims. The accepted finite schema currently supplies no accuracy/resolution guarantee, so a declared representable domain and adversarial tests remain a genuine gate.

## Reviewed identities and result

| Artifact, unchanged by this review | SHA256 |
| --- | --- |
| src/numerics/positive_spline_v57.py | 7cce52143169bcef09b2eca6f3cf5654b75afd07c34b3a8bbd1799d7c80d3424 |
| tests/test_positive_spline_v57.py | 88285ebe7a362ae8f7575b840af6ab1de9582a6ef464bbf31dd003592c808c02 |
| docs/POSITIVE_SPLINE_V57_NUMERICAL_FEASIBILITY.md | 8f20388dcc375000ec5abe5f614d65113e614dc335d2661c43a3eeb7b7fe7257 |

No numerical source or test was edited. Both blockers were communicated before any correction. Scalar formulas are not a bivariate rectangle CDF, all-contender winner certificate, sparse-state policy or learned architecture. All such work, fitting and market access remain unauthorized until correction and independent re-review under a new freeze. Final NQ2025+ and production remain closed.
