# Fed PDF text R2: canonical frozen-byte binding only

26 November 2026. This separately versioned orchestration retains the full text-only documentary method and failure policy of frozen `FED_POLICY_PDF_TEXT_R1_EXTRACTION_PROTOCOL.md` at `ac69db92f430008493b760c0844a1dc232bc126f`. R1 script/protocol and its failed attempt remain unchanged. No real numerical parse is authorized before a new root-reviewed commit/push/remote-SHA freeze and explicit call authorization.

Root's first R1 real attempt stopped before decoded-body use on `ValueError: Original PDF/source freeze changed: src/data/fed_policy_pdf_v54.py`. No extraction outputs were created. The exact attempt time was not recorded and is not inferred. The public incident `data/manifests/fed_pdf_text_r1_prebody_eol_incident_v54.json` records the exception, absent output paths, old/new hashes and equality evidence. Root reports zero numerical parser calls. This was an orchestration byte-binding defect that should have been caught before the first freeze, not a source-format or target disagreement.

Metadata inspection established:

| File | Working SHA before restoration | Exact frozen67b Git SHA | CRLF before / Git |
| --- | --- | --- | --- |
| src/data/fed_policy_pdf_v54.py | 391bd588b7f923f87f6e3306229714f37bd6a8ab2baa072bb21c8b274718ea86 | dc6d07dd867e5014c4e1596c89786047868c4d4539c1195b947daff0099164d0 | 117 / 0 |
| docs/FED_POLICY_PDF_EXTRACTION_V54_PROTOCOL.md | 8f0e0a3794689e4ce1549ab94457ea1cebd6a45377cfbaf9f8da13dc0bb8cede | 058e28496f3e58377ae10ace88592ed7f53def101024ea8f0c44400dfbb8e2f4 | 19 / 0 |

For each file, replacing CRLF with LF produced exact equality with its original67b blob; there was no other byte difference. Root authorized restoring both working files to their EXACT original Git blobs. The original helper was already exact (`b44252bf90756875decd6503dbfe24ba2df2e0b8aa1a6ed99994def7b52d502c`) and was not touched. This restores already frozen code/prose; it does not change grammar, evidence meaning or any original Git version. No captured body or probe is modified or normalized.

NEW `scripts/extract_fed_pdf_text_r2_v54.py` differs from R1 only in the canonical PDF-module SHA and its own protocol/script/test/output/schema names. The new SHA is `dc6d07dd867e5014c4e1596c89786047868c4d4539c1195b947daff0099164d0`. Preflight still requires exact hashes and exact Git bytes, including R0 source/protocol bytes. It does NOT accept EOL-normalized equality at execution time or relax any source-body guard. A synthetic source-difference test enforces this narrow orchestration revision.

NEW exclusively created outputs are `data/processed/fed_pdf_text_r2_candidates_v54.json` and `data/manifests/fed_pdf_text_r2_extraction_v54.json`. Existing R1 output names are not reused. The new full40hex `--freeze` must bind this addendum, R2 script/tests and method review. The unchanged source manifest, PDF wrappers/decoded hashes, complete75 HTML artifacts and exact BOTH-bound Fraction comparison remain pinned exactly as in R1. Any failure is preserved; no old-PDF fallback, body repair or implicit rerun is permitted.

Visual verification and independent field identity remain PENDING; readiness and global audit remain False regardless of numerical agreement. No layout, publisher-byte, receipt, edit-absence or unexplained-update certificate is implied. PDF release day, later HTML update day and directive effective day remain separate. No PolicyEvent, required-midnight ledger, features, NQ access, fits or scores are authorized by this EOL correction.
