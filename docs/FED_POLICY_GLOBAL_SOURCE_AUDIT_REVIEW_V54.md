# Fed v54 global source-audit preparation — independent review

26 November 2026. **Approved for a new root-reviewed preparation freeze; no unresolved blocking implementation finding in the reviewed snapshot.** This is not a completed source audit or a global source-readiness decision. No actual independent target extraction, candidate-version ledger, required-midnight join, feature or model was run in this review. Visual verification remains pending. No market cache, reserve file, unrelated research artifact or NQ2025+ data was opened.

Scope: `scripts/audit_fed_source_v54.py`, its synthetic tests and the [global source-audit protocol](FED_POLICY_GLOBAL_SOURCE_AUDIT_V54_PROTOCOL.md). The frozen producers, original failures, PDF comparisons, source wrappers and prior scope artifacts were not modified by the reviewer. The builder made root-authorized preparation repairs. The reviewer added the authorized [masked lead-in format evidence](../data/manifests/fed_source_audit_masked_leadins_v54.json) and this review only.

## Findings repaired before real source execution

The initial recognizer accepted a positive-looking decision inside a multi-sentence historical quotation because its quote check reset after the last period. It also accepted a negated actor and a directive authorization nested inside an outer historical quotation. Independent synthetic demonstrations reproduced these cases before the builder changed the code.

The first repair still treated any rendered line as a paragraph start. A new invented line containing `It is false that` immediately before an otherwise permitted positive lead-in was accepted. The final repair keeps the joined primary body, tracks quotation context across sentences, requires an exact predeclared positive prefix, and requires that prefix to begin the semantic body or follow a genuine unquoted sentence terminator. Numeric dots and explicit abbreviations are not treated as certified terminators. Prior continuous negative/historical context is rejected. PDF release headers and the verified technical title are removed from the semantic body only after positive identity checks. Unknown contexts fail conservatively; these finite guards are not a universal natural-language or visual-layout certificate.

Root separately identified and authorized fixes for future version metadata being inspected before availability filtering, silent nanosecond truncation, and incomplete PDF header/title identity. The fixed code filters future versions before touching their announcement metadata or payload; rejects nonzero fractional time digits before `datetime` can truncate them; checks a timestamp object's nanoseconds; and enforces the first PDF header locators and unique October title/no-separate-implementation boundary.

Exact URL-set and cardinality checks now require all 75 distinct HTML sources, both PDFs, producer records and notice records, with exactly 77 expected version identities. Required cutoffs normalize to NY before uniqueness checks and must form 2065 distinct session/instant keys, including 514 training and 1551 evaluation dates. Counts alone are not treated as source identity proof.

## Authorized format inspection, without rate extraction

The reviewer inspected only the lead-in portion of already captured primary paragraphs, stopping at the operative action or authorization. Numeric target suffixes were not included, and preceding non-target digits were masked before output. No producer or independent numerical parser, Fraction conversion or actual target comparison was called.

All 75 captured HTML sources have one such anchor: 73 operative decisions and two authorizations, yielding 21 distinct complete prefix forms. The two authorization paragraphs begin with the positive connection-to-plans lead-in, for the October 2019 technical statement and March 2020 announcement. The metadata evidence preserves dates, URLs and original locators and is hash-bound in the prepared auditor. Synthetic fixtures exercise every predeclared prefix with invented target pairs.

A second format-only inspection classified the immediately preceding rendered row: 74 anchors follow a row ending in a period; the March 2020 emergency decision is the first body row after the release header. Both PDF target/authorization prefixes follow closed assessment sentences in the observed format. This guided boundary guards before numerical use; it is not an assertion that every rendered row is a paragraph, nor proof of a target value or historical vintage.

## Independent field identity and PDF sections

The auditor imports no producer parser, resolver, token helper, PolicyEvent class or feature builder. Exact rational arithmetic uses standard-library Fraction independently; sharing mathematics is disclosed. Synthetic text fixtures may be shared, but the producer's parsing functions are not called.

HTML identity requires the official observed URL, a matching printed release date, the correct primary title, a release clock consistent with NY daylight time, complete rendered line coverage and a footer. The operative route is confined before Voting. A separately recognized directive needs explicit top-level Committee authorization and an immediately attached complete quote; its federal-funds target clause must be unique. Dissent/preferred ranges do not supply an operative target. Eligible routes must agree on both exact bounds. Whitespace between intact tokens may normalize; corrupted digits, letters or fraction components are not repaired.

The January PDF's primary section is positively separated from its implementation appendix: the main statement is on pages 0–1, the implementation heading starts on page 2, and the latter cannot supply fallback values. The October packet is a named primary technical statement with its own directive. Header dates, clocks, first-header locators, complete page spans and title identity are checked before prose is admitted. A filename suffix or the word “Implementation” does not determine every section's source role.

The planned real audit requires every independent HTML pair to equal both frozen producer bounds; both independently read primary PDF pairs must equal the producer PDF results and their corresponding independently read HTML pairs. This review did not execute those comparisons. Root's earlier frozen producer comparison is a separate artifact, not an independent result produced by this preparation review.

