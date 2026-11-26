# Mixed affine v57 R0 independent numerical review

26 November2026. Restricted invented-parameter review only. No production source/test/protocol edit, network, architecture, real cache/price, fit or installation was performed. Scalar R0/R1/R2 and061/PhaseA remain unchanged. **Disposition: blocked pending a separately versioned correction and new review.** The supplied32 tests pass, but the following reproduced interface/accounting defects prevent acceptance of this snapshot.

## Blocking1: clipped bounds contradict estimates and retained drift

All scalar maps below are the globally affine identity and p=(0,0,0,1). Query the full quadrant with this complete normal partition:

```text
(-inf,
 -4.015243282522697,
 -1.881766544134523,
 -1.8760407452444596,
 -0.5782088984016891,
  1.0274362823420544,
  1.6671537387022166,
  1.6687355263632035,
  3.2243613021770727,
  3.6513231447168426,
 +inf)
```

The query returns RESOLVED with estimate1.0000000000000002, lower0.9999999999997018, upper1.0 and FP allowance2.984279490192421e-13. Thus the estimate is OUTSIDE its own reported screening interval. The source is `result()` accepting values slightly above1 while clipping upper to1.

The normalization-drift semantics also conflict with clipping. For p=(.1,.2,.3,.4), math.fsum rounds to1, but the exact supplied-float sum is `36028797018963969/36028797018963968`, above1 by2.7755575615628914e-17. The module records that drift and promises no renormalization, yet full-quadrant upper is1 and excludes the actual supplied-weight total. Engineering labels do not excuse internal contradictions or remove a declared unnormalized-weight contribution.

A correction must explicitly retain coherent estimate/bounds/drift semantics or reject an unresolved case. It must not silently project the estimate to1 or erase normalization drift. This review does not prescribe the revised domain or bounds implementation.

## Blocking2: direct mass API bypasses budget context

Construct a pure-state3 identity law with partition(-inf,0,+inf), and call:

```text
law.mass(full_quadrant, Budget(max_cells=1, max_bytes=1))
```

Result is RESOLVED. The actual partition has2 cells and2 intersections, while the budget reports cells0, diagnostic_bytes0 and scalar_calls4. The selector initializes/enforces these contexts, but the public `mass(rectangle,budget)` path does not. The same budget type therefore means different constraints depending on entry point. A direct independent mass audit can exceed its declared lowered cell/accounting ceiling without a failure.

Budget context must be enforced consistently at the public mass/selection boundary, including direct calls and shared repeated calls, or the API/domain must explicitly disallow such use. Silently ignoring policy fields is not acceptable accounting evidence.

## Blocking3: mutable policy and unbound policy identity

Using the same two-cell identity law, define good=Rectangle(0,1.5,0,1.5), bad=Rectangle(10,11,10,11), menus W1=[good,bad], W2=[bad,good], and baseline W1=bad/W2=bad:

- A fresh Budget(max_calls=5) returns BOTH_CAP_BASELINE.
- Construct Budget(max_calls=5), then assign max_calls=500000 BEFORE use. The same law/menu/baseline returns ENGINEERING_RESOLVED.
- Both decisions have the SAME snapshot SHA because budget policy is absent from the publication identity.

Direct mass also accepts a budget mutated above all absolute ceilings: max_calls500001, max_cells4097 and max_bytes67108865. It returns RESOLVED. `select_pair` does reject those above-ceiling values on entry, but accepts escalation from a previously lowered policy to a higher value within the global ceiling. Mutable counters are necessary; mutable policy is a separate issue. Requested limits must be immutable/bound independently of counters, and decision identity must distinguish different admitted policies. No post-failure escalation or same-identity retry should be implied.

All three findings were reported before any source correction. Root requested this retained negative report and a new version, rather than hot changes.

## Positive bounded-domain evidence

The implementation strictly rejects nonaffine scalar maps and arbitrary callbacks before invocation. Exact Fraction increment/derivative checks establish global affine maps; input sequences become immutable tuples. The complete normal partition includes both infinite tails and one fixed L law per cell. This is a numerical fixture domain, not a learned conditional flow and not proof of future causal training behavior: it receives no real context, label, timestamp or source data.

Atom/axis bookkeeping is structurally correct in the checked fixtures. Closed degenerate rectangles at the origin retain state0 and appropriate axis mass; positive continuous points have no atom. The1e-9 donor threshold is not used to move small positive continuous mass into an atom. Positive-state terms are not silently dropped merely because their supplied weight is tiny.

Normal intersections stay in Fraction ZH coordinates. The checked physical-H compression and thin-cell cases avoid an exp roundtrip that could erase a representable normal interval. The general local-density quadrature responsible for scalar R1's failure is absent. Resolved normal intervals use log-CDF/survival differences; unresolved finite widths use the restricted analytic narrow-normal route or fail. This inherits scalar R2's bounded engineering limitations and is not a validated FP enclosure.

Product/mixture code separately records analytic approximation, FP screening and normalization drift. The labels correctly say ENGINEERING_FP_CHECKED_NOT_CERTIFIED; no global REAL_ARITHMETIC_BOUND or rigorous argmax certificate is supplied. The clipped-bound defect still invalidates internal screening consistency. Fixed64eps absolute allowances are declared screening policy, not proved library-error bounds.

The selector visits all supplied contenders before a successful engineering decision and requires its selected lower bound to beat every rival upper bound. Overlap in either cap, numerical failure or exhausted work returns the original invented baseline pair for BOTH caps. Existing immutable rectangles/tuples prevent later input-dictionary mutation from altering the returned pair. This is positive paired-fallback evidence, conditional on coherent bounds and policy accounting; it does not remove the blockers above.

## Reproduced complete-menu cost

The supplied full-menu benchmark was independently run on the one-cell invented fixture:4802 rectangles,9604 normal-interval calls,4802 intersections,1 partition cell,19,673,088 recorded accounting bytes. Observed paired-selection time was1.992977seconds and tracemalloc peak2,963,528bytes; author timing differences are ordinary runtime variation. The32-test suite passed in4.04s; the isolated benchmark test passed in3.57s including test overhead.

The9604 count is interval-probability requests, not a count of each underlying log-CDF library call. The benchmark covers both complete menus and decisions. It does not demonstrate the4096-cell worst case or a learned network. Diagnostic bytes are explicit accounting, not a universal process-memory guarantee; input law/menu construction precedes tracing. Snapshot construction and arbitrary explicit parameter size must not be conflated with an enforced process-memory cap. Larger fixtures may exhaust a legitimate fixed budget and require atomic fallback.

## Reviewed identities, unchanged

| Artifact | SHA256 |
| --- | --- |
| src/numerics/mixed_affine_v57.py | 3cdb3d6733e5ce8a5f6768318bae905d263d1e81b61fdefd72161f9efa25bf74 |
| tests/test_mixed_affine_v57.py | 52df39f2e9ee483de13ad0016790feb47c0d29971cc1e0b253b49a66b65fede1 |
| docs/MIXED_AFFINE_V57_SYNTHETIC_PROTOCOL.md | 58189b7c28c48f321120a9b9a2091de1b15cc7c6e51452c32e51ce9f4837be6b |

The numerical fixture remains blocked. No real experiment, learned parameterization, conditioning network, bivariate general spline law or market result is admitted. A correction must retain these reproductions and receive separate review. All later mixed-measure, all-candidate numerical, deterministic learning, source and predictive freezes remain required; caps and061 are not changed by this review.
