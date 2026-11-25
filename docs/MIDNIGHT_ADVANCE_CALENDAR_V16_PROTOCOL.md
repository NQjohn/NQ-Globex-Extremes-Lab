# EXP-20261125-026 — advance macro dates, frozen before scores

25 November2026. Hypothesis: restored advance BLS calendars for2019/2021/2022
can help distinguish conditional distributions on scheduled release days.
Dates are announced editions, never subsequently realized release dates or
release values. No economic surprises or emergency-event hindsight.

Publication evidence: dated Census advance reports25Oct2018,27Oct2020,
27Oct2021 cite their following-year OMB calendars on page4. Use conservative
known-at1January of the following year. Primary-source URLs and citations in
data/manifests/omb_publication_evidence_v16.json. Exact historical PDF bytes
remain uncertified; identification also uses the archived OMB editions and their
preceding-year modification metadata. This is an explicit residual limitation.
Direct Census download returned403; evidence was read through the web tool,
without bypassing the restriction. Public PDFs already fetched from OMB stay local.

Add ten new features, preserving all legacy fields: advance_bls_known, and for
CPI/NFP/PPI: today, days-until-next-listed, days-since-last-listed (capped31).
Unknown/unavailable years or missing prior/next listed event remain missing,
never no-event. Do not assume next-year calendars were already known.
Date arithmetic uses the NY session date; source edition must be available at
publication. No new NQ price rows are read; same pre2025 snapshot cache.

Same deviations context plus the ten features. Two methods: original leaf_forest
and smooth_scott, parameters unchanged (128trees,depth6,leaf20,maxfeatures.8,
seed271828, monthly fits, train504,min60, neighbor fallback below180).
Four results: two methods × W1/W2. W1=50 total points per zone;
W2=50*anchor/27000, floor to .25 ticks, contiguous immutable zones.

All1551 eligible2019–2024 rows;23 unknown targets and missing forecasts fail.
Final NQ2025+ closed. Report HOD/LOD/joint, missing, annual/state/future metrics
and paired temporal block differences versus013/009 and022. Also report macro
event-day versus other known days, using only date features for the cohorts.
Repeated validation and inherited calendar/ATR/external-vintage limits remain.
No production activation or independent validation claim.

Before scores: known-at boundary, all three recovered-year dates, unknowns,
year-end absence of next event, prior/next arithmetic, source evidence; full
recomputation of all4130 features and legacy lineage. Independent journal,
metric, cap/tick/fence and hash audit after scores. No tuning within026.
