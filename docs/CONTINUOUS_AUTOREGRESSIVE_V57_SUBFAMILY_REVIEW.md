# v57 continuous restricted subfamily: documentary feasibility only

No implementation, learned parameter, architecture, optimizer, knot count, seed, data decode, fit or installation. This analysis does not approve a model. R2,061 and the mixed affine bank are untouched. The bank's newly reproduced upper-bound/normalization defect remains a blocker under independent review, not fixed or excused by this document.

## Proposed restriction and its limits

For a FIXED admitted context X and positive interior state, let ZH,ZL be independent standard normals, T=log H=f_X(ZH), and log L=a(X)+c(X)T+b(X)q_X(ZL), with b>0. Both f and q are strictly increasing scalar splines with their declared tails; q's parameters depend on X but NEVER on H. This is a continuous H-then-L restriction of the proposed autoregressive flow, not the bank's partition-constant conditional laws. It represents a conditional location shift linear in log H and a noise shape/scale independent of H at fixed X. It cannot represent arbitrary H-dependent conditional scales, shapes or multimodality. No new information or guarantee of joint coverage follows.

In real arithmetic the triangular transformation is normalized: T has its scalar transformed-normal law; for every T the L conditional integrates to1. Its joint positive density includes f's inverse derivative, q's inverse derivative,1/b and1/(HL). The four-state mixed measure still needs a separate atom, two positive scalar axes and normalized state weights. State probabilities stay the original ones in a future matched contrast; numerical donor atom classification must not reclassify continuous positive mass below1e-9.

## Endpoint envelopes: the useful structural property

For an L endpoint u>0 define A_u(z)=F_q((log u-a-c f_X(z))/b), with A_0=0 and A_infinity=1. Since f and F_q increase and b>0, every finite-endpoint A_u is decreasing in z for c>0, increasing for c<0 and constant for c=0. Its extrema on a complete ZH cell are at its endpoints, including limits on infinite tails. This statement is true regardless of hidden spline concentration inside the cell.

For L bounds d<=u, the conditional rectangle mass is g(z)=A_u(z)-A_d(z). **g itself is not generally monotone.** Even normal q with c=b=1 and log-L bounds[-1,1] gives Phi(1-z)-Phi(-1-z), peaking inside a symmetric cell. Therefore taking only min/max of g's endpoint samples would reproduce the missing-concentration failure mechanism.

Instead compute the two separate CDF ranges [U_min,U_max] and [D_min,D_max] from endpoint monotonicity. For EVERY z in that cell:

    max(0,U_min-D_max) <= g(z) <= min(1,U_max-D_min).

Multiply by w=Phi(z_right)-Phi(z_left), intersecting the cell with the H rectangle's normal preimage first. Summing these lower/upper products encloses the interior integral in real arithmetic. Splitting cells narrows the envelopes; endpoint-CDF evaluations discover changes structurally, not through assuming a sampled density was representative. c=0 yields a factorized integral directly. An H cell narrow in physical severity can still have substantial normal mass; operating in ZH handles that compression. A very narrow ZH cell itself has mass bounded by its normal width times1/sqrt(2pi).

An unsampled narrow conditional peak cannot escape the envelope: a cell crossing its transition retains a wide conditional bound, and therefore a correspondingly wide weighted mass bound, until subdivision or budget exhaustion. No QUADPACK estimate supplies admission. The method can remain UNRESOLVED rather than resolving a concentration it cannot afford to locate.

## Mixture, tails and arithmetic status

For exactly normalized mathematical weights p, the rectangle bounds are the exact atom term plus p1/p2 times axis interval bounds plus p3 times the interior envelope sum. Nonnegative weights preserve bounds. Infinite ZH cells can be retained with their exact conditional endpoint limits and full normal weights. Alternatively truncate at finite normal endpoints and add at most p3 times the omitted H normal-tail mass to the upper error, never to the point estimate silently. Full scalar tail laws need no omitted q tail; approximating their CDFs introduces a separately bounded q-tail error. There is no need to clip generated log severities or add KDE smoothing.

The mixed-bank review demonstrates a necessary interface rule: literal float weights can have an exact Fraction sum S different from1 even if the float sum rounds to1. Record that drift; never force a full-quadrant estimate or upper bound to1 while purporting to enclose the supplied weighted measure. The bank's correction policy remains separate and unresolved here.

These are REAL-arithmetic envelope arguments, NOT validated FP enclosures. The current scalar R2 supplies no general certified inverse/CDF enclosure. Rounded logs, q inverse failure, collapsed adjacent bounds, normal-tail cancellation and endpoint evaluation error must be propagated or rejected. A validated monotone root bracket could turn an uncertain H preimage into boundary strips whose normal masses widen the bounds; that requires validated function/bracket arithmetic, not merely a small replay residual. Independent Decimal/Brent checks are engineering evidence. A future engineering screening decision must be labeled as such; it cannot inherit a rigorous label from the monotonicity theorem.

Finite b>0 is insufficient as a numerical domain: dividing by tiny b, c*f cancellation/overflow, extreme a, nearly flat or steep f/q, ambiguous knot boundaries and normal tails can make endpoint CDFs unresolved. Treat c=0 and infinite endpoints symbolically; do not evaluate0*infinity. Overflow is not proof of an exact zero/one conditional CDF. Reject unless an explicit analytic tail bound covers it. No representable parameter range is selected in this review.

## All candidates, cost and distinctness

The unchanged menu has at most4802 rectangles across W1/W2. Propagate atom/axis, cell-envelope, tail and FP terms to every candidate. Strict winner-lower versus ALL rival-uppers remains necessary; point-estimate ties, unresolved positive states or exhausted budgets require one intact original022 BOTH-cap fallback before either result returns. Unknown source/PIT proof is a global gate, not a numerical fallback. Do not choose cells, stopping tolerances or a direction after inspecting outcomes.

Endpoint/CDF caching can share repeated H boundaries, L boundaries and ZH cell endpoints between both caps. Nevertheless4096 cells times4802 rectangles is roughly19.7million cell/rectangle contributions. Up to196 distinct L endpoints across two49-start menus times4097 cell endpoints is already about803000 conditional CDF requests, exceeding the proposed500000-call scalar ceiling before other work. Hence bounded runtime/acceptance for all publications is NOT established. Adaptive deterministic refinement might resolve well-separated winners early but cannot guarantee doing so; the complete BOTH-cap/all-contender benchmark and independent oracle costs remain gates. This document chooses no new budget or tolerance.

EXP015 already used autoregressive discretized bins with empirical support. EXP016 used quantile curves and empirical copula calibration. EXP037 already fit continuous conditional log-positive Gaussian mixtures. If f and q are both affine, this proposal reduces at fixed X to a bivariate lognormal interior, nested in a one-component Gaussian law on log severities; that is not substantive family novelty over037. Nonlinear monotone f/q and an X-dependent innovation shape make a different normalized conditional family, but still overlap the broad purpose of those experiments and may be LESS expressive than a multi-component GMM in conditional shape. Its testable novelty is not "autoregression" or "continuous density" alone. A later contrast must isolate this restricted severity family against unchanged original022 state probabilities/context/menu, without changing features or relabeling the affine fixture bank as a trained flow.

Conclusion for decision: structural endpoint envelopes make this ONE restriction numerically more tractable than an arbitrary H-dependent spline network, but scalar FP enclosures, conditioning domains, practical all-candidate cost and any useful learned parameterization remain unproved. Further implementation or statistical choices require separate review and authorization.
