# Planned BEA calendar features v44

Frozen source/feature hypothesis for EXP-20261126-052. This adds information from initial OMB annual plans, not realized macroeconomic values or surprises. PIO means the exact source family Personal Income and Outlays; it is not a fabricated PCE price series. GDP includes the twelve monthly advance/second/third estimate publication dates, not twelve separate quarters.

## Source transcription and limitations

`configs/planned_bea_schedules_v44.json` contains literal full ISO-date arrays: twelve GDP and twelve PIO dates for each of 2019, 2021 and 2022, totalling 72 facts. Each year records the local PDF, SHA256, official URL, page 3 and table coordinates in PDF unrotated media-box points. The scope coordinates locate the entire page/table, not individual date cells; additional exact bounding boxes for the family anchor words Gross and Personal locate the corresponding rows even on rotated pages. Root independently rendered and inspected these pages with Poppler and checks all 72 facts against them. Extraction text alone cannot establish monthly cell alignment.

Multi-date cells are intentional: PIO has no February 2019 date and March 1 plus 29; no September 2021 date and October 1 plus 29; no November 2022 date and December 1 plus 23. Arrays must not be created by zipping twelve extracted numbers to twelve months.

Local source hashes and URLs inherit `data/manifests/public_omb_v16.json`. Publication evidence inherits `data/manifests/omb_publication_evidence_v16.json`, with conservative knowledge at January 1, 00:00 New York of the source year. The dated Census citations establish availability of the announced calendar; exact historical PDF bytes remain uncertified (`exact_historical_pdf_bytes_certified=false`). These are INITIAL PLANS ONLY. No realized reschedules, cancellations, receipt times, release times, macro values or surprises are claimed. The 2019 shutdown makes the distinction particularly material. No fresh sources or later editions are substituted after outcomes.

## Feature and causal contract

`planned_bea_features(session, cutoff, schedules)` returns `(features, known_at_or_None)`. Exports `KINDS=['GDP','PIO']` and seven `COLUMNS`: `planned_bea_known` plus `planned_bea_GDP_today/days_until/days_since` and `planned_bea_PIO_today/days_until/days_since`. The session's calendar date is used exactly as in v16. A source year must exist and its knowledge timestamp must be no later than publication cutoff BEFORE either event array is accessed. Missing or not-yet-known year returns known=0 and six nulls.

For a known year, today is membership in its literal dates. Days-until considers dates >=today and days-since dates <=today; minimum distances are capped at 31 as in v16. If no date exists in the corresponding direction within that same source year, the value is null. No cross-year lookup or inference fills a missing edition. Dates are date-only information, with no invented release timestamp.

`augment_rows` is pure, preserves all rows and legacy values, adds seven features and separate metadata `planned_bea_source_known_at`. Original `feature_source_latest`, labels, target quality and calendar admission remain unchanged. Source dates and midnight/open cutoffs are not final-price receipts; only the documented conservative calendar knowledge assumption is used. The final NQ2025+ reserve remains closed.

## Builder and validation

`scripts/build_planned_bea_v44.py` reads the immutable v8 cache (4130 rows, 2065 per publication mode), source/evidence manifests and the three already local PDFs for hash verification only. It must not run until root commits source/builder/protocol freeze. It creates private `data/processed/planned_bea_examples_v44.json`, feature groups `configs/planned_bea_feature_groups_v44.json` with group `planned_bea`, and public `data/manifests/planned_bea_features_v44.json`. The manifest records parent/config/evidence/source PDF/code/protocol/group/output hashes and availability counts, without raw market bars or new performance. Rebuilds must be byte-identical; no nondeterministic timestamps.

Unit tests cover literal anomalies/counts, between-event distances, cap31, absent directions/year, publication equality and future-date poison, pure legacy preservation and final-reserve rejection. Root independently verifies source transcription and cache lineage after freeze. All 1551 eligible validation sessions remain in scoring, with missing forecasts counted as failures; no source or target admissions are changed. Model controls and result evaluation are owned separately, with no parameter search or generation before freeze.
