# v57R2 independent bounded scalar review

26 November2026. Synthetic review only. No R2/R1/R0 source or tests,061/PhaseA files, model, cache, price, installation or fit was changed or used. **Disposition: no new blocking defect found in the reviewed endpoint-first and restricted-affine routes; acceptable as bounded scalar synthetic feasibility evidence. This is not universal numerical certification or authorization for a conditional/2D architecture or real experiment.** R0/R1 negative reviews remain intact.

## Retained defects and route change

All41 supplied invented-data tests passed in2.62s. The R0 large-internal-derivative inverse regressions and adjacent-original-bound ordering cases remain covered. R2's general RationalQuadraticSpline class and quadratic-root helper are AST-identical to R1; this review does not promote those inherited residual/conditioning guards to a uniform inverse guarantee.

The R1 compressed-knot reproduction is repaired by removing general local density quadrature. With x=(-1,0,1), y=(0,1e-15,2e-15), derivatives=(1,1,1) and severity bounds(.9999999,1.0000001), R2 returns0.6826895405312279, matching the independent standard-normal mass between known linear-tail preimages. Four radii spanning the old threshold,1e-7/4.9e-7/5.1e-7/1e-6, agreed with the independent tail oracle within1.1e-16. The unsampled concentrated interior cannot be lost when correctly resolved endpoint preimages supply the entire monotone-law probability.

Original bounds are checked before transforms. Equal original bounds return zero; reversed ones reject. Resolved preimages use the appropriate log-CDF/survival difference. Collapsed preimages, equal rounded log probabilities and differences below the fixed resolution criterion do not automatically become zero mass. A nonaffine case then fails explicitly, even if its endpoints happen to lie in locally affine tails. This conservative refusal is part of the accepted bounded scope, not a requirement to salvage every finite query.

## Exact global-affinity proof

The Fraction test represents the supplied FLOATS exactly. It requires one common positive derivative d and exact equality of every knot increment dy=d*dx. Consecutive intercept consistency follows, so every rational-quadratic segment and both tails equal the same global affine map in real arithmetic. Equality is structural, without an approximate-affinity tolerance. One-ULP derivative differences correctly fail the proof.

For this proved map, PositiveSeverity evaluates the affine preimage using Fraction arithmetic on the received float log argument before final float conversion. Density and from-normal use the same affine route. Independent closed-lognormal checks at slopes0.5,2 and1e16, with log-severity queries-1/0/1, matched preimages and log densities in the checked cases. This closes the positive-law recentering collapse at slope1e16. It does not make math.log exact, nor fix all relative-accuracy limitations of the generic R1-style scalar inverse API.

## Analytic fallback and its limits

For a proved affine law only, log1p of the original relative width preserves adjacent positive bounds. Divide that log width by the affine slope to obtain a finite positive normal-coordinate width w. The fallback rejects unrepresentable widths or excessive variation instead of clipping or using general quadrature.

In real arithmetic, with midpoint m and offset |t|<=w/2,

`log phi(m+t)-log phi(m) = -m*t-t²/2`.

Therefore the absolute log-density variation is at most `E=|m|w/2+w²/8`, and the true normal interval mass divided by `w*phi(m)` lies between exp(-E) and exp(E). The implemented expression for E is correct. Admission E<=1e-10 bounds the REAL-arithmetic midpoint approximation's relative error by at most expm1(E), not all floating-point error in the complete API.

Independent90-digit Decimal composite-Simpson checks used four invented normal intervals. At lower=-1e-5,width=2e-5, E≈5e-11 and observed relative error was1.66669e-11. At lower1/-10/10 and widths1e-10/1e-11/1e-11, E≈5e-11 and observed relative errors were2.52e-15/5.30e-15/3.46e-15. These complement the supplied Decimal adjacent-lognormal and narrow-normal tests. They are engineering evidence, not interval arithmetic or an exhaustive bound on library rounding.

The returned scalar does not include its actual route/E or a validated floating-point enclosure. Any later candidate-selection interface must expose/propagate the declared approximation and numerical errors rather than treating all returned floats as exact probabilities. That remains a separate pre2D gate, not an implicit feature of this primitive.

## Tails, ambiguity and underflow

Identity-lognormal checks gave cdf(0)=0, cdf(+infinity)=1 and full mass1. Nonempty intervals near z=+40 and below z=-40 returned zero after RESOLVED nonzero log-probability differences; their actual masses are below float64 representability. This is distinct from declaring underflow merely because two rounded CDFs/log values coincide.

Unresolved nonaffine collapsed/equal-log cases raise. The affine fallback requires finite positive original bounds, exact global affinity, finite positive representable normal width and E within its fixed limit. It can reject a mathematically valid affine query if intermediate relative-width arithmetic or the variation domain is not representable; no universal finite-input acceptance is promised. Direct exp overflow/underflow-to-zero remains a typed failure. Residual/conditioning rejection, invalid schemas and endpoints are retained.

Rounded logs, widths, midpoints, exponentials and final subnormal rounding remain outside the real-arithmetic E proof. The inherited generic inverse guards are engineering checks rather than a complete domain/accuracy theorem. Future learned parameterization must still declare safe ranges, conditioning policy and complete runtime/failure behavior before any architecture or historical use. A broad finite schema alone does not supply those guarantees.

## Reviewed identities and disposition

| Artifact, unchanged by this review | SHA256 |
| --- | --- |
| src/numerics/positive_spline_v57r2.py | e7f915099505f84e1c7d1a1b22b93de1106509ad6aaf1ec7717925fa77d254ca |
| tests/test_positive_spline_v57r2.py | 266b31d7acad39ded28e98f1339e4ce0b3de4ea22fcc361caa37947060ade6ca |
| docs/POSITIVE_SPLINE_V57R2_CORRECTION_PROTOCOL.md | 45b360524b0c8addaf27f65e8f9822db9d1c4091465c9e1618b78b060479fdc5 |

R0/R1 source hashes were also verified unchanged. No further scalar correction is requested from the bounded checks above. All gates in `MIDNIGHT_AUTOREGRESSIVE_SPLINE_V57_PRE2D_GATES_ADDENDUM.md` remain necessary before a later separately authorized conditional2D proposal: mixed states, normalization, complete rectangle/error integration, all-contender decisions, atomic BOTH-cap fallback, bounded deterministic fitting and a new freeze. This review grants none of those architectures, fits, market experiments or production activation. Final NQ2025+ remains closed.
