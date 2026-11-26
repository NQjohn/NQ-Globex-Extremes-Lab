# CPI headline extraction protocol — v51r3 population boundary revision

26 November 2026. Synthetic-only preparation; do not reparse any actual capture until a new root freeze. This is one source-layout correction to the frozen v51r2 module. All older parsers, protocols, source captures and extraction results remain immutable. The previous real outcome remains 106 parsed and 2 failed out of 108, with source readiness False.

The two recorded failures are releases October 13 and November 15, 2017, both “Ambiguous annual NSA corroboration clauses”. Masked source review found the national CPI-U NSA narrative and the subsequent CPI-W narrative rendered without an intervening blank. October: NSA heading L310, CPI-U L312–314, CPI-W starts L315, first blank L319. November: heading L307, CPI-U L309–311, CPI-W starts L312, first blank L316. The opening target is at L183–185 in both. Therefore the old blank-only corroboration paragraph included two distinct population annual clauses. No numerical disagreement was diagnosed or inferred; no previously failed rate was parsed during this revision preparation. Both required releases remain recorded blockers rather than silently skipped observations.

## Minimal change

Determine the national CPI-U corroboration region BEFORE its existing exact grammar/count/equality checks. It ends at the earliest blank paragraph delimiter OR the next complete explicit population identity:

- The Consumer Price Index for Urban Wage Earners and Clerical Workers (CPI-W)
- The Chained Consumer Price Index for All Urban Consumers (C-CPI-U)

Whitespace may wrap between words. Require the complete identity including the acronym; a corrupted letter/acronym, partial generic Consumer Price Index prefix, core label or arbitrary prose is not an allowed delimiter. Preserve raw strings and locators; do not decode or repair semantic characters. No rate from CPI-W or C-CPI-U is parsed, compared, substituted or used as evidence for national CPI-U. A different or nonnumeric following-population token cannot affect the selected national rate when its boundary is explicit.

Apply the SAME frozen v51r2 national CPI-U annual NSA grammar, one-annual-clause count and exact signed Decimal equality to the newly bounded region. The separate full-subsection duplicate-CPI-U guard is retained up to the explicit next-population boundary, so a second national CPI-U paragraph before that boundary still rejects even if a blank intervenes. Unknown or corrupted boundaries leave the text untrimmed and therefore cannot suppress an annual ambiguity. Existing core/SA rejection, absence/mismatch/negative-zero rejection and no missing-opening fallback remain unchanged.

This changes no economic target, percentage representation, URL/date budget, title identity, header/contact rules, source/hash semantics, correction notice handling, availability, age or version policy. parser_revision becomes v51r3; all other output fields persist. Raw source hashes/locators remain intact. ReleaseEvent, admissible_at and resolve_headline are imported from the immutable original module and are tested by object identity. Every parse still returns readiness False and null historical version dates. The global complete-errata and positive ALL-required-midnight evidence gate remains pending.

## Synthetic validation and next authorization

Validation: rtk python -m pytest tests/test_cpi_headline_v51r3.py tests/test_cpi_headline_v51r2.py tests/test_cpi_headline_v51r1.py tests/test_cpi_headline_v51.py tests/test_cpi_release_metadata_v51.py -q — 324 passed. New cases use invented numbers only. Tests distinguish shared-blank CPI-W/C-CPI-U from the correct CPI-U token, include different and nonnumeric following-population tokens, wrapped explicit identities, true duplicated national paragraphs and annual clauses, corrupted population boundaries, core/SA/mismatch/corrupted-token rejection, original blank precedence, imported causal identity, and semantic parity excluding parser_revision for 98 invented clean fixtures plus prior positive layout/glyph cases. Existing synthetic suites remain passing.

No actual-success parity assertion is made for this preparation. After a new root freeze and explicit authorization, a separately versioned offline reparse may compare all previous 106 successes and retry the two recorded failures without mutating any prior artifact. Any new failure remains recorded; parsing all source records would still not prove historical PIT readiness or authorize features, masks, fitting or scoring. No real capture was fetched or reparsed for v51r3 preparation, and no model or NQ prices were accessed.

