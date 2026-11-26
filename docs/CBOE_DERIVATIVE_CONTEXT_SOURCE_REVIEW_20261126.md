# Cboe derivative context — source and chronology review

26 November2026. Feasibility/source review only; initially no source downloaded,
followed by the explicitly authorized limited personal noncommercial acquisition
documented below. No feature builder, fit or predictive score. NQ2025+not opened.
Frozen057 files are unchanged.

Repository searches for VVIX, VIX9D, VIX3M, VXV and term-structure usages found
no tested implementation, manifest or named private cache for these series.
The ignored-file inventory contains only fred_vxn_vix_2016_2024.csv among these
names. Existing external features derive from VXNCLS/VIXCLS: log_vxn, VXN/VIX,
five-day VXN change and Kestrel-scaled products. Existing prepare_iv assigns
observation_date+2BDay at18hNY, explicitly an assumption rather than a historical
vintage certificate. This review establishes source novelty relative to the
tested project, not predictive usefulness.

## Real identities and primary access

Cboe's current SPX term methodology distinguishes VIX9D (9days) and VIX3M
(93days, not a fabricated exact90day tenor). Both use SPX-option information;
neither is NQ/VXN implied volatility or a VIX futures contract. The document
lists October2013 launches for both and earlier first-value dates, making the
2017–24 research interval post-launch. Its current dissemination table is
9:31–16:15ET on Cboe RTH business days. The document is version7.0 revised
March4,2026, so it is not proof of unchanged2017–24 calculation or daily-file
publication timestamps. [Cboe SPX term methodology](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Selected_SPX_Target_Expected_Volatility_Term_Indices.pdf).

Cboe's historical page directly links daily VVIX and VIX9D CSVs. The browser
tool reached these links but cannot parse text/csv; the subsequent limited CLI
VVIX date audit is documented below. VIX3M's candidate official CDN URL
could not be accessed by this browser tool and is NOT certified by this review.
The official term-structure page establishes its identity independently.
[Historical page](https://www.cboe.com/tradable-products/vix/vix-historical-data),
[VVIX CSV](https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VVIX_History.csv),
[VIX9D CSV](https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VIX9D_History.csv),
[term-structure page](https://www.cboe.com/tradable_products/vix/term_structure).

VVIX measures option-implied volatility of the30day forward VIX price using
VIX options; it is not realized volatility of VIX or another equity-volatility
level. Cboe's own March14,2012 announcement states live publication began that
morning. Its2012 white paper explicitly labels prelaunch backtested history.
The current broad-based methodology table instead lists a February2014 launch
entry; record this documentary discrepancy rather than silently merging dates.
Either date precedes2017, but neither certifies today's downloaded historical
values as the exact values available then. [Cboe announcement](https://www.prnewswire.com/news-releases/cboe-introduces-vix-of-vix-benchmark-index-provides-a-gauge-for-measuring-volatility-of-the-vix-index-itself-142607166.html),
[2012 white paper](https://cdn.cboe.com/resources/indices/documents/vvix-termstructure.pdf).

The current broad-based methodology specifies VVIX's30day VIX-option basis,
15second RTH dissemination and9:31–16:15ET window. It is version9.0 revised
March30,2026. These current rules cannot be presented as a point-in-time
certificate for every historical date. [Current broad-based methodology](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Selected_Broad_Based_Index_Equity_and_ETF_Volatility_Indices.pdf).

## Chronology, vintages and rights limits

Intraday index calculation by16:15ET does NOT establish when a final daily CSV
was first posted, nor a revision-free vintage. Current histories are revised
downloads, not archived historical delivery receipts. No exact2017–24 daily
file-availability log or historical correction ledger was established here.
Retaining only2017–24 dates and using prior closed observations is necessary
but does not eliminate vintage risk. Any later acquisition must filter dates
before numeric parsing, verify actual headers/identities/missing dates/positivity,
freeze bytes and source provenance, and keep private series outside Git.

Cboe's terms provide a limited personal noncommercial viewing/download allowance
and restrict other reuse, redistribution and derivative uses absent consent or
an applicable exception. Public links are not an unrestricted redistribution
licence. This review does not establish that every research/storage/use case
is covered; do not publish raw observations or assume production rights.
[Cboe website terms](https://www.cboe.com/terms/).

## One bounded candidate, not an implementation authorization

The cleanest single next hypothesis is **prior-closed VVIX adds uncertainty
about future volatility beyond the existing VXN/VIX level context**. Use one
new numeric input log(VVIX), with availability and source-age quality fields.
Avoid simultaneously adding term slope and VVIX: that would combine two new
mechanisms and obscure attribution. VIX9D/VIX3M remains an inventoried source,
not a second queued experiment or an ablation promised after a negative result.

If source access and research-use scope are established, freeze the same
conservative2BDay+18hNY availability assumption as existing VXN/VIX. Do not
make a freshest-prior-close versus delayed-existing-IV comparison implicitly.
No intraday values, changes, slope grids, lag searches or calibrated-risk claim.
Four matched methods on original022: strip new columns baseline; allNone blank;
true availability/age plus known numeric0 preservingNone; actual logVVIX.
Main values-minus-quality contrast, original forest/Scott, ALL1551sessions and
both fixed caps, missing predictions/unknown targets fail. Test final closed.
This is exploratory cross-market option information, not identified sentiment
or a directly measured volatility risk premium. A risk-neutral term slope alone
also cannot identify the premium over physical expected variance. No success
or30percent gain is assumed. Source chronology remains a limitation even with
a conservative lag and two freezes.

## Authorized VVIX date-only acquisition follow-up

Script scripts/acquire_cboe_vvix_source_v50.py fetched the directly linked
official VVIX CSV on2026-11-26 at15:04:29UTC. HTTP200 demonstrates technical
access ONLY. The limited personal viewing/download scope comes from the Cboe
terms and the explicit research task; it does not establish permission for
derivative/commercial/production use or redistribution. Those broader rights
remain unestablished. Last-Modified2026-11-25 is current-file transport metadata,
not a publication/vintage certificate for2017–24.

Header is exactly DATE,VVIX. DATE is parsed and fenced to2016-01-01 through
2024-12-31 BEFORE any handling of retained value cells; no numerical observation
was converted at all. Private Git-ignored file
data/raw/public_cboe_v50/VVIX_2016_2024.csv contains2264rows dated2016-01-04
through2024-12-31. Filtered-file SHA256:
7dd005953da660e3a40a407e18c4ada68be577011032726e6730b1b547e8ed64.
Annual row counts2016–24:252,251,251,252,253,252,251,250,252. No duplicate
retained dates or blank/missing-token value cells; numerical validity/positivity
has NOT been checked. Calendar-day gaps have lengths1,2,3,4days. The84absent
Monday–Friday reference dates include exchange holidays and are not certified
missing Cboe observations.

Public manifest data/manifests/cboe_vvix_source_v50.json records source/terms
URLs, retrieval metadata, header, date counts/gaps and SHA, with no observation
values. Its SHA256 is8070aa144490bda17664651d4592cfd5c199116b84b38bde9c50c208c435c815.
Two synthetic date-fence/header/duplicate tests pass. No feature, financial
summary statistic, fit or score was calculated; nothing was purchased. Source
vintage uncertainty, permitted derivative-use scope and conservative future
availability assumptions are unchanged. Acquisition does not authorize058model
implementation or production.
