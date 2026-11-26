# V55 — correlated positive-state kernel review

Review date: 2026-11-26. Status: **distinct, untested renderer hypothesis; numerical feasibility not established**. Review only: no source prices, labels, forecasts or scores were read; no fit, numerical experiment, model/config change or implementation was performed.

## Decision

No exact duplicate of the proposed fixed-022 contrast was found in the reviewed definitions. It is a narrow change to within-component smoothing covariance, not a newly discovered dependence model. It may proceed only to a separately authorized synthetic numerical feasibility study. This review does not authorize a predictive experiment or claim an expected improvement.

There is an important specification limit: preserving Scott diagonal scale parameters does **not** preserve the marginal laws after correlated positive-quadrant truncation. If unchanged marginal distributions, rather than unchanged bandwidth parameters, are required, this proposal fails that requirement and should stop. A fixed-marginal copula construction would be another hypothesis and must not be silently substituted.

## Comparison with existing branches

The comparison concerns definitions, not a new examination of outcomes.

| Existing definition | Dependence mechanism | Difference from the proposed contrast |
|---|---|---|
| [V9 joint density / EXP015](MIDNIGHT_DENSITY_V9_PROTOCOL.md), `joint_density_v9.py` | Joint bins and related classifier-based empirical pair weighting | Changes the weighting/representation; does not retain 022 weights and introduce only off-diagonal Gaussian smoothing |
| [V9 quantile / EXP016](MIDNIGHT_QUANTILE_V9_PROTOCOL.md), `quantile_density_v9.py` | Marginal quantile curves and chronological PIT-pair empirical copula scenarios | Different marginal models and scenario construction |
| [V12 smooth rectangle / EXP022](MIDNIGHT_SMOOTH_V12_PROTOCOL.md), `smooth_rectangle_v12.py` | Weighted mixture of paired historical centers, with product kernels inside each component and four extension states | Baseline already carries dependence through paired centers and weights; the candidate adds within-component covariance |
| [V14 transformed kernels / EXP024](MIDNIGHT_TRANSFORM_KERNEL_V14_PROTOCOL.md), `transformed_kernel_v14.py` | Coordinatewise transforms and transformed-coordinate bandwidths, with product kernels | Changes coordinates and marginal smoothing, not this fixed-coordinate correlation contrast |
| [V29 conditional mixture / EXP037](MIDNIGHT_CONDITIONAL_MIXTURE_V29_PROTOCOL.md), `conditional_mixture_v29.py` | Full-covariance joint Gaussian mixture, conditional covariance via Schur complement, learned hurdle probabilities and scenario construction, followed by Scott smoothing | Already tests related correlated severity structure, but changes substantially more than the proposed renderer |
| EXP030, `density_pool_v21.py`; [V41 / EXP049](MIDNIGHT_KERNEL_MIXTURE_V41_PROTOCOL.md) | Pooling forest weights or mixing separate product-kernel laws | Neither is an off-diagonal kernel covariance with original 022 weights/bands/state masses |
| [V26 / EXP034](MIDNIGHT_REFINED_RECTANGLE_V26_PROTOCOL.md) | Candidate placement refinement | A separate closed branch; the candidate must retain the original grid |

Thus “HOD and LOD independence has never been tested” would be false. A mixture of paired product kernels is generally dependent. Full-covariance conditional mixtures also already address related dependence. The repository-level novelty is solely the controlled kernel-orientation contrast. It is not mathematical novelty and does not reopen transformed-bandwidth, GMM/component, placement, pooling or calibration grids.

## Exact proposed density and its limits

For each both-positive donor center `(u_i,v_i)`, retain its original 022 weight `w_i`, original evaluation bandwidths `b1,b2` including the legacy numerical floor, and original state classification. Introduce one query-specific correlation `rho`, shared across caps, with `abs(rho)<1`:

`Sigma = [[b1², rho*b1*b2], [rho*b1*b2, b2²]]`.

On `x>0,y>0`, the donor density is

`f_i(x,y) = phi2((x-u_i)/b1,(y-v_i)/b2;rho) / (b1*b2*Z_i)`,

where `Z_i = P(X>0,Y>0) = Phi2(u_i/b1,v_i/b2;rho)` by normal symmetry. Normalize **each donor separately** before summing its original weight. Normalizing the complete mixture once would change donor weights through their different `Z_i` and violate the contrast. States 0, 1 and 2, atom conventions, state masses, forest, support selection, grid, ticks and caps must remain exact legacy behavior. Do not change the legacy positive/atom threshold.

At `rho=0`, this factorizes into the original half-line-normalized product kernels. The baseline must use an explicit legacy dispatch, not a quadrature approximation near zero: exact scores and deterministic rectangle selection are required for the identity branch.

For nonzero correlation, even the first marginal is proportional to

`phi((x-u_i)/b1)/b1 * Phi((v_i/b2 + rho*(x-u_i)/b1)/sqrt(1-rho²)) / Z_i`, for `x>0`.

Consequently the truncated marginal laws and means change. Only the untruncated diagonal scale parameters stay fixed. Describe this as correlated kernel smoothing, not a pure copula change with fixed marginals.

