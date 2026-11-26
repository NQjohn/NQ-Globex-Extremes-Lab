# EXP-20261126-047 — shared conditional bias before tanh

Prepared before scores,26November2026. One bounded representation hypothesis:
known decision geometry can modify how a temporal filter responds to the path,
rather than only add a separate linear contribution at the output as046did.
046's negative result does not establish this as the cause or imply a gain.
No new data or market-information claim: the three publication features already
exist in046and related information is used by018/022. No scope/width change.

Keep original722parameter indices exactly. Append six zero-initialized values
for G ofshape3*2 at indices722:728. For all five hourly positions:

    hidden[t,f] = tanh(conv_window[t,f] + bias[f] + standardized_geometry @ G[:,f])
    logits = flatten(hidden) @ original_head_10x64 + original_head_bias_64

Conv16+convbias2+head640+headbias64+G6 =728parameters. This is an ADDITIVE
CONDITIONAL BIAS inside tanh, not a multiplicative gate. Same G is shared
across all positions. Mixed logit derivatives with respect to path and geometry
are generally nonzero;046's additive head has zero such mixed derivative at
fixed parameters. That architectural difference is testable without market scores.

Three methods timesW1/W2 =six evaluations. conditional_baseline reproduces022.
conditional_blank masks the three standardized inputs to0; conditional_physical
uses actual values. Both728models have identical initialization, sources,
training dates, scalers, optimization and rendering. The only treatment is
geometry content. Initial G=0 preserves722initial logits, no extra random draws.
With blank inputs and G=0, its likelihood gradient for G is0and ridge also0;
the six parameters remain0 mathematically. Numerical equivalence of an enlarged
optimizer state to the old722fit is not presumed without checks.

Reuse exact046geometry helpers without editing v36/v37/v38:
span_atr=floor_tick(cap)/ATR, high_barrier_atr=(observed_H-anchor)/ATR,
low_barrier_atr=(anchor-observed_L)/ATR. True three-feature median/IQR learned
from the same complete closed fit rows for BOTH modes; IQR<=1e-6becomes1;
only then mask blank inputs0. No current value fits a scaler. Same four hourly
channels close_z/range/rv/volume_share, chronological order, two width2filters,
five positions, immutable legacy-preservingv13cache. No new price source,
completed midnight-start candle, invented missing sequence or final2025+price.

Same sum64binary log-loss per session and ridge10/(2n) on conv/head weights
AND G, not biases. Original722initializer reused unchanged; G6zeros appended.
Same64actions025with actual row-specific cap/tick memberships. No class
balancing, new action grid, output calibration or four-state distribution.
Active custom forecasts retain null state_probabilities/predictive_rectangle_mass.
Record conditional mode and two-valued conditional_shift, plus original temporal
and physical-context diagnostics in private journals; no public raw-data output.

Keep numerical protocol2000iterations L-BFGS-B,ftol1e-9,gtol1e-6,maxls20,
all other defaults unchanged. Same unique seed271828, ridge10, no multistart,
warm start or performance-based termination. Finite parameters/objective/gradient
remain usable for ALL returned statuses without a convergence/global-optimum
claim. Record success/status/message/nit/nfev/objective/finite flags. Minimum180
complete sequences from last504closed scorable rows, monthly cap-specific fit,
min60forecast. Current labels and target certification remain hidden.

Prepare original022baseline on every valid publication BEFORE conditional
training or fallback. Same incomplete-current/short-history/numerical failure
fallback with genuine original zones, states and mass. It may inspect closed
historical labels independently but cannot affect custom scores or initialization.
All1551eligible2019–2024sessions remain denominator. Missing forecasts and23
uncertifiable targets fail. Zones immutable, tick.25, W1total50points and
W2total50*anchor/27000, one contiguous zone per extreme. No raw rollover TR,
production or execution. Calendar/ATR/vintage/receipt limits inherited.

Primary contrast physical728minusblank728. References045chronological722and
046additive914are immutable journal comparisons, never refitted here. Comparing
with914changes parameter count and function class simultaneously and cannot be
called a pure interaction-only ablation. Validation repeatedly consulted; scores
and unadjusted temporal intervals remain exploratory, not independent validation.

Limitations: G maps three correlated inputs into at most two linear combinations;
it cannot express arbitrary geometry conditioning. Shared shifts can saturate
tanh, weaken path sensitivity and worsen coverage. Constant/correlated geometry
reduces identifiability; filter sign/permutation symmetries also preclude economic
interpretation of individual Gcoefficients. No monotonicity in width, arbitrary
interactions or predictive probability coherence is imposed. Nonconvex fitting
can find different local outcomes; more iterations do not certify a global optimum.

This is ONEdeclared conditional-bias placement, not an architecture search.
No alternative bias placement, multiplicative gate, filter count, interaction,
ridge, scaling or optimizer grid is introduced under047after reading results.
Any negative or numerically inconclusive result is retained explicitly.

Before scores: gradients on all728coordinates including G/ridge; synthetic
nonzero cross derivative versus additive046; original722index/logit preservation
atG0and blank Ggradient0; same real scalers/support/init; direct current-label
poison, closed-history/cutoff/backward/final fences, monthly cache, fallback and
caps/ticks; baseline exact022. Ten targeted synthetic tests passed, not predictive
performance tests. Parent records full-suite total beforefreeze. After scores:
source/legacy/input hashes, exact022/repli controls, support/scalers/geometry and
conditional-shift/forward/objective checks, optimizer diagnostics, metrics byyear/
state/future and caps/fences; paired temporal intervals and immutable reference
comparisons. No raw licensed data or proprietary sources redistributed.
