# EXP-20261125-042 — paired future excursion transport

Prepared before scores, 25 November 2026. Hypothesis: transporting historical
final extensions also transports censoring by each historical observed prefix.
Model the remaining-path excursion pair around the midnight close instead,
then apply current known prefix barriers. This retains paired sides and changes
neither width nor publication time. No claim of 30 percent or independent gain.

Historical row i: anchor is the last close with available_at <= midnight NY;
future_hod/lod are same selected-contract extrema on calendar bars whose
timestamp >= cutoff through session end. No completed midnight-start bar is
available to the current query. Entire-session certification gates the training
labels, used only after end <= current cutoff. Product-calendar certification,
bounded-missing TR/ATR and receipt limits remain inherited from v8.

Define U_i=max(future_hod_i-anchor_i,0)/ATR_i and
D_i=max(anchor_i-future_lod_i,0)/ATR_i. Adding anchor as an initial path point
does not change the union with observed prefix, which contains that anchor.
For current barriers bH=(observed_H-anchor)/ATR and
bL=(anchor-observed_L)/ATR, scenario extensions are
(max(U_i-bH,0),max(D_i-bL,0)). Historical U,D remain a same-date pair.
No independent marginal shuffle, generated market observation or raw rollover
gap occurs. These transformed future paths are predictive scenarios, not
reconstructed observations of the current session.

All 2,019 training-valid midnight v8 rows have future labels. For those rows,
the identities HOD=max(observed_H,future_hod), LOD=min(observed_L,future_lod)
and observed_L<=anchor<=observed_H were checked before scores (normalized
identity error at most 4.45e-16 from floating arithmetic). All 2065 v8
midnight snapshots are before 2025. No cache or raw-source change is needed.
No existing model reads these future labels; previous future-only metrics are
diagnostics, not this learned conditional scenario distribution.

Three methods times W1/W2 = six evaluations, with two baseline controls:

1. Baseline: exact022 full deviations context, original MonthlyDistribution
   leaf forest and original Scott renderer.
2. Transport: original forest partitions, original weights and original
   monthly support dates. Replace historical final extensions by U,D scenarios
   projected through current barriers. Transport minus baseline measures this
   changed representation and its resulting Scott bandwidth/atoms.
3. Learned: same forest and historical rows, but learn partitions on log1p(U,D)
   rather than log1p(final extensions). Project the same future support through
   current barriers. Learned minus transport tests changed partition targets.

Same 128 trees, depth6, leaf20, max_features.8, seed271828, n_jobs1, monthly
fit, last504 closed scorable sessions and min60. Under180 rows, both new
samplers use exactly original nearest-neighbor IDs and uniform weights, then
apply future transport; no separate learned fallback is fitted. Within-month
cached support remains the original fit-date history, never silently replaced
by the current sliding window. Record support count and SHA256 of ordered
session IDs; no raw future prices added to public aggregates.

Scott renderer, zero atoms after current clipping, original candidate grid,
normalization and tick handling remain unchanged. Censoring is distinct from
destruction of paired dependence: the baseline already retains paired outcomes.
The transformed support is not the same final-extension support, explicitly.
The bandwidth is recomputed from projected support under the same rule; a score
change cannot be attributed exclusively to forest learning or atom calibration.

All1551 eligible2019–2024 sessions remain the denominator. Missing forecasts
and23 uncertifiable targets fail. W1 total50 points per zone; W2 total
50*anchor/27000; tick.25; one contiguous immutable zone per extreme. No width
change, final NQ2025+ stays closed, no production. Validation repeatedly reused,
all gains exploratory, no post-score retuning within042.

Before scores: target/barrier identities; paired mapping; exact transport
weights and monthly support; independent encoded-target forest check; direct
sampler poison of all current labels; fallback IDs; closed-history/backward
fences; exact baseline; mass/caps/ticks; full project tests. Parent records the
actual test total in the prescore artifact before freeze. After scores:
exact022 controls, source and support hashes, metrics/years/states/future,
cap/tick/fence audits and paired temporal block intervals for transport versus
baseline and learned versus transport, plus best022W1/031W2 references.
Freeze code/config/protocol before any scores; no scores calculated here.