## Versions, availability, change age and seed

The plain candidate graph is 73 ordinary dated HTML initials, two dated primary PDF initials, and two later HTML-update candidates: 77 versions for 75 announcement identities. The unexplained January 2018 and October 2019 HTML update dates stay distinct from their original release dates. Current HTML is not backdated across those notices. The PDF route is positive dated primary content under the explicit documentary assumption, not an explanation of what the HTML updates changed.

Every version on civil NY date D is admissible at the next civil NY midnight, including weekends and DST. Directive effective dates remain separate from announcement knowledge. Version selection occurs within each announcement before announcement chronology is processed. Future and superseded callbacks are not read; an eligible unknown pair aborts instead of substituting an older good one. A later correction to an older announcement cannot replace a newer active announcement.

Both-bound tuple equality determines actual changes: unchanged confirmations preserve age, and a change to either bound counts. Age is civil-calendar days from the original announcement/change date, not from a correction or an effective date. Initial prior-change age remains unknown until an observed unequal consecutive pair establishes a seed. The first required join must select the December 2016 announcement and its observed December change seed from independently read consecutive pairs.

The audit also retains the latest evidence date among all selected historical versions read to derive age. An older-announcement correction can alter the inferred age anchor while leaving the active pair unchanged; its later evidence availability must remain visible. Synthetic tests exercise this distinction and reject unknown initial seeds or eligible targets.

## Input bindings, scope and global failure policy

Before source decoding, preflight requires a full new freeze SHA and exact script/test/protocol bytes, then verifies pinned inventories, source artifacts, format/scope/correction manifests and required-midnight metadata. Wrapper and decoded-string hashes remain separate. The 2065-key graph is bound to the original v8 SHA but is read only as metadata; no v8 market cache or CPI numerical fields are needed.

All 75 captured notice inventories must reconcile by source hashes and locators, and each Last Update date must match its declared version classification. The source audit preserves the bounded ancillary reconciliation: 38 requested observations, ten supplemental early observations, distinct scope bodies/searches/minutes excerpt and the 18 uncaptured SEP href/body limitations. Positive official projection roles do not create target decisions. Minutes attendance and supervisory-dataset corrections remain different artifacts from target statements.

These checks do not infer correction absence from missing keywords, matching counts or matching current documents. The linked positive classifications and their applicability still require final review. The historical-dated-primary-content assumption remains explicitly conditional: no immutable publisher bytes, historical receipts, intraday order, exhaustive errata catalogue or absence of unlisted PDF/HTML edits is certified. R0 visual status is not relabeled as passed by text agreement.

An upstream source, scope or version error blocks **all joins**, with `joins_attempted=0` and preserved errors. The audit does not continue using only surviving versions. With a clean upstream candidate, every canonical required key must be attempted and reconstructed exactly once; individual unresolved joins remain recorded and block the whole case. This is global failure, not a bad-day mask or partial-year fit.

The script always writes `readiness=False` and `global_audit_passed=False`, even if all comparisons and joins succeed. A successful process exit or matching counts cannot authorize features. New root authorization after the preparation freeze, actual execution, review of every error/identity/version/seed/join, and a separate source-gate decision remain necessary.

## Independent synthetic verification

Reviewer command:

```powershell
rtk proxy python -m pytest -q tests/test_audit_fed_source_v54.py tests/test_fed_policy_pdf_v54.py tests/test_fed_policy_v54.py tests/test_fed_policy_v54r1.py --basetemp D:/Projets/nq_globex_extreme_lab/tmp/pytest_fed_source_final_peer_review
```

Result: **196 passed in 2.03 seconds**, exit 0, including 78 independent source-audit cases. All target parsing in that command uses invented fixtures. Coverage includes all 21 genuine prefix forms with invented pairs, operative/directive and dissent identity, quote/multiline-negative/historical traps in HTML/PDF, decimal/abbreviation boundaries, header/page/clock corruption, exact source sets, canonical graph uniqueness/split, future/superseded poison, unchanged age, older corrections, unknown evidence, DST/weekends, nanoseconds and final-reserve fences. No actual candidate-ledger entry point was invoked.

Reviewed SHA256:

| File | SHA256 |
|---|---|
| scripts/audit_fed_source_v54.py | 96b55e6671ac2bf08f17600c336084439521af74bb2637b2f1ef370e2b029bbd |
| tests/test_audit_fed_source_v54.py | 4ca9bd5c867270b13de388763c09d833fa5048f26574b5acf46566622db52d78 |
| docs/FED_POLICY_GLOBAL_SOURCE_AUDIT_V54_PROTOCOL.md | 0ff4838402b46293dca6185f2825906c6ed4ddc590fed2fd2afe48b28f54a3a5 |
| data/manifests/fed_source_audit_masked_leadins_v54.json | ec65f366938924ae7ccebdb149bec197e8da10a99b54861e6220e5429f683592 |

Approval is limited to this prepared, bounded independent audit implementation. Actual positive source/version proof for all 2065 required midnights, visual status and final source admission remain pending. No predictive result, source-availability feature or production conclusion follows.
