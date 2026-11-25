# EXP-20261125-045 — bounded optimizer-budget follow-up

Prepared before scores,25November2026. Numerical hypothesis: increasing only
L-BFGS-B maxiter from200to2000 can reduce the unfinished training objective
and iteration-limit terminations observed in044. This is not a claim that
predictive coverage must increase. Project primary metric remains joint HOD/LOD
coverage on all1551eligible sessions; training-objective diagnostics do not
replace it. No return to043policy-tree tuning and no change to044results.

Frozen diagnostic results/TEMPORAL_COVERAGE_V36_OPTIMIZER_DIAGNOSTIC.json:
288finite fits,167messages STOP: TOTAL NO. OF ITERATIONS REACHED LIMIT,
121reported-success messages CONVERGENCE: RELATIVE REDUCTION OF F <= FACTR*EPSMCH.
No gtol-success claim. Limits by chronological/permuted andW1/W2:
65/14/65/23 of72fits each. Diagnostic SHA256:
a83ff2161f27b0babecbc78eb73bd5bac5515f4b11b451e060ef2650ed7f6675.
This diagnosis reads old immutable journals, not newly refitted200models.

Only numerical budget changes. Same722parameter network, two width2filters,
tanh, flattened10hidden values and64coverage logits. Same chronological hours
or fixed[0,2,4,1,3,5]permutation,4channels from immutable hourlyv13source,
same64actions025, row-specific W1/W2caps/ticks and binary memberships. Same
sum64log-loss per session plus10weight ridge/(2n), unpenalized biases. Same
seed271828, Normal(0,.05)initial weights, conv biases0, training-frequency
smoothed logit head biases. One start from the same initialization, not a
warm start from044parameters. No target, source, scaling or gradient change.

L-BFGS-B maxiter2000,ftol1e-9,gtol1e-6,maxls20. All other explicit and implicit
optimizer limits/defaults remain unchanged, including function-evaluation
limits. Another unchanged limit can stop a fit before2000. No multistart,
early stopping selected on validation, alternative budget grid or automatic
extension after045. Finite parameters/objective/gradient remain usable for
ALL returned statuses, including ABNORMAL, without reclassifying convergence.
Exceptions/non-finite results retain the same cached-month exact022fallback.

Preserve src/models/temporal_coverage_v36.py byte-for-byte. Its SHA256 before
and after v37 construction is
1bbd28b80d967e2cadc65bc81cc5a83af2d431e09e872c7b2a41b92070ddd92b.
New TemporalBudgetRectangle subclassesv36 and overrides only prepare with a
bounded copy: maxiter2000 and budget/provenance metadata. Architecture, loss,
gradient, initialization, scoring, rendering and fallback functions are reused
directly. No global monkeypatch. A test normalizes only the budget literal and
provenance statement and requires identical prepare ASTs. Oldv36is not edited.

Six evaluations: budget_baseline exact022, budget_chronological2000 and
budget_permuted2000 underW1/W2. The200controls are the audited immutable044
journals, paired by method/cap/session and monthly fit date. Never rerun200
models merely to reproduce their control scores. New baseline remains exact022
and has the same legacy source context. Every custom publication prepares the
original baseline BEFORE any CNN fit, preserving cadence on incomplete inputs.

Same last504closed scorable rows, monthly fits, min60forecasting,180complete
training sequences. Channel median/IQR pooled over known six-hour histories,
same missing-data and cutoff checks. Only closed historical labels; current
query has no HOD/LOD/future/state/target-certification. Finite iteration-budget
outputs may be unconverged local solutions; even reported success is no global
optimum certificate. Sequence permutation does not remove information.

First assess numerical outcomes on288distinct fits, deduplicated by method,
cap and fit cutoff: same ordered support/hash, scale, initial objective and
unchanged objective definition;2000minus200 training objective, counts of
decrease/equality/increase, statuses/messages,nit/nfev,finite output andfallbacks.
Use1e-9*(1+abs(objective200)) as declared descriptive roundoff tolerance, not a
performance-selection rule. For121fits already reporting success under the
200-iteration budget (not necessarily strictly before iteration200), expect
identical predictions/objective and iteration count as a natural control.
Record discrepancies rather than silently replacing or rerunning old journals.
More budget allows at most300600additional iterations on the167limited fits.
This is not a wall-time bound: line-search/function costs and stopping can differ.

Then report exploratory coverage: paired045minus044permethod/cap, all1551
sessions, temporal block uncertainty and comparisons to conserved022W1/031W2.
An improved training objective can worsen coverage. Do not assert a coverage
gain, select a different budget or redefine the denominator after observing it.
Validation has been reused repeatedly; no independent confirmation or production.

W1total50points andW2total50*anchor/27000unchanged; tick.25, single contiguous
immutable zone per extreme. Missing forecasts and23uncertifiable targets fail.
Final NQ2025+closed. No raw rollover TR, licensed prices or proprietary source
redistribution. Original calendar/ATR/receipt/vintage limits inherited.

Before scores: sourcev36hash/AST invariance, fake optimizer verifies only2000
versus200options, mock naturally-converged path identical, direct score poison,
finite2000-limit usability, caps/ticks, fallback and exactbaseline tests. These
do not refit any200validation model or measure predictive performance. Parent
records targeted/full test totals before freeze. After scores: generic lineage,
metrics/year/state/future and cap/fence/hash audits; refit only the new2000
models with independent support/scaler/reward/forward checks and compare the
old immutable200controls. Preserve all negative and numerical outcomes.
