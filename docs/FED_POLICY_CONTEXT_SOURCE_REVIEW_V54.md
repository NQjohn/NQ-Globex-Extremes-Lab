# Fed policy context v54: novelty and source feasibility review

Review only, 26 November 2026. No implementation, numeric-rate extraction, feature cache, model, score, or event-count claim. The 30% research objective remains unmet. This document proposes a future bounded experiment subject to root approval and a separate source protocol freeze.

## Novelty within the repository

A targeted case-insensitive search of `src`, `configs`, `docs`, and `research` for FOMC, Fed funds, federal funds, target range, and policy rate found calendar flags, not an explicit target-range upper level or age since its last actual change. This is a bounded definition review, not proof against every possible equivalent encoding. In `src/features/market_math.py` lines 189–197, `macro_FOMC` tests the snapshot calendar date against announced decision dates; `macro_fomc_known` records schedule knowledge. `docs/MARKET_MATH_V8_PROTOCOL.md` explicitly excludes unpredictable emergency meetings and distinguishes announced schedules from realized revisions. Existing feature-group files repeat these flags. No duplicate of the proposed three-field definition was identified.

The candidate adds policy state, rather than another scheduled-meeting indicator. It remains correlated with calendar/regime/time and does not establish causal effects or independent information relative to every possible model. A positive result is not presumed.

## Bounded candidate definition

Exactly three fields are proposed: availability, latest-known announced federal-funds target-range upper bound in percentage points, and NY civil-calendar age since the last actual target-range change. Rate and age enter jointly under one values control. There is no realized effective federal funds rate, yield, surprise estimate, balance-sheet variable, forecast, or additional rate-change indicator.

For an actual announcement on NY date D, conservative feature availability is NY civil midnight at D+1, including weekends and holidays. This measures known announced policy, not an assertion that implementation occurred at midnight. At cutoff t select only announcements whose conservative availability is ≤t. Age is the difference between NY civil dates of t and the most recent qualifying actual-change announcement. Thus the first admitted midnight after a change has age one day; age does not mean elapsed market sessions or time since implementation. Unchanged confirmations retain the prior change date and never reset age. Retain all unchanged-meeting records as audit metadata. A future protocol must freeze this convention explicitly before extraction; no alternate age convention or lag search follows outcomes.

Initial training beginning 3 January 2017 requires the latest known December 2016 target decision and its actual change date. Missing or ambiguous seed, announcement, target scope, chronology, correction vintage, or coverage stops the candidate before forecasts; do not drop days or invent a zero rate/age. Preserve ALL 1,551 validation sessions and original eligibility. Planned comparison is the original EXP022 matched baseline/blank/quality/values ×W1/W2, eight evaluations with fixed original predictor and caps. Missing forecasts count as failures. No threshold/window/lag/source-policy grid, no final-test access, and no performance claim is authorized here.

## Official primary metadata checked

These URLs were discovered through official-domain search metadata before any intentional release-body fetch. No release bodies were opened in this review and no rates were extracted, serialized, or converted into events. Search snippets included body text incidentally; they are discovery evidence, not a captured source ledger.

| Purpose | Official dated source | Verified metadata / implication |
|---|---|---|
| Seed | [14 December 2016 statement](https://www.federalreserve.gov/newsevents/pressreleases/monetary20161214a.htm) | Dated statement; release 2 p.m. EST. Earliest proposed admission 15 December NY midnight. |
| Seed implementation | [14 December 2016 note](https://www.federalreserve.gov/newsevents/pressreleases/20161214a1.htm) | Note identifies implementation effective 15 December. Legacy URL lacks the modern `monetary` prefix: discover links, never synthesize URLs. |
| Unchanged example | [1 February 2017 statement](https://www.federalreserve.gov/newsevents/pressreleases/monetary20170201a.htm) | Explicit unchanged decision; keep record without resetting last-change age. |
| Emergency | [3 March 2020 statement](https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm) | Actual announcement 3 March at 10 a.m. EST; admit 4 March NY midnight, not the earlier private conference-call date. |
| Emergency implementation | [3 March 2020 note](https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a1.htm) | Implementation effective 4 March; record separately from announcement. |
| Emergency Sunday | [15 March 2020 statement](https://www.federalreserve.gov/newsevents/pressreleases/monetary20200315a.htm) | Actual announcement Sunday 15 March at 5 p.m. EDT; admit 16 March NY midnight. No business-day delay. |
| Sunday implementation | [15 March 2020 note](https://www.federalreserve.gov/newsevents/pressreleases/monetary20200315a1.htm) | Implementation effective 16 March. |
| Later unchanged example | [31 January 2024 statement](https://www.federalreserve.gov/newsevents/pressreleases/monetary20240131a.htm) | Explicit unchanged decision; confirms the source family spans the requested horizon, not complete coverage. |

The [historical-materials overview](https://www.federalreserve.gov/monetarypolicy/fomc_historical.htm) explains that statements follow meetings including unchanged decisions; minutes appear later and cannot be backdated to the meeting. The [meeting calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) and historical-year indexes are discovery routes, not substitutes for actual statement release metadata. Annual press-release indexes should cross-check unscheduled announcements. Full 2016–2024 inventory, unchanged-meeting coverage, emergency completeness, and announcement/implementation reconciliation remain undone; no invented expected event count is supplied.

## PIT, corrections, licensing, and remaining gates

Official dated statements provide positive policy-announcement content once separately frozen and extracted. A current FRED series alone cannot establish original publication content or receipt. Current Fed target-history tables also commonly use effective dates; they are corroboration only and must never silently replace announcement dates. A broad discovery query incidentally returned a current-history snippet containing post-2024 rows; none were parsed or retained as target data. Future discovery should use year-scoped indexes and reject release dates outside 2016–2024 before any body fetch. No NQ prices were read.

Crucially, the official implementation-note text says the information may be updated as appropriate. A historical-looking URL and Last Update label do not prove byte immutability, completeness, or original receipt. Before extraction, freeze a protocol covering exact captures, tool-string versus publisher-byte hashes, statement/implementation reconciliation, corrections/reissues and linked notices, complete annual inventory, unchanged decisions, and every required midnight join. Late corrections relating to the allowed horizon must be audited without importing later target series. Do not assume an exhaustive Fed errata catalogue exists: establish correction-search coverage and record gaps explicitly. No original-time receipt evidence or historical-byte identity is claimed.

If retrospective official dated content is accepted, classify the evidence explicitly as a conditional R1 historical-dated-content assumption. Root must decide this before numerical extraction and enforce a global proof gate bound to exact sources, inventory, parser, joins, and input hashes. Ambiguous or incomplete proof blocks the entire candidate; it is not repaired by per-day exclusions or a missingness mask. Current status is source-feasible in principle, PIT readiness false.

The Board's [copyright disclaimer](https://www.federalreserve.gov/disclaimer.htm) states its information is generally public domain unless otherwise indicated and requests citation; third-party materials may retain separate rights. Use Board-authored statements and implementation notes, preserve attribution and exceptions, and do not infer licensing permission for unrelated graphics or proprietary market data. The disclaimer also declines warranties of accuracy and completeness; official provenance does not replace source QA.

Next permissible step after root review is a metadata-first bounded source protocol and URL inventory, not numerical extraction. A separate protocol/source freeze must precede rates, and an independently verified ledger must precede features or models.
