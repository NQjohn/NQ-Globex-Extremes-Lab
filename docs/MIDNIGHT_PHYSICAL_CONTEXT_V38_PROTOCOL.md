# EXP-20261126-046 — known physical geometry omitted from the CNN

Prepared before scores,26November2026. Hypothesis: the24input CNN lacks exact
decision geometry even though it is known at midnight. Its close_z is each
hour's last close minus the publication anchor, divided by ATR. Range/RV/volume
do not identify the exact intrahour extrema relative to that anchor; high_z and
low_z exist in v13 but were not among the four selected channels. Nor does a
normalized path determine the admissible width divided by ATR.

This is a specific omission in044/045, not universally new market information:
018 already supplies normalized width and022already includes prefix geometry
and volatility scale. No new data, indicator identity, receipt certification,
raw price source or actual performance is invented. No change to old methods.

Compute three causal inputs for each historical/current publication:

    span_atr = floor_tick(cap)/ATR
    high_barrier_atr = (observed_H-anchor)/ATR
    low_barrier_atr = (anchor-observed_L)/ATR

Use the usable ticked span, not an expanded cap. Anchor is the available last
close, observed extrema the known prefix, ATR the inherited closed-history
measure. These formulas read no HOD/LOD/future/realized-state/certification.
Validate finite inputs, positive ATR and observed_L<=anchor<=observed_H.

Three methods times W1/W2 = six evaluations:

1. geometry_baseline: exact022 Scott using original deviations context from
   the unchanged legacy-preserving hourlyv13cache.
2. geometry_blank:914parameter CNN with three standardized skip inputs masked0.
3. geometry_physical:same914parameter CNN with actual standardized skip values.

Only chronological order is used, fixed as the original temporal architecture;
no choice between chronology/permutation based on this experiment. Both CNNs
keep the original sixhours times close_z/range/rv/volume_share, two filters
width2, tanh and10flattened activations. Concatenate3skip scalars to make13
head inputs. Conv16weights+2biases, head13*64=832weights+64biases =914params.
Outputs and labels are the same64actions025with each row's actual cap/ticks.

Original722parameter initialization is preserved: reuse the frozen initial
conv16,conv biases2,head first640weights andhead biases64. Insert exactly192
ZERO extra head weights. Draw no extra random values. Both914models have
identical initial parameters/logits. Before learning, actual skip values cannot
change logits because their coefficients start0. They can affect gradients.
Blank's added coefficients remain0 mathematically. Extra zero coordinates can
still change numerical optimizer arithmetic versus722; exact old-fit parity is
not presumed. Record comparison to immutable045chronological journals without
refitting them. Primary contrast physical-minus-blank keeps914dimensions fixed.

Fit the three TRUE skip medians/IQRs on the same complete closed training
sequences in BOTH modes, then mask standardized skip values0only forblank.
IQR<=1e-6becomes1. Do not fit blank's scaler from zeros or change channel
scaling. Original four channel medians/IQRs pool the same historical sixhours.
No current value influences a training scaler. Missing sequences retain the
same completeness filter; no new source rows or silent eligibility exclusions.

Same sum64binary log-loss per session and penalty
10*(conv_weights_squared+ALL13head_weights_squared)/(2n). Biases unpenalized.
The only difference between914methods is skip content. No class balancing,
different regularization, architecture search, extra feature interactions,
monotonicity constraints or new action grid. The skip contribution is LINEAR
in each logit, additive to temporal features. A failure does not prove physical
geometry uninformative for all nonlinear models or interaction structures.

Keep045numerical policy: L-BFGS-B maxiter2000,ftol1e-9,gtol1e-6,maxls20,
all other defaults unchanged, unique initialization seed271828, no multistart
or automatic budget extension. Finite parameters/objective/gradient usable for
ALL optimizer statuses, including ABNORMAL, without a convergence claim.
Iteration/function counts and status/message/finite flags remain recorded.
Ridge10, budget2000and seed are not tuned under046. Oldv36/v37files unchanged.

Same last504closed scorable rows, monthly cap-specific models, min60forecast,
minimum180complete temporal sequences forfit. Prepare the exact022baseline on
every valid publication BEFORE any CNN fit or fallback. Current incomplete
sequence, insufficient history, numerical exception/nonfinite parameters or
scores uses its genuine zones/probabilities/Scottmass, not a fabricated CNN
distribution. Active CNNs have null state_probabilities/predictive_rectangle_mass;
record64scores, selected action, scalers/supporthash and skip mode/values only
in private journals. Renderer still uses actual current prefix/ATR/cap in BOTH
modes: blank-score invariance must not imply invariance of zones to real geometry.

All1551eligible2019–2024sessions remain denominator. Missing forecasts and23
uncertifiable targets fail. W1total50points,W2total50*anchor/27000,tick.25,
one contiguous immutable zone per extreme. No completed midnight-start candle,
no raw rollover TR, final NQ2025+closed. Calendar/ATR/receipts/vintages remain
inherited limitations. Validation repeatedly reused, no independent confirmation
and no production/execution. No raw licensed/proprietary source redistribution.

Before scores: analytic gradients on all914coordinates including skip/ridge;
exact722initial block and zero extra weights; blank-logit invariance to supplied
skip values (not rendered zones); physical formulas/caps and64reward memberships;
matched true scalers/init/support; direct current-label poison, history/cutoff/
backward/final fences, monthly cache and fallback; exact022baseline. Ten targeted
tests passed on synthetic fixtures, including mocked optimizer termination;
these are not predictive performance tests. Parent records full total beforegel.
After scores: sources/legacy hashes, exact022/repli parity, support/scalers/
skip formulas, new914forward/objective/scores/actions and numerical diagnostics,
metrics/year/state/future/cap/fence checks, paired temporal intervals physical
minusblank and against immutable045/022W1/031W2references. Preserve negative
results; no feature, budget, ridge or interaction retuning after046scores.