The proposed weighted Pearson correlation of both-positive closed donor centers uses weights `q_i=w_i/sum_state3(w)`, weighted means, covariance and variances. It is an association of donor centers, **not** an estimated residual correlation or the maximum-likelihood latent correlation of a truncated Gaussian. Since paired centers already encode association, this can double-count dependence or oversmooth aligned observations. The original Scott bands also need not equal bandwidths fitted to state-3 covariance.

No numerical rule is frozen here. Zero state-3 mass needs no correlated calculation. Zero variance, one effective donor and perfect collinearity need a predeclared identity rule or other explicit specification. Any effective-support threshold, shrinkage or clipping away from `±1` is a statistical choice requiring freeze before scores. A singular Gaussian is a different measure; silently enabling `allow_singular` is not an acceptable implementation detail. Do not invent a threshold in this review.

## Deterministic rectangle evaluation

The conditional-normal identity gives a one-dimensional route. For standardized rectangle bounds `a,b,c,d` and `s=sqrt(1-rho²)`, the unnormalized mass is

`N_i = integral[a,b] phi(z) * (Phi((d-rho*z)/s)-Phi((c-rho*z)/s)) dz`.

Its positive-quadrant conditional mass is `N_i/Z_i`. This is a derivation from the normal density, not an implemented or benchmarked result. A nonnegative conditional integral avoids subtracting four nearly equal bivariate CDFs. Inner normal-CDF differences still require stable tail evaluation. Correlations near the boundary produce sharp transitions; small quadrant normalizers magnify absolute errors.

Primary references: the [NIST bivariate normal density definition](https://www.itl.nist.gov/div898/software/dataplot/refman2/ch8/bvnpdf.pdf) specifies the nonsingular correlation domain and scaling. [SciPy `quad`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.quad.html) supplies deterministic adaptive QUADPACK integration with estimated errors and diagnostics; its error estimate is not a rigorous universal certificate. [SciPy multivariate normal documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.multivariate_normal.html) describes the CDF interface and tolerance controls.

Installed SciPy 1.18.0 source was inspected without evaluating a distribution: `multivariate_normal_gen._cdf` uses an RNG and QMC integration through `_qauto(_qmvn,...)`. Therefore the default multivariate CDF is not an exact deterministic oracle. Fixing a seed produces repeatability, not a certified answer or independent audit. The public documentation can differ from the installed algorithm; pin both code and dependency versions in any future protocol.

Practical cost is unresolved. The original candidate construction can produce up to 49 starts on each axis and the support cap is 504 donors. A naive implementation can therefore require roughly `49*49*504` integrals per query/cap before considering normalizers. This is a symbolic bound, not a measured workload. Original separable product calculations have major computational advantages. Caching per-donor normalizers across rectangles/caps is legitimate; changing the law, using unvalidated interpolation or sampling to make the run finish is not.

## Required synthetic gate before any predictive run

1. Prove exact legacy dispatch at zero correlation: weights, bandwidths, state masses, scores, tie behavior and selected zones. Preserve all other-state paths exactly.
2. Check normalization, nonnegative bounded rectangle masses, additivity, monotonicity, swapped-axis symmetry and full-domain mass. Use independence identities and the analytic centered-normal quadrant identity `P(++ )=1/4+asin(rho)/(2*pi)` as synthetic checks; the latter is a mathematical boundary fixture, not a change to donor-state classification.
3. Compare genuinely different numerical routes, such as conditional one-dimensional quadrature and independently written high-precision direct integration. Repeated seeded QMC, copying the production integral or calling the same library twice is insufficient. Shared forest/core infrastructure must remain disclosed.
4. Cover narrow/tail rectangles, negative correlation, small normalizers, near-boundary correlation, bandwidth floors, empty state 3, sparse/flat weighted support and degeneracy. Freeze absolute/relative tolerances and the admissible numerical domain before source data or scores.
5. Propagate mass errors into rectangle-score uncertainty. When contenders overlap within error, use a predeclared refinement/tie rule. A finite float and a small integrator error estimate alone do not prove the selected argmax. Do not silently clip invalid masses, remove sessions or introduce an unlogged fallback. Any identity fallback must be frozen, audited and retained in ALL-session accounting; otherwise abort the candidate globally before scoring.
6. Benchmark only synthetic grids/supports first. Validate error and practical runtime together. No feasibility claim is made here.
7. Independently reconstruct the unchanged support chronology and state identity: use only donors whose outcomes were closed by the relevant training cutoff. Correlation selection cannot consult the current realized extension state, target or future labels. Add poison tests for forbidden future/current outcome access. The renderer must integrate all four forecast states rather than choose a state from truth.

Only after that gate, a separately frozen protocol could authorize the original 022 matched baseline and this single contrast. Keep W1/W2, ALL 1551 eligible validation sessions, missing forecasts as failures, original support/forest/Scott/grid/tick rules, and the untouched final test. Repeated validation remains exploratory. No bandwidth/rho/grid tuning after outcomes, no new feature or branch grid, and no performance or 30% claim follows from this review.

## Stop conditions

Stop if fixed marginal laws are a literal requirement; if the final candidate is redefined into an earlier closed branch; if zero-correlation identity fails; or if independent numerical accuracy and stable selection cannot be validated at practical cost. Do not replace those failures with a different copula, sampling approximation, broader grid or post-score tuning. The present review ends before implementation and numerical/source access.
