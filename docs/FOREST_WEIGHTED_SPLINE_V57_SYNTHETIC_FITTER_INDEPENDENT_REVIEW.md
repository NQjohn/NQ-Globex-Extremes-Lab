# Fixed B synthetic fitter: independent review of first snapshot

Reviewed 2026-11-26. DOCUMENTED FIRST SNAPSHOT; no producer edit, optimizer rerun, parameter revision or additional fit was performed by this reviewer. Original six attempts and their source bytes remain preserved. There is one demonstrated global-error classification defect and several diagnostic gaps. The objective/gradient checks below pass within their tested invented domain; the five recorded unresolved attempts are genuine failures under the frozen gates, not permission to relax them. Historical use remains unadmitted.

## Bound evidence

- `src/numerics/forest_weighted_spline_fit_v57.py`: SHA256 ac9347540e3ab127f6491396ea9f12ae825783728bbbe2015b74985233458610.
- `tests/test_forest_weighted_spline_fit_v57.py`: SHA256 bd11c96032e38294111bbd930bf32c2645f776a3f71e3d778f7e9893393d4400.
- `docs/FOREST_WEIGHTED_SPLINE_V57_SYNTHETIC_FITTER_PROTOCOL.md`: SHA256 82f3cbb4122c7f91722a6dd3a7adf7c9fd010a7079d2d44a6efeac53c20d9b9a.
- `results/FOREST_WEIGHTED_SPLINE_V57_SYNTHETIC_FIT_BENCHMARK.json`: raw SHA256 6392510334db5f4a8136ba89f4076e2ec21f30d54334f855dc75badd3c48058f.

The reviewer read the source, tests, protocol, benchmark and9b9 synthetic admission clarifications. Those clarifications explicitly allow p_s to differ from empirical state weight S_s, and classify unsupported positive states as statistical unresolved. They supersede that ambiguity in the earlier proposal: such a difference is NOT a bug. The benchmark's internal benchmark_sha256 identifies its generator rather than the result JSON's own raw digest; the raw artifact identity above must not be confused with that field.

Twenty-one supplied tests independently passed in3.64seconds. These tests and the additional checks below execute objective evaluations, prechecks or mocked solver paths only; the reviewer ran no new SciPy optimization. No data/source/price cache, installation, network, historical input or frozen model file was used.

## Demonstrated defect: global sum overflow becomes statistical unresolved

Reproducer, invented invalid measure, with minimize replaced by a poison that must never execute:

    y = zeros((4,2))
    w = full(4,1e308)
    p = [1,0,0,0]
    fit_measure(y,w,p)

All entries are individually finite and nonnegative, but math.fsum(w) overflows before the near-one global screen can reject. Observed return: status UNRESOLVED; diagnostics error `OverflowError: intermediate overflow in fsum`; solver_count0. The outer numerical-error catch converts this global arithmetic/schema rejection into the statistical unresolved channel. By9b9, invalid global measure/schema must raise the distinct GlobalSchemaError channel. This is not a legitimate numerical/statistical fitting fallback case.

No current zone or fallback escapes: the pure fitter publishes none. Nevertheless the classification boundary is part of the contract and must be corrected in a separately reviewed snapshot before integration, so a later caller cannot mistake invalid global input for an intact-source statistical fallback. Validate/catch the global summation failure in its own schema phase without changing sum tolerance, solver settings or statistical guards. This finding was communicated to root before any edit; no edit was made.

## Objective, preprocessing and analytic gradient

The original1e-9 state convention is retained; positive-weight source rows are not merged or manufactured. All positive-p states are prechecked before the first solver. The per-state count/neff, two-pass weighted population log normalization, variance floor and absolute12 standardized-observation fences match the fixed contract. alpha uses supplied w_s/fsum(w_s), with its exact Fraction drift exposed when preprocessing completes; no second hidden normalization is performed. p_s remains separate and does not change the statewise penalty strength. Residual V-c*T is not clipped or rechecked against the original absolute12 observation fence; it remains subject to the REAL primitive's numerical gates.

Direct reconstruction performs authoritative left-to-right float64 additions. The real-arithmetic chain maps each y-knot gradient to y0 and all preceding increments; derivative coordinates remain direct. Scalar penalties and their derivatives are correct: 0.01 times mean squared y displacement plus mean squared log d, once per state scalar. State3 adds both scalar terms plus0.01*c*c. Its c derivative is +sum(alpha*T*score_REAL(V-c*T))+0.02*c. Fixed normalizers are not differentiated during the attempt. Fixed x coordinates are not optimized. The REAL density avoids the wrong extra negative-residual exp Jacobian in the fitted objective.

