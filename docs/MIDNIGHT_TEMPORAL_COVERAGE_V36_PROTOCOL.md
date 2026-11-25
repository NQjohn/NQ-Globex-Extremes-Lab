# EXP-20261125-044 — supervised local temporal filters

Prepared before scores,25November2026. Hypothesis: a small learned nonlinear
filter of adjacent observed hours can predict joint coverage better than the
same capacity applied to deliberately nonadjacent hours.023 flattened hourly
inputs into forests;040 used fixed aligned/DTW distances. Neither trained a
temporal convolution under a joint-coverage binary objective. This is not a
new grid, L2 extension loss or post043 adjustment of its policy-tree criterion.

Source is immutable hourly_prefix_examples_v13.json, the same audited source
as040; no raw data or feature reconstruction changed. Six hours before midnight
NY, four existing channels close_z,range,rv,volume_share. Each source hour
requires12exact same-contract five-minute bars with bar_end<=hour_end and
available_at<=cutoff. Missing/delayed/duplicate hours remain missing, never
filled with invented prices. Receipt/feed/calendar limits inherited. No
midnight-start candle completed at publication, no NQ2025+ prices inspected.

Three methods times W1/W2 = six evaluations. Baseline uses exact022 full
deviations columns from the legacy-preserving v13 source and original Scott.
Chronological CNN uses hours[0,1,2,3,4,5]. Matched control permutes them by
fixed[0,2,4,1,3,5] before convolution. Both CNNs receive the same24values,
same source dates, labels, architecture, initialization and optimizer. The
permutation is invertible: it changes adjacency/inductive bias, not information
content. It is not evidence that scrambled input contains less information.
The CNN uses only these24inputs; contrasts with baseline or023/040 also change
context, family and decision rendering and cannot isolate adjacency effects.

Architecture: two filters, width2hours times4channels, stride1, valid positions5,
shared across positions; tanh activation; flatten fivepositions times twofilters
to10hidden values; linear64logits and sigmoid. Conv16weights+2biases,
head640weights+64biases =722parameters. No extra layers, pooling, dropout,
batch normalization, recurrent state or temporal lookahead beyond known prefix.
Flatten order is hour-position outermost, filter innermost.

Output actions exactly the64Cartesian025grid starts, using that implementation
for closed-label memberships and043action rendering. Separate W1/W2fits;
each historical label uses its own cap and tick rounding. Loss is

    sum_i sum_action binary_log_loss(logit_i_action,R_i_action)/n
      + 10*(sum(conv_weights^2)+sum(head_weights^2))/(2*n)

Biases are unpenalized. No class balancing, proposal sampling or per-output
standardization. These64correlated labels do not create64times more independent
sessions. Scores are uncalibrated finite-menu estimates, not a complete density.
No four-state probabilities or CDF mass are invented for an active CNN.

Initial values fixed before metrics: NumPy default_rng271828, draw16conv
weights then640head weights independently Normal(0,.05); conv biases0;
head biases logit((closed_action_success_count+1)/(n+2)). Same training data
give identical initialization to both chronology treatments. One start only.
Use scipy.optimize.minimize L-BFGS-B, analytic gradient, maxiter200,
ftol1e-9,gtol1e-6,maxls20. No bounds, restarts, early stopping on validation,
warm starts or optimizer choice selected after scores. Outer runner limits
threads to1; model does not change the global thread policy.

At each monthly first publication, use last504closed scorable historical rows,
then retain rows with all selected24values finite for CNN training. Minimum180
complete sequences; overall forecast min60 as original runner. Pool all six
hours of those training rows for each channel's median and IQR. IQR<=1e-6
becomes1; standardize without clipping. Scale is position-independent and
commutes with the fixed permutation. Never fit a scaler on current/future data.
Cache model/support/scaler for that cap/month; no current truth or realized
target-certification flag reaches the query.

Prepare the exact022baseline at EVERY valid publication BEFORE any CNN fit or
query-completeness fallback. This preserves its monthly cadence even when CNN
cannot publish. Baseline preparation reads only closed historical labels and
cannot feed current labels into CNN. Baseline output cannot influence CNN
initialization, training, scores or selected action. Current incomplete sequence,
fewer180complete historical sequences, optimizer exception/nonfinite parameters
or nonfinite query scores uses that exact baseline's zones, mass and state
probabilities; record the fallback reason. This is neither dropped eligibility
nor a fabricated sequence. Fallback metadata distinguishes it from an active CNN.

Finite optimizer parameters with finite objective/gradient are usable for ALL
returned optimizer statuses, including iteration limits and ABNORMAL/line-search
termination. No status is selectively rejected when these finite checks pass.
Record success,status,message,nit,nfev,objective and finite/nonconverged-usable
flags. No convergence claim follows from mere finite output. Failed fits are
cached for that month rather than repeatedly retrying until an attractive score.

Active CNN picks the lowest action index at maximal score and renders one
contiguous zone per extreme using CURRENT prefix,ATR and cap. Record64scores,
selected action/score, fit dates/support hash, scaler and optimizer diagnostics
in private journals. Active predictive_rectangle_mass and state_probabilities
are null. The exactScott fallback retains its genuine original fields.

All1551eligible2019–2024sessions stay in the denominator. Missing forecasts
and23uncertifiable targets fail. W1total50points; W2total50*anchor/27000;
tick.25; zones immutable. No width modification, final2025+ closed, no production
or execution. Retrospective reused validation, not independent confirmation.
No raw licensed prices or proprietary source redistributed.

Before scores: all722analytic gradients versus numerical differences including
ridge/bias terms; source ordering/permutation/scaling; same initialization and
rewards; direct query-label poison; history/backward/final fences and cache;
finite iteration-limit handling; all fallback modes; caps/ticks; exact022control.
Tests using synthetic optimizer termination exercise error/status handling,
not model accuracy. Parent records targeted and full totals before freeze.
After scores: source/legacy hashes, exact022controls and repli parity, metrics
byyear/state/future and fences/caps/ticks; reconstructed CNN scores/actions,
support/scalers and optimizer counts, paired temporal intervals chrono-minus-
permuted and against conserved references. No optimizer, seed, architecture,
regularization, scaling or permutation retuning under044 after reading scores.
