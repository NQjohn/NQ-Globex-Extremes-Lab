# EXP-20261125-033 — partial cross-asset information

Frozen before scores,25November2026. Source extraction rules frozen atb13bcd5.
Hypothesis: pre-midnight EURUSD/or information adds predictive context beyond
NQ-only022 and beyond availability/date markers. No cross-asset targets.
Source preparation revealed351eligible usable EURUSD contexts,358gold,1GER40;
exclude GER40 from MODEL context for insufficient availability, before scores.
All source-preparation outputs remain archived, no outcome-based row deletion.

Source cache1,350,570OHLC rows pre2025; separate immutable derived feature
cache4130rows including1551eligible midnight dates. Source protocolv25 applies:
M1 duration60s plus assumed delivery60s, stale>10min or<20bars price fields
unknown; no spread/volume, no current or future target, no completed midnight bar.
Historical receipts uncertified, CFD bid quotes not exchange futures.

Four methods each W1/W2=eight evaluations, one fixed context:
022 deviations(base,market,external,path,liquidity,deviations), plus14EURUSD/gold
fields. Baseline removes14columns and reproduces022 exactly. Blank control
keeps14columns but masks ALL values unknown. Availability keeps only each
symbol's coverage and staleness, masks10price-derived fields. Prices keepsall14.
Blank,availability,prices use identical column dimensions and monthly forest
hyperparameters; different nonconstant columns can still change forest splits.
Baseline-vs-blank measures structural feature-dimension effects, not new data.
Before either asset exists, the three augmented designs are identical. Report
parity in that era; don't attribute an earlier divergence vs022 to new quotes.

Unchanged MonthlyDistribution leaf forest128trees,depth6,leaf20,maxfeatures.8,
seed271828,n_jobs1,window504,min60,neighbor fallback under180,monthly refits.
Scott rectangle selector unchanged. Features imputed from closed training only.
Never inspect current HOD/LOD to select mask/context/zone or availability cohort.

Primary all1551sessions2019–2024; absent predictions and23uncertifiable targets
fail. Single contiguous zone per extreme, total capW1=50points,W2=50*anchor/27000,
tick.25, immutable after publication. Final2025+closed. No tuning within033,
per-year model choice, source interpolation into missing eras, or activation.

Before scores: source cache hashes/time bounds, full feature reconstruction,
legacy-field parity, current/future-price poison and lag/source rejection,
masked-price invariance, exact baseline022 synthetic parity, missing-era
augmented parity, caps/ticks/mass and full tests. After scores: independent
journal/source lineage/metrics/year/state/future audits, exact baseline022 full
parity, early-era augmented parity, paired block intervals vs blank/availability
and conserved best022W1/031W2. Report all1551 plus availability cohorts defined
from features only, always keeping missing/unknown outcomes as failures.

Repeated validation and partial source era can confound results; IC do not
correct repeated selection. No independent validation or causal economic claim.
Calendar/ATR/IV-vintage limitations inherited. Missing context is not a missing
forecast and does not change eligibility.30%is a target, never presumed achieved.