The supplied tests compare every axis/state3 coordinate with independent frozen-real scalar central differences and check the c sign analytically. Additional reviewer oracle used80 invented state3 donors: t=linspace(-1.7,1.8,80)+.07*sin(1.3*i), v=.3*t+.6*sin(2.1*i)+.13*cos(.7*i), y=(exp(t),exp(v)), weights proportional to1+.2*cos(.83*i), p=(.63,0,0,.37). Decimal80 evaluation of the declared received-log/alpha weighted mean and population standard deviation differed from producer normalizers by at most6.938893903907228e-18 in means and zero in scales on this fixture.

For theta1=(-2.8,1.8,2.3,1.7,.9,1.2,.8,1.1), theta2=theta1+.01, c=.23, an independently reconstructed real scalar objective matched exactly. A combined17-coordinate direction linspace(-.31,.43,17) gave analytic directional derivative -0.08911078305504735. Fresh-real central errors at steps1e-4,1e-5,1e-6 were1.686e-9,1.363e-11,3.023e-10 respectively, consistent with ordinary truncation/cancellation. This is finite numerical evidence, not a validated gradient enclosure or a parameter search.

The physical_nll diagnostic restores fixed scale and observed-log Jacobians. It is a conditional physical-state NLL; it does not include -log(p_s). It must not be described as the complete mixed joint score. Split-weight duplication preserves the mathematical objective/penalty, not raw counts/neff or provenance; the supplied tests preserve this distinction. Read-only arrays are a trusted API convention, not a Python security sandbox.

## Solver, counters and failure behavior

The implementation uses one combined fun/jac call, jac=True, per required state, with the fixed initialization, direct bounds and L-BFGS-B options. The independent mapping is exactly theta-clip(theta-gradient,lower,upper); the gate requires solver success AND infinity norm<=1e-6. No unrestricted-gradient substitute, active-bound tolerance or ftol-only acceptance was found. The hard counter refuses call201 before objective work. Compatible final evaluation reuse is explicit; a changed final point consumes another call or fails. State3's f/q pair counts as one combined objective call. Counts are per attempted state, not a new global budget or a hidden retry.

One unresolved required block stops later solvers, clears previously accumulated fitted blocks and returns no partial measure. Numerical trial failures do not become artificial large objectives, zero gradients, omitted observations or alternate starts. There is no publication, effective baseline fallback, warm start or learned-source integration in this module. Schema errors normally propagate globally; the overflow reproducer above is the demonstrated exception.

## Preserved first outcomes: limitations, not bugs to tune away

The existing artifact contains six attempts: one RESOLVED_SYNTHETIC_ONLY and five UNRESOLVED, including the identical state3 repeat. Axis1/80 had solver ftol success but projected norm2.344096482032043e-6 after49calls, so rejection is correct. Axis2/80 passed after45calls with projected norm7.169443851928747e-7. State3/80 and its repeat each used200 calls and refused the201st with identical attempted coordinates. Mixed504 stopped in its FIRST axis after55calls at norm1.6375174048954833e-6; later solvers never began, so its4.090-second trace is not full three-block fit cost. Deliberate moving-knot identity data failed on its first evaluation as specified.

These outcomes provide no successful joint-state or complete mixed fit, and no continuous probability/renderer evidence. A single axis success does not establish practical fitting or useful estimation. Keep every negative attempt intact. No looser gradient tolerance, extra call, different initialization, optimizer, capacity, penalty, retry or grid follows from this review.

## Diagnostic gaps to preserve and repair separately

1. When a statistical precheck raises before prepare returns, fit_measure loses the input exact-sum drift metadata already computed inside prepare. This known gap does not change admission, but violates complete drift telemetry for failed attempts.

2. Hard-budget/trial exceptions preserve last_attempted (for hard200 this is the UNEVALUATED201st coordinate), counters and reason, but not the last successfully evaluated theta/objective/penalty/gradient mapping held in counter.last. The two hard200 artifact records visibly lack those fields. The attempted and evaluated points must remain distinct; an unknown solver iteration count on an exception must be recorded as unavailable, never invented. This gap does not justify accepting the last iterate or running another objective outside budget.

3. Exact NumPy/SciPy/runtime versions required by the design are not persisted in the inspected result artifact or FitResult diagnostics. threadpool_limits(1) is used, but that alone is not complete reproducibility metadata. Add version/environment telemetry without changing fitting arithmetic or rerunning original attempts.

Any repair must preserve this first source/protocol/test/benchmark snapshot byte-for-byte, be separately versioned/reviewed as root directs, and distinguish diagnostic-only changes from the global error-channel fix. Current hashes, failures and timing cannot be retroactively relabeled as outputs of repaired code.

## Bounded conclusion

The tested objective, normalization, penalties, direct/c/query chains, counters and projected stationarity gate are coherent with9b9/d3. First synthetic convergence limitations remain genuine. The demonstrated global-error taxonomy defect and diagnostic omissions prevent treating this snapshot as integration-ready. No fix was made, no optimizer rerun and no statistical setting changed. Independent continuous normalization, probability envelopes, all-contender BOTH-cap rendering, causal source lineage and historical validation remain separate unclosed gates.
