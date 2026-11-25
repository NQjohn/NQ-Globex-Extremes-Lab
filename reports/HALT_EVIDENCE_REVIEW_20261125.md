# Residual halt evidence review — 25 November 2026

Metadata-only follow-up for the 23 unknown validation targets. No source flag,
target admission, forecast, width, model or cohort changed. All 23 remain
failures in the primary 1,551-session denominator. No new predictive performance
was calculated and no 2025+ NQ price was read. The two protected December 2024
boundary cases were not investigated through the final-test data.

The companion manifest is `data/manifests/halt_evidence_review_20261125.json`.
Its unique reporting categories use this explicit priority: protected boundary,
vendor-degraded-date embargo, March 2020 unresolved limit/halt/capture case,
then possible February 2019 exchange incident. Counts are respectively
2, 12, 8 and 1, totaling 23. These are evidence-review labels only and do not
replace the source's quality decisions or assert a proven incident cause.

## What the existing local metadata establishes

The eight unresolved March dates contain 182 absent five-minute slots. Of these,
175 start before 09:30 New York time, including the previous evening, and seven
start at or after 09:30. Fifty-five slots have activity in another outright
contract in the same supplier's cache. That activity is neither an independent
feed nor proof of capture integrity for the selected contract.

The seven later slots are temporally compatible with the cash MWCB intervals
documented below. This does not prove the precise NQ halt/reopening times or
complete capture of the rest of each session. The 175 earlier slots cannot be
explained merely by the daytime cash halts. A limit condition with no trades,
a product-specific halt and capture loss remain distinct possibilities.

## Primary documents inspected on 25 November 2026

- [SEC/NYSE release 34-88413, dated 18 March 2020](https://www.sec.gov/files/rules/sro/nyse/2020/34-88413.pdf),
  page 5: cash-market Level 1 MWCB triggers on 9 March at 09:34:13 ET,
  12 March at 09:35:44 ET, and 16 March at 09:30:01 ET. The document
  describes fifteen-minute cash halts, not a selected-contract capture ledger.
  For the 9 and 12 March window comparison, 09:49:13 and 09:50:44 are
  conservatively represented as trigger plus fifteen minutes, an earliest
  rule-based cash reopening bound rather than an observed first resumed trade.
  The SEC text also explicitly describes these times as when reopening was to
  begin; it does not establish the first resumed NQ transaction.
- [NYSE SR-NYSE-2021-40, dated 2 July 2021](https://www.nyse.com/publicdocs/nyse/markets/nyse/rule-filings/filings/2021/SR-NYSE-2021-40.pdf),
  pages 8 and 10–11: the fourth cash event occurred on 18 March 2020 at
  12:56:17 ET, with reopening beginning at 13:11:17 ET. Its event review
  reports that CME manually halted affected symbols about one minute after
  each breach, with trading occurring in the intervening interval. Cash halt
  instants must therefore not be copied as exact NQ status timestamps.
- [CME SER-8661, dated 25 September 2020](https://www.cmegroup.com/notices/ser/2020/09/SER-8661.pdf):
  effective trade date 12 October 2020, overnight limits changed from 5% to
  7%, with a 3.5% dynamic variant, and applicable regulatory-halt resumption
  changed from fifteen-minute cash coordination to ten minutes. Those later
  rules must not be imposed retrospectively on the March gaps.
- [CME SER-8567, dated 19 March 2020](https://www.cmegroup.com/notices/ser/2020/03/SER-8566/SER-8567.pdf):
  effective trade date 3 April 2020, a rule amendment changed reopening after
  a 20% market halt. Chapter 359, E-mini Nasdaq-100 futures, is included.
  A rule amendment is not evidence that such an event occurred on a given date.

Web extraction was used; these documents were not downloaded for this review.
Their byte hashes remain unknown. Only local metadata files actually read are
hashed in the manifest. A modern educational page with an old displayed date
is not used as a certificate of its historical rule text.

No exact primary NQ incident record was established here for the February 2019
gap. It remains an unresolved possible exchange incident. The inspected source
manifest identifies OHLCV1s data; this bounded inspection did not establish an
available contract-level SecurityStatus ledger or supplier correction certificate.
That is not a claim that no such evidence exists elsewhere.

## Required evidence before reconsidering quality

Reconcile contract-specific exchange-status messages, trade-event and receive
timestamps, capture identifiers and supplier integrity/correction evidence for
the complete affected session. Document absence of transactions separately from
absence of capture. Any future admission requires a separate versioned protocol,
without using forecast success to choose which dates to admit. No interpolation,
synthetic trade, contract substitution or holiday-grid change follows from this
review. The final test remains closed.
