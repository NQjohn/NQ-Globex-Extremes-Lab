# Calendar evidence review — 25 November 2026

Read-only review of the existing NQ 2017–2024 calendar and residual-quality
ledgers. No prices at or after 2025 were read. No calendar flag, session cohort,
target admission, model, width or forecast was changed. The validation cohort
remains 1,551 sessions. No new predictive score was calculated.

The companion manifest is
`data/manifests/calendar_exception_evidence_20261125.json`. It preserves the
current metadata for 92 exceptions: 70 open early-close dates and 22 scheduled
closed dates. Validation 2019–2024 contains 53 and 15 respectively. Each open
exception retains its existing `verified=false` segments. The closed-date CSV
does not have a verified column: the manifest records that absence explicitly,
separately from the generator's existing `verified=false` closed-date policy.
It does not manufacture a CSV certification flag.

Exact historical NQ Globex evidence for each exceptional schedule remains
missing from this bounded review. Calendar-library rules, observed prints,
clearing cycles and a modern trading-hours page do not substitute for a dated,
product-specific historical trading schedule. No exception was promoted to
verified. No previously true regular-session flag was changed.

## Official sources inspected on 25 November 2026

- [CME 21-244R, filed 11 June 2021](https://www.cmegroup.com/market-regulation/rule-filings/2021/6/21-244R_2.pdf):
  page 2 gives elimination of the 15:15–15:30 CT halt effective trade date
  28 June 2021; page 4 explicitly lists E-mini NASDAQ 100 futures, code NQ.
  This corroborates the existing regular-session pause transition, separately
  from holiday-exception certification.
- [CME Globex notice](https://www.cmegroup.com/notices/electronic-trading/2021/06/20210614.html):
  the page heading/URL refers to 14 June while its Notice Date field reads
  17 June 2021. Its pause-elimination section states the 28 June trade date
  and regular 17:00–16:00 CT hours. Preserve these distinct date identities.
- [CME Good Friday 2024 clearing advisory](https://www.cmegroup.com/tools-information/holiday-calendar/files/2024-good-friday-advisory.pdf)
  and [Christmas 2024 clearing advisory](https://www.cmegroup.com/tools-information/holiday-calendar/files/2024-christmas-advisory.pdf):
  both describe clearing processing and refer readers to trading-hours pages.
  Neither by itself establishes the exact NQ Globex open/close bounds.
- [CME trading-hours page](https://www.cmegroup.com/trading-hours.html):
  the page consulted mainly presents 2026 schedules, with notice that holiday
  schedules may change. It does not retrospectively certify 2017–2024.

These remote documents were inspected through web extraction, not downloaded
or stored locally for this review. Their byte hashes are unknown and are not
invented. The manifest hashes only local files actually read.

## Separate residual target-quality issue

The current bounded v3 ledger has 23 unknown validation targets, all marked
regular sessions, with zero overlap with the early-close dates. Twelve have a
vendor-degraded-date embargo and twelve have missing slots; those categories
overlap. Two missing-slot sessions are the 30–31 December 2024 boundary cases
left incomplete to protect the final test. These are metadata counts, not an
analysis of 2025+ prices or a claim that absent prints imply vendor loss.

Consequently, certifying holiday schedules alone would not directly repair
these 23 targets. Historical market-status records or capture-integrity and
correction certificates would be needed for the separate quality questions.
All unknown targets remain penalized in the existing global denominator.

## Next evidence step

For each of the 92 exceptions, obtain a dated GCC/CME schedule identifying NQ
or its applicable equity-index product group, CT and NY bounds, opening and
maintenance intervals, civil forecast date versus CME trade date, publication
date and exact document identity. Record document bytes and their SHA256 only
when actually acquired. Review discrepancies without predictive scores; any
future calendar or target admission change needs a separate versioned protocol.
The existing calendar is still a research calendar with partial holiday
certification. No production activation is justified by this evidence review.
