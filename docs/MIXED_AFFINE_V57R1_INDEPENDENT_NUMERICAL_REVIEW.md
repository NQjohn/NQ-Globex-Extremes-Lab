# Mixed affine v57R1 independent numerical review

Review date: 2026-11-26. Verdict: no remaining blocking defect reproduced within the explicitly restricted synthetic domain below. This is bounded engineering acceptance, not acceptance of a learned flow, a generally conditional density, validated probability enclosures, or market performance. R0 remains negative and preserved.

## Reviewed identities and execution

- Module `src/numerics/mixed_affine_v57r1.py`: SHA256 `9651cc7bbfc9ed0ead7376c9554e25f4e80f214ad5100b8530b041830954948f`.
- Tests `tests/test_mixed_affine_v57r1.py`: SHA256 `a639a57b4777d46fa55f7695798ac51a13a8c7337eda653071ef475de971fe67`.
- Protocol `docs/MIXED_AFFINE_V57R1_CORRECTION_PROTOCOL.md`: SHA256 `56e3e9673a73d40542361476c41183ff79b89a2e9896020a0429436db19e94e8`.

The reviewer read the implementation, tests and correction protocol, then independently ran all 42 supplied tests: 42 passed in 5.61 seconds. A separate execution of the complete candidate benchmark passed in 4.67 seconds including pytest overhead. No implementation, supplied test, scalar predecessor, 061 or PhaseA artifact was edited. No source data, cache, fit, network or installation was used.

## R0 failure reproductions

1. The original trial73 partition now retains estimate 1.0000000000000002 inside its screening interval. The upper endpoint is no longer clipped to 1. With literal weights (0.1,0.2,0.3,0.4), the exact supplied sum S = 36028797018963969/36028797018963968 is exposed and contained by the full-quadrant interval. Its naturally rounded estimate remains 1. This is an approximately normalized supplied-weight measure; no renormalization is performed. S is the total measure, not a claimed mass of every rectangle.

2. A direct two-cell `mass` call with max_cells=1 and max_bytes=1 returns UNRESOLVED before scalar requests, intersections or partition accounting. Direct entry now shares the same preparation/reservation path as selection. A repeated two-cell successful call charges 8192 partition accounting bytes once and 4096 per result, producing successive totals 12288 and 16384. Scalar exhaustion retains completed work without crossing its ceiling. An additional independent four-cell check with max_bytes=20480 produced RESOLVED then UNRESOLVED: four cells, ten interval requests, four intersections and exactly 20480 accounting bytes; the second call performed no new scalar work.

3. Ordinary assignment cannot increase max_calls, replace policy, reset public counters or rebind the context. BudgetPolicy is frozen, its digest is checked at work boundaries, and the exact requested policy participates in the publication snapshot. The former max_calls=5 versus 500000 examples now have different identities; the former falls back and the latter resolves. Reusing either used selector context is rejected. Even failed partition preparation consumes the selector publication claim. A directly prepared context cannot become a fresh selector context. Forced policy alteration through object.__setattr__ is detected by the policy digest before work.

## Independent numerical and selection checks

The mass decomposition is the correct atom/axis/interior mixture for this restricted construction. The state-3 contribution integrates normal ZH over each exact intersection and multiplies by that cell's fixed conditional L interval probability. Exact Fraction partition endpoints avoid a physical exp/log roundtrip. All scalar laws require exact global affinity of their supplied knots and derivatives; arbitrary conditional callbacks and nonaffine cells are rejected. Axis and origin tests retain p0/p1/p2 identities, including positive quantities below donor thresholds. Compression and thin-cell regressions remain exercised; there is no density quadrature.

Beyond the supplied Decimal/product and analytic tests, the reviewer evaluated 200 invented rectangles against a separate direct normal-CDF formula. The fixture used weights (0.1,0.2,0.3,0.4), ZH cuts (-infinity,-1,0.3,2,+infinity), conditional log-means (-2,1,-1,3), and deterministic random seed 867 for endpoints in [-1,5]. Maximum absolute point-estimate difference was 1.1102230246251565e-16; all oracle values were inside the returned screening intervals. This oracle uses scipy.special.ndtr rather than the producer's log_ndtr/expm1 route, but shares the underlying library and does not constitute an independently validated special-function enclosure.

The selector evaluates every contender in each cap and requires its winner's lower bound to exceed every rival upper bound. A tied third contender and near-tie both trigger the complete baseline pair, rather than selecting from only the top two. W1 success followed by W2 failure cannot publish a hybrid pair. Any unresolved mass or shared-budget exhaustion selects both baseline rectangles. Candidate inputs are copied into immutable tuple snapshots; returned decisions and mass metadata are frozen. A different law cannot reuse a prepared context.

## Measured shared budget

The independent complete benchmark used 2401 contenders per cap, 4802 total, a single cell and default immutable policy. Result: ENGINEERING_RESOLVED; 3.4048081 seconds under tracemalloc, peak 3041177 traced bytes, 9604 normal-interval requests, 4802 intersections, one prepared cell and 19673088 accounting bytes. The accounting equals (4802 + 1) * 4096, confirming no selector/mass double reservation. These counts are API interval requests, not individual log-CDF library invocations. Candidate/law construction precedes tracing.

The policy ceilings remain 500000 interval requests, 4096 cells and 64 MiB accounted diagnostics. The accounting does not guarantee process memory; the observed traced peak is only this one-cell fixture. A 4096-cell by 4802-contender workload need not finish within these ceilings. Failure control metadata is returned even if result reservation fails; such a minimal failure object is outside the accounting convention, rather than an unlimited retained success diagnostic. Private Python counter manipulation is outside the trusted-local-context integrity contract.

## Scope and remaining gates

Bounds remain ENGINEERING_FP_CHECKED_NOT_CERTIFIED. They carry rounding allowances, analytic narrow-interval variation error and supplied-weight normalization drift, but are not IEEE validated enclosures. Narrow normal intervals remain restricted to the documented analytic variation domain; unsupported cases fail explicitly. Input log rounding and special-function accuracy are not eliminated by exact Fraction arithmetic. No universal numerical accuracy, runtime or probabilistic calibration is established.

This fixture admits only finite explicit partitions covering the entire normal line and fixed globally affine scalar laws within each cell. It does not implement or validate the proposed learned autoregressive flow. No source/PIT certificate is supplied by the absence of data in a synthetic fixture. Any later architecture, parameter learning, source transport, production candidate generator or real-data experiment requires its own authorized design, preflight and independent review; this result authorizes none of them. R0/R1/R2 scalar findings and 061 remain separate and unchanged.
