# v57 local scalar gradient: independent numerical review

Review date: 2026-11-26. Disposition: no blocking defect reproduced in the declared supplied-parameter numerical domain. This is bounded numerical acceptance of a local analytic Jacobian, not a claim of universal derivative accuracy, validated FP enclosures, a learned method, or permission for an optimizer. The reviewer changed no producer, supplied test, frozen scalar/mixed artifact, 061 or PhaseA file.

## Exact reviewed snapshot

- `src/numerics/spline_local_gradient_v57.py`: SHA256 ea3df045041965f8144f88c056aca1e25d8f74847c4cc7bfbf37b753c01a677a.
- `tests/test_spline_local_gradient_v57.py`: SHA256 29f546ecab614fabebfb61933b3de4d7ad69e7ea32b82a860f620ff8c5cca794.
- `docs/SPLINE_LOCAL_GRADIENT_V57_SYNTHETIC_PROTOCOL.md`: SHA256 bc7ed170f58dbc1e085343714a80f90864ed8bdf843ec6e70b4694d032065f3a.

The reviewer read all three files and the earlier complex-step feasibility review, then ran 39 supplied synthetic tests: 39 passed in 2.45 seconds. The delivered implementation is analytic implicit differentiation with local forward chain rules, not a complex-step implementation. Earlier complex-step concerns are resolved here by using a different derivative mechanism, not by claiming that frozen real guards accept complex inputs.

## Formula and identity checks

For each observation, severity is held fixed and the output is log density plus a Jacobian ordered all x knots, all y knots, then all knot derivatives. The input log transform contributes minus log severity. The inverse coordinate, widths, heights, secant, endpoint anchors and forward log Jacobian all retain their supplied-coordinate derivatives. The log derivative formula agrees algebraically with the RQS forward derivative. The normal log density differentiates z*z, with no conjugate norm.

Interior local roots are admitted by the frozen real scalar and then recomputed directly from the local normalized polynomial. The derivative uses original coefficient derivatives, dt=-(t*t*da+t*db+dc)/(2*a*t+b); it does not differentiate the branch-frozen linear root shortcut or the coefficient-normalization guard. Therefore the da term remains when a=0. Independent identity tests use the symbolic forward perturbation identity d log p = z*G-Gprime and fresh real central differences; they exercise the actual spline coordinates. The reflected coordinate swaps endpoint roles and includes derivatives of y_right-query and x_right-width*t. Both left/right formulas and midpoint ties are exercised by the identity and nonaffine tests.

Tail tests independently recover anchor and slope derivatives of the actual affine tails. Affine-family chain checks recover closed lognormal shift/scale derivatives even though all supplied x/y/d coordinates are differentiated separately. Unused knot coordinates have zero derivatives in a tail for the appropriate mathematical reason. A real-primal parity gate compares each log density with frozen R2, including the exp-transform Jacobian. This gate alone is not accepted as a gradient oracle.

## Additional independent high-precision oracle

The reviewer wrote a separate temporary Decimal90 real evaluator: severity logarithm at high precision, fresh bin selection on every call, direct quadratic roots selected in [0,1] (or the exact linear case), independent forward RQS derivative and log density. The omitted universal normal constant cancels in the derivative. Each coordinate was perturbed by +/-1e-24*max(1,abs(coordinate)); central differences were evaluated in Decimal, not through the producer Jet or its branch trace.

Deterministic invented fixtures used NumPy seed777, M=4, x0=0, y0=-2, three widths/heights drawn as 10**Uniform(-4,2), four derivatives as 10**Uniform(-4,4), bin i mod3, and a query at fraction 0.12+0.76*Uniform(0,1) of that bin's output height. Among 180 fixtures, 141 were admitted and 39 explicitly failed the declared gates; no failed row was silently used. All admitted coordinates were checked. Maximum abs(producer-oracle)/(1+abs(oracle)) was 4.424328997606032e-12. This is a measured error, not a universal bound or a tolerance selected for future fitting.

The worst fixture was i=6, severity 0.13535688076678112, x=(0,84.24369013280814,84.24390794262354,84.24410209894475), y=(-2,-1.999762873451886,-1.9977949409422144,-1.8606434713881521), d=(0.006789551790395849,0.006545627477522276,723.6480025322721,0.020455007951162788). The small error includes producer math.log rounding versus the high-precision logarithm and ordinary FP arithmetic. It is not evidence for all points near domain fences.

The supplied ordinary central tests independently reconstruct frozen real splines and search fresh bins for every perturbation; they do not freeze the producer's inverse trace. They include component and combined-direction checks, identity, affine families and a derivative of 1e4. Such finite differences have truncation and cancellation error; the separate Decimal oracle adds stronger evidence without establishing a validated enclosure.

## Batch, boundaries and conditioning

Additional reviewer checks compared the entire deterministic N504 batch with 504 individual scalar calls: all log densities and all Jacobian entries were bit-identical. A seed52 permutation gave exactly the permuted original outputs. Injecting severity zero at row201 rejected the entire call with that index and no partial return. The implementation performs no reduction, gradient averaging, weighting, optimizer step or removal of observations. Inputs are copied and returned arrays marked read-only; this is an array API convention, not a Python security boundary.

Exact and nearby moving output knots, including tail joins, reject the whole batch under the declared margin. The prototype does not claim to differentiate those points or average one-sided values. It does not infer parameter differentiability merely from C1 continuity in the observation. Extreme derivatives 1e8/1e12 are outside the declared range and explicitly reject rather than returning fabricated gradients. Absolute knot, width/height, secant, inverse-coordinate, root residual/conditioning and gradient fences limit the admitted domain. Unrepresentable intermediate arithmetic rejects the batch; an arithmetic exception may supply a general reason without identifying every offending row. This does not permit partial results or a smaller objective.

All arrays still represent independent supplied real coordinates in an ordered/positive neighborhood. There is no normalization/positivity parameter map to differentiate here. A later map must supply its own complete chain rule and separate checks. Admission guards are not differentiated. A finite residual does not prove derivative conditioning; the existing checks are engineering policies, not an accuracy theorem.

## Cost and preserved incident

Independent benchmark of the supplied complete N504, M4, D12 fixture: 0.6883793 seconds under tracemalloc, 1161596 peak traced bytes, zero fits and zero updates. This includes real scalar admission/reference evaluations plus every local Jacobian column; fixture construction precedes tracing. Full independent Decimal/central audit cost is not included. It is neither a bound for arbitrary N/M nor evidence that an eventual conditioner or training loop is practical.

The retained row313 regression reproduces the earlier global-coordinate subtraction residual failure, then checks the corrected complete unchanged504-row batch and a fresh central oracle for that row. The current local-coordinate reconstruction keeps the residual guard unchanged. The initial pre-correction bytes/SHA were not archived; the protocol honestly records this limitation. The review certifies only the delivered hashes above, not a reconstructed historical source snapshot.

## Remaining scope gates

The conclusion applies to the tested real scalar interior/tail domain only. It provides no derivative at rejected moving knots, no universal relative accuracy, no validated FP derivative interval and no permission to drop difficult rows. No network, optimizer, fit, source/price cache, installation or market result was used. No four-state likelihood, learned autoregressive conditioner, integration derivative, mass enclosure, all-contender selection derivative, sparse-support rule or source/PIT gate is closed by this result. Any extension requires a new authorized design and review; frozen scalar/mixed and 061 conclusions remain separate.
