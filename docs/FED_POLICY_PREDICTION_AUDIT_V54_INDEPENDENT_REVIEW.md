# EXP061 predictive-auditor independent preparation review

26 November2026. Scope: `scripts/audit_fed_policy_predictions_v54.py`, synthetic tests, protocol, and comparison with the unchanged historical runner and new support transport interfaces. No real parent/feature cache, journal or sidecar payload was read; no forest fit or market score was executed. All reproductions used invented fixtures and the original Scott renderer on fixed synthetic donors.

## Findings and disposition

The initial27-test snapshot passed its suite, but independent synthetic reproduction found four false accepts: changing a persisted fed_values/W1 journal cutoff to2030, mode to globex_open, model family to fed_baseline, or optional width_model toW2 still returned audit_passed=True. The auditor reconstructed the right source query but only keyed saved forecasts by session; it did not establish that the persisted row represented that publication/method/cap. The findings were reported before changes.

A second provenance gap concerned old022 references. The public reference manifest was hashed but its selected journal entries were never inspected. The original positive preflight fixture could therefore use an opaque object in place of a meaningful manifest. This was also reported before changes.

Root authorized prefreeze corrections to the NEW auditor, tests and protocol. This reviewer implemented those corrections after coordination with the author; the corrected snapshot therefore still requires the author's separate peer re-review before final freeze. No model, historical runner, sourcePhaseA code/data or old journal was modified.

The corrected auditor checks all inherited persisted source fields except features and explicitly runner-derived fields after ALL reconstruction calls. Copied outcomes and quality flags cannot enter current queries through these checks. It normalizes aware timestamps by instant and verifies method family, feature-set name, ordered groups and optional per-row cap. Cap identity otherwise comes from the fixed canonical journal role/path and the exact expected width/zone geometry. The derived realized extension state is checked only after replay. All four methods and both original reference roles receive these checks.

Old references use the separately hash-bound original v8 parent, not the Fed-enriched snapshot, preserving legitimate differences in source_latest and absent Fed provenance. The public022 manifest must uniquely bind each of the two selected canonical Scott paths and hashes, consistent with final config and audit binding. Additional half_scott entries are explicitly permitted. These checks occur before any journal payload decoding.

## Independent reconstruction assessment

The auditor imports neither the Fed model nor its support transport. Its three-field list and four masks are locally specified: baseline excludes the fields, blank is0/0/0, quality retains availability plus0/0, and values retains the actual fields. Queries explicitly exclude current truth and current quality fields. Every method creates a fresh original MonthlyDistribution, then independently selects the strictly closed last504 eligible historical rows with minimum60. Each selected historical row is checked at its own cutoff. No current HOD/LOD is supplied to samples or the Scott renderer.

The original leaf forest and original Scott renderer are deliberately shared. This is independence of the new masks/integration/replay, not an independent implementation or mathematical certificate for those established primitives. A shared primitive defect can escape if it also affects the controls; this limitation is explicit. The fixed runtime and original-source code bindings reduce accidental environment drift without establishing forensic reproducibility of all hardware arithmetic.

The independent latent signature matches the transport convention: ordered effective columns, source metadata, and contiguous little-endian float64 descriptors for y/w/prob with exact shape/dtype/byte SHA. Sorted compact JSON binds the entire latent object. The auditor reconstructs its own signature and compares every nonmissing publication, with exact publication-set equality per method. Both caps consume the same frozen snapshot payload; no missing publication may silently obtain a support record.

On the intended complete cohort, the CLI requires12408 journal rows,12360 nonmissing forecasts and48 absent forecasts; exact ready/missing matching applies to each method/cap. Every journal has1551 unique evaluation sessions, including six absences, and23 unknown HOD/LOD targets remain failures. Both old controls contribute3102 reference rows, including3090 forecasts. Expected monthly reconstruction count is288. These are audit requirements and known frozen-cohort counts, not results from a real replay in this review.

Zones, caps, ticks, state probabilities, Scott bands, effective support and training/calibration lineage compare exactly. Ordered latent y/w/prob identity is exact via canonical byte hashes. Only uncalibrated rectangle mass uses the separately predeclared absolute1e-12 tolerance. No relative tolerance, rank-only acceptance, zone tolerance or post-result refinement is introduced. EXP062 is neither modified nor rerun.

## Gating and global failure policy

Before payload decoding or fits, final config/binding bytes, full Git freeze, runtime versions, exact artifact roles and all declared hashes must pass. Source and feature approval booleans are literal True; the source evidence grade remains conditional dated-primary-text support. All16 PhaseA source hashes must remain identical. The frozen independent feature-audit preflight checks its source/parent/ledger chain. Source QA, feature audit/private digest, canonical paths and original022 reference declarations remain separately bound.

Actual parent/features/journals are decoded only after this chain; each load checks the same bytes it decodes. All research rows remain pre2025. Post-replay copied-field checks preserve quality/truth provenance rather than feeding it to current prediction. Per-publication errors accumulate; incomplete comparisons, missing support sets, incorrect monthly/nonmissing/unknown counts or any identity/numerical discrepancy make the audit fail globally. Nothing replaces published forecasts, drops a session or creates an older-good fallback. Exclusive report creation preserves prior attempts.

## Synthetic verification and reviewed bytes

Corrected suite: `rtk python -m pytest -q tests/test_audit_fed_policy_predictions_v54.py --basetemp D:/Projets/nq_globex_extreme_lab/tmp/pytest_fed_auditor_identity_regressions` — **74 passed in13.23s**. Tests include all four reproduced false accepts across every method, old-reference identity corruption, equivalent UTC/NY timestamps, legitimate unenriched-parent lineage, selected reference-manifest omissions/duplicates/digest errors with half_scott extras, sidecar integrity, fresh sources/monthly counts, exact masks, all1551 denominator preservation, and positive/negative synthetic preflight wiring. No real source/cache/journal or forest fit was used.

| Reviewed artifact | SHA256 |
| --- | --- |
| scripts/audit_fed_policy_predictions_v54.py | 25e0e106516e9e0efa8485d782a1bf2711155fb76b9280b60d7ef5169b3d70e5 |
| tests/test_audit_fed_policy_predictions_v54.py | e44c53c4b77f892d41a1728ecca4c34041c68187e62161390ab7868f8e1d5688 |
| docs/FED_POLICY_PREDICTION_AUDIT_V54_PROTOCOL.md | 5fa3fcf1bcd78839617d2bfe425022da1c5bf2162367fa96be7eff93ff09ff95 |

No unresolved blocking issue was identified in this corrected bounded snapshot during this review. Separate peer re-review, new final freeze and explicit root authorization remain required before any real replay. A passing future replay would certify only this declared conditional integration/control standard, not historical publisher bytes, visual PDF fidelity, source-edit absence, prospective performance or production readiness. Final NQ2025+ remains closed.
