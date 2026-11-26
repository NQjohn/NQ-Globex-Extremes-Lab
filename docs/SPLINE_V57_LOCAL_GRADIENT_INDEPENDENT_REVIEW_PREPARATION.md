# v57 local scalar gradient: independent review preparation

Prepared 2026-11-26, before delivery of the separately authorized numerical prototype. This document defines review gates only. No gradient code, parameterization, optimizer, network, training, installation or real data is introduced. The frozen scalar and mixed modules and 061 remain untouched. Read alongside SPLINE_V57_COMPLEX_STEP_GRADIENT_FEASIBILITY_REVIEW.md; this is not advance approval of the forthcoming implementation.

## Mathematical object and explicit admission

The prototype must state its exact input/output contract: invented explicit real x/y knots, positive derivatives d, positive severity observation, real point log density and local Jacobian with respect to each supplied coordinate. These are supplied coordinates, not a selected learned parameterization. For y_obs > 0, the intended density is ell = -z*z/2 - log(2*pi)/2 - log(ds/dz) - log(y_obs), with z solving s(z)=log(y_obs). Every dependence of positions, widths, heights, slopes and derivatives must participate. A complex path uses z*z, never abs(z)**2 or a conjugate norm. State atoms, rectangle masses and candidate selection are outside this scalar task.

Real admission must precede any local differentiation: dimensions, finite ordered knots, positive derivatives, finite positive observation, admissible inverse and declared conditioning checks. A valid real primal is necessary but does not certify a derivative. A derivative failure must be explicit, never a zero gradient, row deletion, clipping, jitter, alternate objective or implicit fallback to a different law.

## Mandatory inverse and Jacobian checks

For a*t*t+b*t+c=0 with a simple root, the independent oracle is dt = -(t*t*da+t*db+dc)/(2*a*t+b). At a=0 and b nonzero, the da contribution persists. Minimal counterexample: b=1, c=-1/4 and a=0 give t=1/4 and dt/da=-1/16. Freezing t=-c/b yields zero and must fail. The actual spline identity-bin regression must exercise a parameter direction with nonzero da, rather than merely retesting this polynomial in isolation.

Compare local derivative components against separately derived implicit inverse derivatives and independent derivatives of the forward log Jacobian. Root and Jacobian terms must both be present. Signed-root selection, reflection, coefficient scaling and reconstruction must describe the same real function. A vanishing quadratic coefficient alone cannot justify deleting its derivative. Singular implicit denominator, ambiguous root or unstable branch must produce an explicit unresolved result under a declared numerical domain.

## Independent real-difference and boundary gates

Central differences must call fresh real primal bin searches for both perturbed inputs. They must not reuse the prototype's frozen bin trace or derivative formula. Test several declared step scales for an observable convergence region; central differences themselves are not an exact oracle. Use both component directions and invented combined directions. Report absolute and scaled errors, including genuine zero derivatives, rather than only relative error near zero. Tolerances and conditioning policy must be fixed before interpreting the test outcomes.

Required fixtures include identity and nonidentity bins, affine laws, both tails, reflected-coordinate ties, moving interior knots and tail joins, nearly degenerate roots, highly unequal derivatives including the prior 1e8/1e12 cases, narrow widths/heights, compressed maps and intermediate over/underflow. Ordinary interior fixtures must compare real point log density with frozen R2 at identical supplied parameters and observations. Do not route all cases through the global-affine shortcut, which would avoid the intended nonaffine derivative problem.

At a moving knot, independently compare both one-sided real perturbations and adjacent analytic formulas. C1 continuity in the observation is not by itself a proof of parameter differentiability. Claim a derivative only where these limits agree and conditioning is admitted. Otherwise retain a nondifferentiable/unresolved result; no averaging, silent side choice or perturbing the observation away from the knot. In a linear tail, compare with the explicit affine inverse and its analytic normal log-density derivatives; unused interior coordinates should have zero effect only where that conclusion follows from the actual tail definition.

## Batch identity and failure policy

Every observation must retain its own log density, Jacobian, admission status and locator. A batch must equal independent scalar calls, remain permutation equivariant and avoid cross-observation perturbation mixing or premature scalar reduction. A single poisoned/invalid row must not disappear or cause remaining rows to be reweighted. Any batch failure policy must expose the complete input count and every failed row; it must not silently return a smaller objective. No real training targets or atom-state reassignment enter this task.

For complex-step specifically, inspect every cast, real-part extraction, abs, comparison, sqrt and log branch. The admitted real branch trace may select a locally equivalent analytic expression only under stated margins. Moving knots still contribute. Very small imaginary steps can lose signal in intermediate arithmetic; step-size agreement and independent oracles are required, rather than assuming subtraction-free evaluation is exact.

## Cost and bounded disposition

Benchmark an invented batch of N=504 with explicit supplied dimensions. Record scalar/batched evaluation counts, Jacobian shape, elapsed time and peak traced memory, including whether perturbations are streamed or materialized. Compare batch results with independently executed scalar calls. Report failures and conditioning distributions; do not omit expensive or failed observations. N=504 is a cost fixture, not a choice of architecture or evidence that learning is practical.

Review acceptance, if later justified, applies only to the tested scalar local derivative domain. It cannot close normalization, rectangle mass, all-contender separation, BOTH-cap fallback, sparse support, source/PIT, learning or market-performance gates. R2 and mixed engineering screening bounds do not become validated enclosures because a point likelihood has a Jacobian. Any defect is to be communicated before source edits, and the delivered snapshot must be hash-pinned in the eventual review.
