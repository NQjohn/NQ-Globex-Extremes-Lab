# EXP-20261125-043 — direct joint coverage split objective

Prepared before scores,25November2026. Hypothesis: reducing variance of a
membership vector can spend capacity on changes that do not improve its best
decision. Learn splits from the gain in the best joint-coverage action instead.
This is not another L1/L2 regression on extension sizes, bandwidth, normalization,
mixture or new action grid. No claim that30percent is attained or attainable.

Existing018 learns log-loss on expanded random action proposals.025 learns
ordinary multi-output L2 on128 binary action memberships, then renders a Scott
density rectangle. Neither optimizes the best child decision at each split.
This experiment estimates a discrete conditional coverage function; it does not
learn a complete density or claim calibrated success probabilities.

Three methods times W1/W2 = six evaluations:

1. Baseline is exact022 Scott with the full deviations context.
2. CustomL2 fits random policy trees by squared error on64 action rewards.
3. Decision fits identical random policy trees by direct best-action gain.

The two custom methods have the same output, menu, cap-specific fits, proposals,
stop/admissibility conditions and hyperparameters. Their only algorithmic
difference is split gain. Contrasting either with Scott also changes rendering
and training objective, so the baseline contrast cannot isolate decision gain.

Exact025 menu: GRID=[0,.0625,.125,.25,.5,.75,1.25,2] ATR per side, Cartesian
product64 actions, high index outermost. For each closed historical row, an
action(a,b) gives high_start=max(round_tick(Hknown+a*ATR),Hknown) and
low_upper=min(round_tick(Lknown-b*ATR),Lknown). Span is floor_tick(cap), where
cap is that row's actual W1 or W2. Reward is1 exactly when both final extremes
belong to these zones. Use existing025 coverage_embedding implementation,
selecting its W1 or W2 half. No candidate centered on current truth, no positive
oversampling, no class balancing and no per-output scaling.

One separate model per cap, each128 trees, depth6, leaf20, maxfeatures.8, no
bootstrap. Monthly last504closed scorable rows, min60. Median imputation plus
missing flags is learned from the month's training rows, context exactly022.
Each tree receives all training rows. Root depth0; no split at depth>=6 or
fewer than40rows. Below180history rows, both custom methods use the same
unconditional64 empirical action frequencies with no trees, cached monthly;
this is an explicit fallback, not a new conditional density.

Proposal RNG for each tree index and node path is independent: seed is the
little-endian first8bytes of SHA256(UTF8('271828|tree_index|path')), fed to
NumPy default_rng. Root path is empty, children appendL/R. Choose uniformly
without replacement max(1,floor(.8*imputed_feature_count)) feature IDs, sort
them ascending, draw one independent U[0,1) per selected ID. Threshold is
node_min+(node_max-node_min)*U. Constant columns are discarded; left uses<=.
Require at least20rows in both children. No search for an extra threshold or
extra nonconstant feature if the original proposals are inadmissible.
Shared path RNG gives the same proposal uniforms/feature IDs, but node ranges
and hence numeric thresholds can differ after previous criterion choices have
produced different subsets. No assertion of identical later supports.

Let C be node reward sums across its64actions, L candidate-left sums,
R=C-L, with n,nL,nR row counts. Gains are:

    L2 = sum(L^2)/nL + sum(R^2)/nR - sum(C^2)/n
    decision = max(L) + max(R) - max(C)

These are unnormalized empirical improvement objectives. Choose maximum gain;
exact gain ties choose the smallest feature ID because candidates are sorted.
Split only for strictly positive computed gain; otherwise create a leaf.
This greedy rule can miss useful multi-step/XOR policies and optimistically
selects among actions on training data. No empirical performance guarantee.

A leaf stores its64 empirical reward means. Query routes only on available
features. Average across128trees, choose the lowest action index attaining
the largest score. Render that action with CURRENT prefix, ATR and actual cap.
Scores are finite-menu leaf estimates, not a joint probability distribution.
Predictive_rectangle_mass and state_probabilities are null for custom methods;
record all64scores, selected ID/score, counts and training-session hash in private
journals. No fabricated four-state probabilities or CDF mass. Baseline retains
its original Scott fields.

All1551eligible2019–2024 sessions remain denominator. Missing forecasts and23
uncertifiable targets fail. W1total50points, W2total50*anchor/27000, one
contiguous immutable zone per extreme, tick.25. Only historical ended labels;
current query excludes HOD/LOD/future/extreme-state/target-certification. No
completed midnight-start candle, no raw rollover TR, no NQ2025+ row, no raw
licensed data or proprietary source redistribution. Calendar/ATR/receipts and
external-vintage limitations inherited. Validation reused, no production.

Before scores: manual objective calculations; deterministic path proposals;
synthetic variance change without improved decision; all64 exact025 rewards
and row-specific ticks/caps; direct score label poison; monthly cache chronology;
fallback; min-leaf/depth stopping; exact baseline. Seven targeted tests pass.
Parent records full-suite total before freeze. After scores: exact022 controls,
source/journal hashes, annual/state/future metrics and allcaps/ticks/fences,
rebuild custom action scores/selections and audit tree rules, paired temporal
block intervals customdecision-minus-customL2 and versus conserved references.
No parameter, grid or stopping retuning under043 after reading results.
