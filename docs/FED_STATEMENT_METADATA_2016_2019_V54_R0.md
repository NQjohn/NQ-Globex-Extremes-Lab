# Fed statement metadata 2016–2019 v54

Metadata-only collection after source-contract freeze `f31cda54be118d7951d6c02f11a212c242f94af8`. Inventory: `data/manifests/fed_statement_url_inventory_2016_2019_v54.json`. Conditional PIT readiness and global audit remain false. No statement or implementation body was fetched, no rate extracted, and no numerical feature/model/score or NQ data was read.

The four official historical-year indexes and four official full-year press-release indexes were captured through the public web tool. Full-year press indexes include the Monetary Policy category; the attempted separate 2016 monetary-category URL was inaccessible, so the complete all-category annual index was used. Actual rendered-line unions cover every reported line, with overlapping captures reconciled and zero line gaps:

| Year | Historical reported lines | Annual press reported lines | Main historical Statement observations |
|---|---:|---:|---:|
| 2016 | 218 | 1235 | 8 |
| 2017 | 220 | 1321 | 8 |
| 2018 | 220 | 1302 | 8 |
| 2019 | 250 | 1193 | 9 |

These are observed counts, not assumed expected counts. The 33 main statement observations reconcile with 32 annual entries titled Federal Reserve issues FOMC statement plus the 11 October 2019 implementation statement. The historical index identifies a private unscheduled meeting on 4 October and explicitly says its statement was released 11 October; only the actual public release date belongs to availability. Its target scope remains unknown. Same-date ancillary statements remain distinct source records and do not receive inferred ordering from URL suffixes.

Thirty main dates have an HTML statement URL discovered in official-domain search metadata. Three have only an observed official PDF statement URL: 1 February 2017, 1 November 2017, and 1 August 2018. Their canonical HTML destinations remain unresolved; no guessed URL was promoted to confirmed status. Query parameters returned by search are preserved as observed URL variants. Rendered index link IDs are retained, but the web response does not expose their destination hrefs. Thus destination identity is independently corroborated by search rather than falsely represented as an extracted index href.

Five additional actual URL metadata records include the 27 January 2016 and 31 January 2018 longer-run-goals reaffirmations, 14 June 2017 normalization addendum, 30 January 2019 implementation/balance-sheet statement, and 20 March 2019 normalization-plan PDF. Other longer-run-goals/normalization index entries remain retained as scope candidates with unresolved destinations. These are not assumed target changes or excluded from the candidate ledger without future positive official scope review. Complete ancillary scope and exact href reconciliation remain gaps.

Historical-index notices concern January/December 2016 Tealbook/presentation formatting reposts and November/December 2018 Tealbook corrections. The annual 2016 index records an error during release of June FOMC minutes; annual stress-test correction notices are also retained as metadata. Such notices are not automatically policy-statement corrections. No comprehensive correction/reissue-history proof has been established. A current page's Last Update label does not certify original statement bytes or original receipt. Implementation notes remain mutable metadata corroboration under the contract, never numerical fallback.

Private ignored captures under `data/raw/public_fed_v54/inventory_2016_2019/` preserve exact received tool strings in JSON envelopes. The manifest distinguishes SHA256 of UTF-8 tool result strings from raw wrapper-file SHA256. Neither is a publisher HTML-byte hash. Search snippets may incidentally contain body text; no rate grammar, numerical payload, or target-change classification was applied. Only allowed-year date/title/URL metadata was extracted.

Default CLI access to the official historical index failed DNS. An authorized normal-network retry returned HTTP403 and stopped; no authentication, WAF, user-agent, proxy, or alternate-host bypass was attempted. Public web index/search access supplied the retained metadata. Dedicated annual `YYYY-press-fomc.htm` indexes also returned inaccessible tool responses for all four early years; these failed exact responses are retained, with zero claimed line coverage for those URLs. The complete all-category annual indexes supply the actual cross-check. These technical failures are preserved in the manifest. No historical HTML bytes or headers are invented.

Before target extraction: resolve remaining URL/scope gaps, complete correction metadata and full announcement inventory reconciliation, freeze a numerical parser/protocol, and prove the December 2016 actual-change seed from dated primary statement content. Before features: independently verify version chronology and every required midnight under the globally bound contract. Missing proof blocks the entire candidate; no day deletion, availability feature workaround, or older-good substitution is authorized.
