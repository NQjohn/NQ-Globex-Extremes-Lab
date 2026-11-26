# V55 — synthetic correlated-kernel numerical prototype

Date: 2026-11-26. Scope: **synthetic numerical feasibility only**. The original [review](CORRELATED_KERNEL_REVIEW_V55.md) is unchanged. Owned additions are `src/numerics/correlated_kernel_v55.py`, `tests/test_correlated_kernel_v55.py` and this document. No market cache, prices, labels, scores, model/config or statistical correlation estimator was read, changed or fitted. This is not a predictor and does not authorize an experiment.

**Finding:** a deterministic Mehler/Hermite expansion supports a factorized rectangle grid and a useful analytic series-truncation bound on the tested synthetic domain. The current prototype passes 103 tests. Invented 49×49 grids with 504 donors take approximately 1.5 seconds each at extreme correlations on this installation, with series-only weighted error bounds below the requested `1e-10`. This is a plausible numerical route, not full floating-point certification, an argmax certificate or an end-to-end research result. Statistical rho selection remains unspecified.

## Definition and derivation

Scott **diagonal scales** remain fixed in the proposed law. Positive-quadrant truncation of a correlated Gaussian changes its marginal laws; no fixed-marginal claim is made.

The primary [NIST DLMF Mehler identity, Eq. 18.18.28](https://dlmf.nist.gov/18.18.E28) is stated for physicists' Hermite polynomials. Under `He_n(x)=2^(-n/2) H_n(x/sqrt(2))`, it gives the probabilists' standard-normal expansion used here. [DLMF §18.3](https://dlmf.nist.gov/18.3) supplies Hermite orthogonality conventions. No statistical novelty is claimed.

Here is the prototype's derivation. Let `h_n=He_n/sqrt(n!)`, orthonormal in standard normal measure. For interval `I=[l,u]`, define

`a_0=P(Z in I)=p`,

`a_n = integral_I h_n(z) phi(z) dz = [phi(l)He_(n-1)(l)-phi(u)He_(n-1)(u)]/sqrt(n!)`, `n>=1`.

The endpoint identity follows by differentiating `phi(z)He_(n-1)(z)`. Infinite endpoints contribute zero. For two standard normals with correlation rho, `abs(rho)<1`, integrating Mehler gives

`P(Ix,Iy) = pX*pY + sum[n>=1] rho^n*a_n*b_n`.

Alternatively expand the two bounded interval indicators in the orthonormal basis and use the conditional-normal eigenvalue `rho^n`; the indicator expansions converge in L2. This avoids assuming pointwise interchange at interval boundaries. Parseval gives `sum[n>=1] a_n²=pX(1-pX)` and similarly for Y. After retaining orders `0..N`, Cauchy–Schwarz yields the real-arithmetic remainder

`eN <= abs(rho)^(N+1)*sqrt(pX(1-pX)*pY(1-pY)) <= abs(rho)^(N+1)/4`.

Negative rho is allowed: the estimate retains its alternating signs; the bound uses absolute rho. No Monte Carlo, QMC or stochastic normal CDF is used.

## Positive-quadrant normalization and ratio error

For nonnegative donor means `muX,muY` and positive diagonal scales `bX,bY`, the quadrant denominator is the same rectangle series with standardized bounds `[-muX/bX,infinity]`, `[-muY/bY,infinity]`. Each donor has its **own** denominator; its original supplied weight is retained. A common normalization of the weighted mixture would change donor weights and is not used.

Let `N,D` be the true numerator/denominator, and `Nhat,Dhat` their finite series, with errors at most `eN,eD`. Nonnegative means imply

`D >= m(rho) = 1/4 + asin(rho)/(2*pi)`.

This follows because increasing either mean enlarges the corresponding standardized quadrant event; at both means zero the centered-normal quadrant identity applies. In particular, at rho `-0.95` the lower bound is about `0.05054`, not `1/4`. The permitted numerical domain is `abs(rho)<=0.95`; no singular Gaussian is admitted.

Because `0<=N<=D`, if `eD<m`, then `Dhat>=m-eD>0`, and

`abs(Nhat/Dhat-N/D)`

`<= abs(Nhat-N)/abs(Dhat) + (N/D)*abs(D-Dhat)/abs(Dhat)`

`<= (eN+eD)/(m-eD)`.

This bound concerns exact finite-series arithmetic. It does not include rounding in computed probabilities, Hermite terms, matrix products or division. The implementation refuses an insufficient positive-normalization bound rather than clipping the result into `[0,1]`.

For nonnegative fixed donor weights, multiply each donor's bound by its weight and sum. The code computes a grid-specific bound using actual marginal interval probabilities and each denominator's series bound. Their weights may sum to the state-3 mass below one; they are not renormalized. The other three states are outside this numerical module.

## Degree selection before any outcomes

The default absolute **series** tolerance is an engineering value `1e-10`. No outcomes informed it. `order_for_tolerance` chooses the degree analytically, not by observing convergence or scores. For state mass `S`, let `t=abs(rho)^(N+1)`. The worst-case weighted conditional error is bounded by

`S*(t/2)/(m-t/4)`.

To ensure it is at most epsilon, select the smallest supported integer N satisfying

`t <= epsilon*m/(S/2+epsilon/4)`.

The code solves this logarithmically and checks the inequality at the integer boundary. At rho zero or state mass zero, degree zero suffices. The supported degree is at most 1024; requesting a tolerance beyond that bound fails explicitly. User-supplied fixed degrees remain available for synthetic convergence tests; they carry their actual error estimate rather than an assumed tolerance guarantee. The rho bound is numerical scope, not a chosen statistical estimator or clipping policy for a future predictor.

## Floating point, remote endpoints and exact zero route

The normalized recurrence is

`h_0=1`, `h_1=x`, `h_n=x*h_(n-1)/sqrt(n)-sqrt((n-1)/n)*h_(n-2)`.

Raw factorials and unnormalized polynomial values are avoided. Density exponents are tracked separately, with dynamic per-endpoint mantissa rescaling. This matters on the tested Windows build: NumPy `longdouble` is only 64 bits. An earlier local attempt to start the recurrence at `phi(40)` underflowed even though the high-order density-weighted coefficient is representable. It was replaced before delivery. A regression fixture compares the degree-512 coefficient on `[40,41]` against exact integer Hermite polynomials evaluated using standard-library Decimal at precision 100. This is distinct from the production recurrence.

Finite standardized endpoints are limited to `[-100,100]`; infinities are handled exactly as endpoints. Coefficients can be inspected beyond representable interval probabilities, but nonzero-width intervals whose computed probability underflows to zero are **rejected by series rectangle/grid evaluation**, since their analytic tail bound could not honestly be computed from that zero. This is an explicit current domain limit, not a zero-probability assertion. No endpoint-to-infinity replacement is currently used. A separately specified replacement beyond ±12 could carry an added absolute Gaussian event-error bound, propagated through the ratio inequality, but has not been implemented or silently substituted.

Normal-CDF differences use survival-side evaluation for positive-tail intervals. Narrow-interval subtraction and recurrence/matrix rounding are still floating-point limitations. Remote relative accuracy is not claimed. The empirical `3e-14` absolute comparison allowance in tests is separate from the analytic series bound and is not a proof of a universal floating-point enclosure.

At **exact rho zero**, the conditional/grid functions explicitly dispatch to original both-positive product operations, including legacy CDF subtraction, denominator floor and clipping behavior; no Hermite sum is used. A synthetic grid is bitwise identical to the original `smooth_rectangle_v12.interval_mass` product on strictly both-positive centers and scales above its floor. Means zero in numerical fixtures represent the continuous boundary limit, not an atom. This module does not implement legacy atom classification, apply a statistical rho, impose Scott scales or claim full-predictor identity. Those obligations remain for any separately authorized integration.

For nonzero rho, scores are not silently clipped. No cell is selected and no near-tie policy is implemented. A future predictor would need combined numerical error bounds and a frozen refinement/tie or global-failure policy before it could honestly certify a rectangle choice.

## Independent deterministic oracle and tests

The oracle integrates the conditional-normal identity directly with `scipy.integrate.quad`:

`integral[a,b] phi(z) * [Phi((d-rho*z)/sqrt(1-rho²))-Phi((c-rho*z)/sqrt(1-rho²))] dz`.

It shares standard-normal CDF infrastructure but does not share the Hermite recurrence, expansion, truncation logic or matrix factorization. [SciPy's primary QUADPACK documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.quad.html) describes its estimated error and convergence diagnostics; this is an independent numerical route, not a rigorous quadrature enclosure. Failed convergence raises an error. `scipy.stats.multivariate_normal.cdf` is not used.

The suite covers signed rho through ±0.95; zero/near-zero centers; full, empty, narrow and remote-tail intervals; analytic quadrant normalization; conditional full-quadrant mass; symmetry; additivity; monotonicity; marginal-law change; recurrence checks; ratio perturbation bounds; exact-zero product parity; normalized per-donor weighting; empty state mass; adaptive degrees; and invalid/singular/out-of-domain cases. A source inspection test excludes predictor/data-access dependencies.

Final targeted command:

```powershell
rtk proxy python -m pytest -q tests/test_correlated_kernel_v55.py --basetemp D:/Projets/nq_globex_extreme_lab/tmp/pytest_v55_numerics_delivered
```

Result: **103 passed in 8.34 seconds**, exit 0. No market sources were involved.

An additional invented check used seed 5511, 120 pairs of lower endpoints uniformly in `[-5,5]`, widths `exp(Uniform(-9,1))`, rho drawn from `[-.95,-.7,-.1,.1,.7,.95]`, and degree 512. Maximum absolute series-versus-quadrature difference was `3.580323564749202e-16`; maximum reported quadrature error estimate was `9.983109375858559e-14`; no comparison exceeded analytic series bound plus quadrature estimate plus `3e-14`. This validates those invented cases, not all real-valued inputs.

## Factorization and synthetic runtime

For each axis, construct arrays `A[n,start,donor]` and `B[n,start,donor]`. For a query's common rho and per-donor denominator D, the weighted grid is

`score[i,j] = sum[n,donor] A[n,i,donor] * rho^n*w_donor/D_donor * B[n,j,donor]`.

Flatten `(n,donor)` and use one matrix product. This avoids a quadrature call per rectangle/donor. It does not assume common donor denominators. Memory scales as `O(N*donors*(nx+ny))`; coefficient arrays and flattened copies can occupy several hundred MB at the benchmark size. No memory-optimized production implementation is claimed.

Budget definitions were read only from code/config: 022 uses 24 quantiles, each shifted twice plus zero (at most 49 starts per axis), and `configs/midnight_smooth_v12.json` specifies a 504-session training window. The invented benchmark uses the worst grid shape and 504 **invented** both-positive donors, not actual donor counts. Seed 551 generates means uniformly on `[0,3]^2`, positive weights normalized to state mass `.65`, scales `(.4,.6)`, span `.3` and 49 evenly spaced starts on `[0,3]`. BLAS is restricted to one thread. Reproduce with:

```powershell
rtk proxy python -m src.numerics.correlated_kernel_v55
```

Environment: Python 3.12.10, NumPy 2.5.0, SciPy 1.18.0; Windows `longdouble` has 64 bits. One measured run after exponent scaling and adaptive-degree selection:

| rho | selected N | grid / donors | seconds | maximum weighted series-only bound |
|---:|---:|---|---:|---:|
| -0.95 | 485 | 49×49 / 504 | 1.554 | 1.59020e-11 |
| 0 | 0 | 49×49 / 504 | 0.00215 | 0 |
| +0.95 | 442 | 49×49 / 504 | 1.463 | 1.62290e-11 |

These are single-call timings, not stable throughput guarantees. Denominators/coefficients could be cached across caps where mathematically identical, but this prototype does not make end-to-end timing, source integration or predictor claims. The data-specific bound is tighter than the conservative degree-selection bound; neither includes floating-point uncertainty.

## Disposition

The synthetic analytic bound and measured runtime did not fail this feasibility stage. Keep the prototype isolated. Before any predictive authorization, root must separately review the mathematical derivation, floating-point/domain limitations, statistical rho specification and source chronology, then freeze an integration and independent audit. No source, forest, feature, grid, cap or performance decision follows from these numerical results. If a required domain cannot satisfy the frozen absolute error/argmax policy at practical cost, stop rather than silently falling back, clipping, dropping sessions or tuning after scores.
