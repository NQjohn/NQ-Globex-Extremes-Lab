# EXP-20261125-031 — causal calibration from closed forecast errors

Frozen before scores,25November2026. Hypothesis motivated by diagnosisv22:
conditional errors of prior out-of-sample forecasts contain bias/dispersion
information not captured by their original zone placement. No current target,
realized extension state or certification flag can choose the current correction.

Fixed source references:022/smooth_scott__deviations forW1 and
027/smooth_scott__native_compact forW2. Preserve original journals unchanged;
verify their hashes against their original manifests, and record the source
library digest. W2 inherits its native60s delay assumption, not certified receipts.
The sources were chosen on repeatedly consulted validation: explicit selection
bias, no independent validation or promotion claim.
These historical source forecasts are retrospective as-of research simulations,
not records of forecasts actually published prospectively in 2019–2024.

Archive source truth separately. Access is guarded by end<=publication; current
and later truths cannot be requested. Select last252closed, scorable source
forecasts with both original zones. Unknown outcomes are excluded from TRAINING
only; every eligible evaluation session remains in the score. Before60closed
errors, copy original zones exactly. Otherwise monthly calibration fits, with
60–252paired residuals: (realH−sourceHcenter)/pastATR and
(realL−sourceLcenter)/pastATR. Never subtract prices across contracts/rolls.

Two methods: equal mass on the closed residual reservoir; or conditional leaf
mass from ExtraTrees once180samples exist, otherwise equal reservoir mass.
Conditional forest:128trees,depth6,leaf20,maxfeatures.8,seed271828, one thread.
Context fixed to log_atr_price,observed_high,observed_low,path_range,path_position,
path_rv,return_360,log_vxn, plus source-center distances from known extremes,
cap/ATR and source predicted rectangle mass. Imputation uses calibration rows only.
The source mass is merely an available model output, not a calibrated probability.

Predictive scenarios = current source centers + closed residuals×currentATR.
Enforce H>=knownH,L<=knownL, then convert to nonnegative extensions for the
unchanged Scott selector (including zero atoms). These are model scenarios,
not invented market observations. Current source and residual fit cutoffs are
tracked separately; composite latest training/fit times must precede publication.
No historical source zone is edited; new forecasts get separate immutable journals.

Two methods×W1/W2=four results on the same1551eligible2019–2024 sessions.
Missing source forecasts remain missing failures;23uncertifiable targets fail.
W1=50total points per zone,W2=50*anchor/27000,tick.25,one contiguous zone per
extreme. Final NQ2025+ closed. No new source, native feature cache or raw prices
opened. Existing calendar/ATR/vintage/availability limitations inherited.

Before scores: current/future truth poison, opaque unclosed-label access rejection,
closed-truth sensitivity, fallback exact-zone parity, source snapshot mismatch,
backward/future/holdout rejection, mass and tick/cap/prefix checks. Audit source
provenance, all output journals/hashes/metrics/years/states/future and calibration
fences. Compare paired block intervals with the exact source per cap; report
warmup and calibrated cohorts without selecting a model retrospectively per date.
No tuning inside031, no live activation.
