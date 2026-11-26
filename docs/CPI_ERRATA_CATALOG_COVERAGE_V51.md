# BLS CPI errata catalogue coverage — v51

26 November 2026. Metadata-only audit of the current public [BLS errata catalogue](https://www.bls.gov/errata/home.htm) and its [2009–2019 archive](https://www.bls.gov/errata/archive.htm). This closes the rendered-listing coverage gap. It does **not** close the global point-in-time source gate.

The audit retained 18 exact public webtool result strings in ignored private storage, `data/raw/public_bls_v51/errata_catalogue/`. Each envelope retains the actual request and untouched decoded result string. The public manifest is `data/manifests/cpi_errata_catalog_coverage_v51.json`. It records separate SHA256 hashes for wrapper-file bytes and decoded-string UTF-8, never publisher HTML bytes. Per-request historical receipt times were not recorded; envelope persistence times are explicitly labeled.

| Page | Reported lines | Observed union | Missing lines | Conflicting overlaps | Catalogue rows |
|---|---:|---|---:|---:|---:|
| Current home | 682 | L0–L681 | 0 | 0 | 222 |
| 2009–2019 archive | 1,127 | L0–L1126 | 0 | 0 | 380 |

Returned ranges were measured from actual `L<number>:` locators, not assumed from requested offsets. Every page's reported total was consistent across its captures. The archive's official error IDs cover 1 through 380 without missing or duplicate IDs. Current-page rows expose no official error IDs, so their `home-L<number>` identifiers are explicitly local locators. The current table runs from its first row at L162 through content L646; its last row starts at L642. Archive rows begin at L176; its last row starts at L1091 and ends at L1092. Both complete pages, including navigation and footers, were retained.

Every dated row and continuation was scanned for the Consumer Price Index name, CPI, CPI-U, CPI-W, and chained CPI references, including regional and cross-programme mentions. The 602 rows contain 99 CPI-reference entries: 86 with CPI in the programme field and 13 cross-programme references. There are 50 on the current page and 49 in the archive. Resource titles, programme, posting dates, explicit correction/reissue dates, official IDs where present, and source line ranges are recorded. Numerical rates in titles are omitted; descriptions and numeric CPI payloads are not extracted into this metadata manifest.

Each `note_url` identifies the catalogue page containing the actual erratum note, with its line range. Rendered link IDs and labels are retained separately. Their undisclosed hrefs are **not** guessed: unresolved resource URLs remain null. Explicitly printed URL literals are retained as literals. Complete listing coverage does not imply that every linked resource or separate correction page has been audited.

Posting dates are not initial release dates. The manifest does not join catalogue dates to a release calendar or certify any row as an eligible 2016–2024 release. Historical entries remain visible for audit, while actual release scope remains an independent question. All 12 CPI entries posted after 2024 are retained rather than dropped on posting date. In particular, current-page L226, posted 15 May 2026, explicitly corrects CPI-W relative importance for dairy products covering 2020 through 2025. It is a late historical-scope lead, not evidence about the selected national headline CPI-U target. Unspecified scopes remain unknown.

The archive's CPI-reference entries posted during 2016–2019 include official IDs 367, 364, 359, 358, 355, 353, 339, 320, 318, 311, 303, 302, 301, 300, 292, 286, and 282. This list includes cross-programme references, not seventeen certified national headline corrections. It has been relayed to the independent errata review.

Under `docs/CPI_HEADLINE_PIT_SOURCE_CONTRACT_V51.md`, the complete applicable catalogue and release notices are necessary baseline evidence. They do not establish absence of unlisted corrections, immutable original bytes, terminal-day target text, or all intervening midnight versions. The declared historical-dated-content assumption and positive evidence for every required version still need independent review. Any unknown required release/version blocks the **whole candidate**; there is no retrospective day quarantine or deletion.

Validation checked all 18 wrapper/string hashes, the exact observed unions and overlaps, archive ID continuity, row counts, and ignored private storage. No headline parsing, daily features, availability masks, model fits, scores, or NQ prices were used. Readiness remains **false / PENDING**. No frozen model, parser, protocol, source contract, or other errata-review artifact was changed.
