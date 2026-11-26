# CPI headline point-in-time source contract - v51 R1

26 November2026. MIDNIGHT-ONLY SOURCE CONTRACT approved before any numeric CPI feature extraction, model, fit or score. The candidate remains globally PENDING.

R0 is preserved VERBATIM at CPI_HEADLINE_PIT_SOURCE_CONTRACT_V51_R0.md, SHA256 a4b49c7c50e979517d92a1817875058765f0007da20bd5d269286e9782d6b80c. It is superseded before extraction: its intraday08:30first-print requirement was stronger than needed for a00NYforecast. This revision follows the forecast-time question, not predictive results. The old metadata collector/tests/manifest403 and VVIX artifacts remain unchanged. Frozen057 and NQ2025+ untouched.

## Identity and global readiness

Only CPI-U, U.S.city average, ALL ITEMS,12month NOT seasonally adjusted percent change as explicitly published. Exclude CPI-W, core CPI, C-CPI-U, SAmonthly changes, annual averages, current-level reconstructions, consensus, surprises, differences and threshold variants. BLS numerical/text publications are public domain with attribution; protected imagery/emblems are not used. [BLS copyright](https://www.bls.gov/opub/copyright-information.htm).

Audit ALL actual releases dated2016-01-01 through2024-12-31 and target corrections needed to reconstruct EVERY admissible research midnight BEFORE candidate features or fits. Reference-month headings are not release dates: January2025's release for December2024 must be excluded by actual URL/release date before its fetch. Do not presume108usable numeric records.

If any required midnight value/version cannot be proven at the declared documentary level, the ENTIRE candidate remains pending: no fit, partial-year experiment, day deletion or retrospective availability0/quarantine. Global source readiness is not a predictor. Discovering a later correction cannot create a past missingness signal.

## Uniform daily availability and append-only versions

For EVERY initial/correction event with official public dateD, assign conservative available_at=D+1 at00:00America/New_York. This is the NEXT CALENDAR DATE localized to NY, not24hours added in UTC or the next business day. Apply uniformly, not just to retrospectively corrected documents. Keep printed embargo_at, official event date, conservative available_at, retrieved_at and evidence level separate. Do not invent an intraday publication or receipt time.

An intraday first print superseded on dayD is unnecessary for a midnight-only model IF the terminal public target value forD is positively established. The08:30release later on the SAME date as query00remains future; first admissible query is the following calendar midnight.

Initial and correction events are append-only. Never overwrite an initial event, backdate a correction or rewrite prior contexts. Filter available_at<=cut BEFORE reading numeric/correction payloads. Resolve available versions WITHIN each reference_month, THEN choose the latest eligible reference_month. A correction for an older month must not displace a newer headline. Source age remains measured from the actual INITIAL monthly release, not from reissue/correction.

Initial precedes correction if both become admissible atD+1. MULTIPLE corrections onD need documented order or a proved terminal daily version, not lexical URL/ID order. A target correction on a LATER date requires preceding-value evidence for ALL intervening midnights; otherwise global block. Today's corrected archive text cannot simply be assigned its original embargo date. No future correction metadata participates in a query gate.

## Positive day-level evidence and limitations

Positive evidence means dated primary original/terminal-day content, an explicit primary attestation that target TEXT was originally correct, or sufficiently documented append-only versions. Absence of a correction note, a scope list omitting the target, or agreement between two currently corrected formats is insufficient alone.

The10February2022PDF explicitly states its text/elsewhere were correct originally despite errors in PDF tables. This supports its TEXT, not the corrected table as independent first-print evidence. [BLS2022PDF](https://www.bls.gov/news.release/archives/cpi_02102022.pdf).

| Sample | Primary correction evidence | Other primary dated content | Evidence level |
|---|---|---|---|
|12June2024|BLS reissue/errata made onD for CPI-W paragraph|JEC Senate statement datedD contains the same headline CPI-U12month field|Day-D corroboration, no08:30bytes/receipt proof|
|11July2024|BLS reissue/errata made onD for hospital tables|JEC Senate statement datedD contains the same headline CPI-U12month field|Same day-level documentary evidence|

[BLS June](https://www.bls.gov/news.release/archives/cpi_06122024.htm), [BLS July](https://www.bls.gov/news.release/archives/cpi_07112024.htm), [BLS errata](https://www.bls.gov/errata/home.htm), [JEC June](https://www.jec.senate.gov/public/index.cfm/republicans/2024/6/vice-chairman-schweikert-on-may-inflation-report), [JEC July](https://www.jec.senate.gov/public/index.cfm/republicans/newsroom?id=551348B3-3A30-4E1E-9210-37441D44627E).

These are evidence UNDER an explicitly declared historical-dated-content assumption. A date stamp is not a personal receipt, immutable intraday vintage, or proof that a page was never later edited. R1 removes unnecessary intraday reconstruction, not this limitation. Subsequent-version audit and full2016-24coverage remain required. These two samples do not establish global readiness. DOL June/JulyPDF leads returned403 and are not certified; no bypass attempted.

BLS considers NSA CPI-U/W final when issued with exceptional corrections, unlike annually revised SA or provisional C-CPI-U. This does not guarantee unchanged archive bytes. [BLS revision policy](https://www.bls.gov/opub/hom/cpi/presentation.htm).

## Metadata access boundary

Old collect_cpi_release_metadata_v51.py/tests/cpi_release_metadata_v51.json remain exact: their403result means failed local access, not zero actual releases. New implementation/manifest/tests require R1suffixes. Normal public web tools and official metadata services may be used; no spoofing, proxy/auth/WAF circumvention. A current numeric timeseries API does not by itself provide release/version metadata.

Index work records actual release URLs/dates/header/correction metadata only, not numeric CPI values or prediction masks. Filter actual URL dates before release fetch. Record URL, access method, retrieved_at, hashes and blockers. Search crawl dates and HTTP Last-Modified are not historical publication certificates.

No numeric headline extraction, feature cache, model or score follows until an extraction protocol is separately frozen. Full daily-version evidence, independent verification, hashes, causal-poison tests and feature freeze would then be necessary. ALL1551, W1/W2caps, final holdout and production restrictions remain unchanged. No gain is assumed.
