# Local spline gradient v57R1: efficiency and REAL-query protocol

Written before new code. New standalone module/tests/protocol only. Reference115d361d and archivef1884fd, scalar R2 and Fed files remain byte-identical. No network, optimizer, update, fit, source/cache, installation or statistical parameter selection. R1 must retain reference guards and the same row-local Jacobian, not achieve speed by dropping admission or primal checks.

## Interfaces and unchanged mathematical domain

`log_density_real_query(query[N],x/y/d[N,M])` returns density with respect to the REAL log-severity coordinate T, its N-by-3M local parameter Jacobian, and its N-vector query derivative. Inputs remain explicit row-specific parameters; no row broadcast or reduction. The same knot/span/secant/derivative/inverse/near-knot/residual/conditioning/gradient guards as reference apply. REAL query must be finite and is never exponentiated. Its declared numerical range is restricted to[log(smallest positive float64),log(largest finite float64)], inclusive; outside it rejects BEFORE scalar inversion. This is a bounded real-coordinate interface, not an implicit extension to all finite reals. A future wider range requires a separate proposal before implementation. The positive wrapper's exact compatibility is checked on actual math.log inputs, not inferred solely from this range fence.

`log_density_gradient(severity[N],...)` remains the positive wrapper: finite positive original severities only, query=math.log(severity), log-density subtracts query. Parameter Jacobian is unchanged. For REAL output, translation of all y knots shifts the density, giving query_gradient=-sum(jac_y). For the positive wrapper this exposed score is with respect to LOG severity and includes the additional-1 Jacobian term; it is NOT a derivative with respect to raw severity. Metadata states the query coordinate/measure. Both new scores must be finite; no new statistical parameter or chosen network is involved.

## Content grouping and preserved reference control

Within ONE call only, group exactly identical x/y/d float64 content bytes and shape. Create one immutable frozen RQS and prove global affinity once per group. The dictionary and proofs do not survive the call. No object-identity memoization, input mutation, cross-call cache or approximate grouping. Distinct rows can still have distinct queries and return independent gradients.

For EVERY observation, invoke the same frozen scalar inverse once for real admission, retaining its residual/conditioning behavior and real root/log inverse derivative. For a nonaffine group, compute the scalar reference log-density directly from that returned pair; this is algebraically the existing PositiveSeverity real log-density without calling the same inverse a second time. For an exactly affine group, retain the Fraction-exact positive-law reference preimage on the received float query and exact affine slope proof, in addition to the original inverse admission. Do not replace it with the less accurate generic centered coordinate. Normal density log formula includes its inverse Jacobian. Compare the vectorized Jet primal against this per-row reference under the SAME512eps*(1+abs(reference)) compatibility rule in the relevant measure. This control is NOT removed.

The analytic coefficient/implicit-root computation, reflected coordinate, all x/y/d derivatives and polynomial guards remain the reference algorithm. No branch is frozen to discard da at a=0. Group order and row permutation cannot change output identities or admission. A failed row rejects the entire batch, including multiple-law batches; no dropped observation or faster unchecked mode.

## Validation and benchmark gates

Compare positive wrapper primitives/Jacobians exactly against referenceR0 on ordinary supplied fixtures and row permutations; use frozen R2 separately for real primal checks and independent Decimal affine references. Verify the REAL query score with analytic affine/identity formulas, independent fresh-real central query differences, and all-y translation directional checks. Preserve moving-boundary, row313, large-derivative, conditioning/schema/overflow/underflow, wrong-shape and complex-input rejects. Test same-content copied laws, several distinct laws, changed parameter content in a later call and repeated calls; there is no persistent memo to reuse stale proof.

Count immutable scalar constructors, affine proofs and inverse admissions explicitly in synthetic tests. With N=504 identical supplied laws, expect one constructor/proof and504 admission inversions, not zero admissions. Benchmark full N504/D12 primal+parameter+query Jacobians both with and without tracemalloc; use the SAME reference fixture, not a selected easy subset. Record grouping counts and peak memory. Also benchmark a declared multiple-law fixture; no cost is assumed for504 unique laws. Timing evidence is not a practical-fit or1551-publication runtime proof.

No guard removal, numerical-domain widening beyond the declared positive-float log range, model fit or architecture is authorized. If an optimization cannot preserve these controls it must remain unimplemented and be reported. Engineering gradients remain empirically checked, not validated FP intervals. Separate independent review is required.

## Delivered synthetic evidence, before independent review

New module `src/numerics/spline_local_gradient_v57r1.py`, tests `tests/test_spline_local_gradient_v57r1.py`.61 invented tests passed in2.95seconds. Reference39 cases are retained; additional cases compare504 positive-wrapper rows across three laws exactly to reference115d361d for all local parameters and primal values. Scalar/batch and reversed-row calls are exact on the checked fixtures. Instrumentation confirms one constructor/proof and504 inverse admissions for one-law batches, repeated afresh on a later call. Changed laws/invalid rows cannot reuse an old proof; invalid rows reject the batch.

The REAL score agrees with fresh real-query central differences, all-y translation checks and90-digit Decimal affine log-density/score oracles. Positive score metadata explicitly identifies LOG-severity, including-1. Range tests reject both adjacent out-of-range query floats and+/-2000 before a scalar constructor, while the admitted range endpoints match the unchanged positive reference. The early unfinalized protocol draft described a wider finite REAL range; root disallowed implicit extension before stabilization, so that range is NOT admitted or benchmarked. No wider-domain acceptance is claimed.

Full N504/D12 measurements (same complete supplied fixture, no fit):

| Supplied distinct laws | Untraced seconds | Traced seconds | Tracemalloc peak bytes | Constructors/proofs | Inverse admissions |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 |0.0286799 |0.3285732 |1066022 |1/1 |504 |
| 3 |0.0278521 |0.4856643 |1056548 |3/3 |504 |

Tracing starts after inputs are built and covers complete admission, reference-primal control, analytic parameter/query Jacobians and result construction. Traced/untraced outputs match exactly in these fixtures. Times vary with runtime load; no speed factor, architecture cost or practical fit×1551 claim follows. The prior0.674-second reference measurement was a separate run under tracing, not a controlled same-process speed trial. There are zero parameter updates and no persistent mutable memo.504 unique laws and any larger output dimension remain unbenchmarked.

Only the new three files were edited. Frozen reference/scalar/archive bytes are verified separately before handoff. This snapshot needs independent review; no learned-model or historical admission is implied.
