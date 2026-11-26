# v57R1 independent scalar numerical review

26 November2026. Synthetic review only. No R1/R0 source or tests were edited;061/PhaseA, real data, architecture,2D code, installation and fitting remain untouched. **Disposition: the two retained R0 examples are repaired, but a new silent large mass error blocks R1 acceptance and any architecture or real experiment.** Preserve R1 and its negative evidence before a separate correction/re-review.

## Retained defects and positive evidence

All27 supplied invented-data tests passed in2.70s. The internal-derivative cancellation examples now return the correct small coordinate: for x=y=(-1,0,1), derivatives=(1,M,1), inverse(-0.5) is-1e-8 for M=1e8 and approximately-1.0000000000000002e-12 for M=1e12. Forward replay returns-0.5000000000000001/-0.5. The stable signed-q root, reflected coordinate and near-boundary forward formula address the former subtraction problem. The90-digit Decimal root/derivative and independent Brent oracle are meaningful improvements over checking only self-cancelling Jacobians.

Original severity bound ordering is now checked before log/inversion. The adjacent identity-lognormal examples at3.0 and1e10 return approximately3.229783380298316e-17 and5.650482035348563e-132, respectively, and reversed inputs raise ValueError. This repairs the exact retained bound examples. Equal original endpoints still return zero; zero/infinity endpoints remain probability bounds rather than density arguments.

The real-arithmetic spline, derivative and positive exp-transform Jacobian remain the same law as R0. Scaled coefficients and log derivatives reduce avoidable overflow. An interior inverse that rounds to a bin boundary is rejected. The fixed residual and local conditioning tests can reject inputs rather than claiming uniform float64 invertibility. Explicit rejection is appropriate; these engineering criteria are not interval error bounds or a complete safe-domain declaration.

## New blocking reproduction: narrow quadrature misses concentrated mass

```python
s = RationalQuadraticSpline(
    (-1, 0, 1),
    (0, 1e-15, 2e-15),
    (1, 1, 1),
)
law = PositiveSeverity(s)
lo, hi = 0.9999999, 1.0000001
law.interval_mass(lo, hi)
```

The relative original-coordinate width is approximately2.0000002e-7, so R1 uses its general narrow-interval quadrature. It returns **4.839414248551322e-8 without an exception**.

Both endpoints lie in the simple LINEAR tails of this spline. Their inverse preimages are approximately-1.000000100000005 and1.000000099999993. Consequently the standard-normal probability between them is **0.6826895405312279**. This oracle needs neither a difficult interior inverse nor integration of the production density. The absolute error is **0.6826894921370854**.

The knot images occupy only a few representable severity values near1, but contain the entire standard-normal mass from Z=-1 to Z=1. External reproduction of the identical quadrature settings made63 integrand evaluations, with **zero evaluations strictly inside that compressed knot-image region**. QUADPACK estimated an error of only5.3728291248185915e-22, satisfying R1's acceptance criterion. It estimated the error of the sampled smooth tails while missing the principal mass. Increasing confidence in that estimate cannot establish that an unsampled concentration was absent.

This is not true tail underflow, merely a tiny lost adjacent mass, or a small inverse residual. It is a silent order-one probability error from using unsplit local density quadrature for a general nonlinear law. The source explicitly allows these finite increasing knots and positive derivatives. A numerical solver returning a small estimated error is not an independent normalization or mass certificate.

Required next step: preserve R1, implement a separately versioned correction, and independently review its acceptance/domain/failure policy. Where resolvable distinct endpoint preimages exist, the transformed-normal CDF difference is positive direct evidence and should not be discarded in favor of an unchecked local integral. Any fallback for collapsed endpoints needs a mathematically justified restricted domain and explicit failure outside it. No particular new architecture, learned range, parameter sweep or post-market tolerance is approved here. The R2 author must also consider distinct preimages whose rounded log-CDF/log-survival values coincide; that is not automatically proof of probability underflow.

## Conditioning and oracle limits

Repeating the R0 invented stress scheme (seed57001,1000 splines,2–5 bins, width/height increments1e-4–1e2 and derivatives1e-6–1e6) produced11812 accepted evaluations and5888 explicit `Inverse residual/conditioning guard` failures. Across accepted forward/inverse roundtrips, maximum bin-relative error was about9.97e-8 and maximum reported log-Jacobian residual about1.99e-6. These do not constitute a uniform accuracy certificate; global coordinate scales, conditioning and float resolution matter. No learned parameter distribution is proposed by this stress scheme.

R1's guard compares residual to64eps times an output/bin scale and estimates local input uncertainty from ulp(y)/derivative, bounded by128eps times an input/bin scale. The guard addresses some inverse conditioning but does not bound all coefficient errors, floating-point behavior or probability integration error. Tail inverses and direct exp sampling still have finite-representability limits. The positive law remains continuous mathematically even when float sampling or transformed endpoints quantize; any usable domain must state this limitation.

The supplied Decimal midpoint oracle is valid evidence for the particular smooth identity-lognormal adjacent examples. Brent roots plus standard-normal quadrature supply distinct ordinary-domain evidence. In contrast, integrating the same production density that uses the same inverse is partly shared evidence and cannot by itself certify that inverse or detect every unresolved narrow concentration. QUADPACK estimates are empirical, not rigorous enclosures; the new reproduction demonstrates why this distinction is operationally important.

## Reviewed identities and remaining gate

| Artifact, unchanged by this review | SHA256 |
| --- | --- |
| src/numerics/positive_spline_v57r1.py | b6b3f9bee99f44f90709ec1806ec27268513a9491530d2ca9d6f4a0884ec9b63 |
| tests/test_positive_spline_v57r1.py | 35bd31492c6be87c90db8cc1e5a6d3db237a03f73ba87b5039b078ee7106d4d7 |
| docs/POSITIVE_SPLINE_V57R1_CORRECTION_PROTOCOL.md | c7fe7cac8b6527a76dfcad58f79d2d2c5880a3bcbc5cc234788d8f7c5ef695fc |

The blocker was reported before any correction. A new scalar correction and independent re-review remain prerequisites for all gates in `MIDNIGHT_AUTOREGRESSIVE_SPLINE_V57_PRE2D_GATES_ADDENDUM.md`. Even a later scalar acceptance would not approve a conditional law,2D integration, all-contender rectangle certificate, fitted model or market experiment. No061 result, cap, source or audit is changed by this review.
