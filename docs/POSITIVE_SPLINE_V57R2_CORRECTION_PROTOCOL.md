# v57R2 scalar endpoint-first correction

Synthetic scope only. R0 and R1 primitive/test/protocol files and both independent negative reviews remain intact. No061/PhaseA file, model, data cache, fit, learned parameter,2D architecture or installed dependency is changed. Root approved this conservative correction after the R1 review was read. R2 needs independent review; it is not universal numerical certification.

## Negative evidence retained

R1's relative-width narrow quadrature silently missed an entire compressed knot-image region. For x=(-1,0,1), y=(0,1e-15,2e-15), derivatives=(1,1,1) and severity bounds(.9999999,1.0000001), it returned4.839414248551322e-8 instead of0.6826895405312279. The quadrature used63 samples, none in the compressed region, yet estimated error5.37e-22. See `POSITIVE_SPLINE_V57R1_INDEPENDENT_NUMERICAL_REVIEW.md`. No tolerance, sampling budget or density-quadrature refinement can prove an unsampled concentration absent.

## Endpoint-first and rejection policy

R2 removes general local severity quadrature entirely. Validate original bounds before any transform, retain equal-bound zero, compute inverse endpoint preimages, then evaluate the normal log-CDF or log-survival difference. Thus compressed knots between resolvable endpoints are included by the transformed-normal distribution directly, independently of any local density sampling. This preserves the same real-arithmetic law described by [Durkan et al., Neural Spline Flows v2](https://arxiv.org/abs/1906.04032v2), with the explicit exp transform and affine tails inherited from the scalar design.

Collapsed preimages are unresolved, not zero-mass proof. Distinct preimages with equal rounded log probabilities, or log differences at most64eps times max(1, their absolute logs), also enter the restricted fallback or fail. That numerical-resolution guard is predeclared engineering policy; it is not a learned/statistical threshold. A final probability underflow after a resolvable nonzero log difference can still return zero. Equal logs, including equal minus-infinities, alone never establish underflow.

## Restricted globally affine fallback

Fraction arithmetic represents each supplied float exactly. All derivative knots must equal one positive rational slope d, and every exact knot increment must satisfy delta_y=d*delta_x. Consequently each rational-quadratic piece and both tails equal the same global affine map in real arithmetic. A one-ULP derivative difference rejects this proof, even if visually negligible. No local-nearly-linear classification or tolerance is used. Nonaffine unresolved cases fail explicitly with SplineArithmeticError, including queries whose endpoints happen to lie in locally affine tails. This deliberately conservative domain retains the two original adjacent identity-lognormal examples.

For the proved affine law, positive-law preimages use exact Fraction affine arithmetic on the received float log argument before the final float conversion. This avoids another recentering cancellation exposed by a slope1e16 fixture; it does not claim to make math.log exact. Positive-law density and from-normal sampling use the same proved affine route. General scalar RationalQuadraticSpline inverse/forward retain the R1 guarded implementation and its documented limitations.

For finite positive original bounds lower<upper, compute the log-severity width with log1p((upper-lower)/lower), preserving adjacent representable widths. The normal-coordinate width is this quantity divided by d. If it cannot be represented positively, reject. Let m=z_lower+width/2 and E=abs(m)*width/2+width²/8. For every point in the exact normal interval, the absolute difference from the midpoint log-density is at most E. Hence its true mass divided by width*phi(m) lies in[exp(-E),exp(E)]. Return that midpoint expression only if finite E<=1e-10; otherwise reject. Log-space mass evaluation avoids avoidable density-times-width underflow. This is a mathematical approximation bound in real arithmetic, not a validated IEEE enclosure; rounded logs, widths, midpoints and library functions still introduce FP error. True subnormal underflow remains possible.

Unlike R1, the fallback has a structural absence-of-hidden-concentration argument: the proved transformed distribution is one affine normal law, and its log-density variation across the entire interval is bounded analytically. There is no general-purpose quadrature error estimate or unexamined spline knot in this argument.

## Independent synthetic evidence and remaining limits

41 tests pass. Retained ordinary/R0/R1 tests cover inverse cancellation, derivative1e8/1e12, schema, tails, residual/conditioning rejection, derivative finite differences and ordinary independent Brent/normal quadrature. New tests cover the R1 compressed-knot bug at four widths on both sides of its old relative-width threshold; their oracle is direct normal integration between independently known linear-tail endpoints. They also cover global-affinity proof rejection after one-ULP derivative change; explicit nonaffine collapsed/rounded-log failure; distinct preimages with identical rounded log-CDF; adjacent lognormal masses at3.0 and1e10; and90-digit Decimal narrow-normal oracles near0,+/-1 and+/-10. A fixed variation-domain rejection test ensures the fallback is not extended silently.

These are bounded engineering cases, not exhaustive stress or rigorous FP probability bounds. R1's general spline inverse condition/residual guards remain imperfect acceptance criteria. Scalar acceptance, if later granted, would still not authorize a conditional network, sparse-state policy, fit,2D rectangle mass, all-contender certificate or market experiment. No NQ value, feature, label or performance metric was read or produced.
