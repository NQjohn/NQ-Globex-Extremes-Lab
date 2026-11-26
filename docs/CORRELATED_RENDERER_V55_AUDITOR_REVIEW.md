# V55 correlated-renderer auditor — independent synthetic review

26 November 2026. **Outcome: approved for the final pre-market implementation freeze, with no unresolved blocking finding in the reviewed snapshot.** This is not a historical audit pass, permission to read the final reserve, numerical certification or performance result. No actual market cache, journal, labels, fitted forest or scores were read or generated during this review. Only this review document was written by the reviewer; the builder made the explicitly authorized repairs.

The review covers `scripts/audit_correlated_renderer_v55.py`, its synthetic tests, the renderer and transport interfaces, [statistical protocol](CORRELATED_RENDERER_V55_STATISTICAL_PROTOCOL.md), [audit protocol](CORRELATED_RENDERER_V55_AUDIT_PROTOCOL.md), selection gate and frozen numerical kernels. Final source/config freeze, hashes and root's commit/push/remote verification still precede any real run. Historical parity, generic lineage and ALL1551 numerical audits remain required after that run.

## Findings repaired before market access

The first stable auditor snapshot accepted five independently reproduced synthetic corruptions: wrong support hash, candidate hash and analytic-error hash; tampered published state probabilities; and a future training timestamp in the published legacy metadata. All five now raise `AuditFailure`. The fixed auditor also verifies the query/history identity hash, support count, positive-weight state3 donor count/mass, exact cap set/order, complete bound summaries and the published correlation diagnostics. It retains independent support/candidate/grid/error hashes in private audit evidence.

Other pre-market repairs require a finite failure to be independently reproduced, rather than accepting a producer's reason string; require the exact zero-route reason; enforce current aware NY midnight/session identity including nanoseconds and valid feature lineage before a fresh source query; and derive the fixed adaptive degree independently instead of trusting a self-consistent sidecar-selected degree. The reconstructed maximum analytic bound must remain at most1e-10. Fixed values, support, widths, grids, clipping and FP allowances were not tuned.

The review additionally discovered a renderer degeneracy bug. With identical positive donor centers and nonuniform normalized weights, weighted-mean rounding can produce a spurious centered variance and even clipped rho0.95. The original reproduction used `numpy.default_rng(552)`, donor counts2 through20 in order, `rng.uniform(.1,1,n)` normalized by sum, and identical centers `[.1,.2]`. Production and independently summed rho sometimes disagreed too.

Root authorized an exact elementwise-constant-axis guard before moments in producer and auditor. This implements the already intended mathematical zero-variance rule; it adds no tolerance, support threshold, shrinkage or alternate statistic. Repeating the original stream now yields exact zero from both implementations for all19 donor counts. One-axis/two-axis and nondegenerate regressions are included. The [incident](../results/CORRELATED_RENDERER_V55_CONSTANT_AXIS_INCIDENT.json) preserves original checkpoint `a4459cf8724dc91542b4fa308c6dbfc3144a451b`, its source SHA, the original uniform stream and an explicitly distinguished additional random stream. The initial incident bytes are also retained. The statistical protocol has an append-only engineering addendum. No market fit or outcome inspection preceded these changes.

After independent rho agreement within the documented1e-14 summation allowance, zero/nonzero routing now follows the recorded production rho and checks its fixed domain. This validates the actual produced law without substituting another branch because of a last-bit independent summation difference.

## Geometry, numerical independence and selection

Independent geometry reconstructs all-donor effective support, Scott diagonal bands, stable weighted quantiles, original candidate union, quarter-tick projection, original state masks/masses and non-state3 interval products. It does not call production `legacy_spec`, `weighted_rho` or `interval_mass`; a test forbids those producer calls during the independent publication audit. Original tiny negative atom semantics are preserved. State3 weights remain original, and per-donor quadrant normalization remains distinct from mixture normalization.

For nonzero publications, both full grids are reconstructed with the reviewed independent direct density-weighted Hermite recurrence and per-degree accumulation. This differs from production's mantissa/exponent recurrence and flattened matrix contraction. The auditor separately reconstructs tail-event and Parseval error arrays, the adaptive degree and all-contender winner/unresolved test. It verifies complete-grid agreement within the declared analytic/engineering allowance and requires identical winners or identical unresolved decisions. A low-ranked point score with a large upper bound cannot be ignored.

Quadrature checks the original event for each resolved winner and **every contender whose production upper bound reaches the largest lower bound**, including unresolved grids. It uses the fixed conditional-normal integral on[-14,14], split at zero, with the declared QUADPACK tolerances/limit. Omitted normal-tail bounds and estimated integration errors are separate. Each donor denominator must retain a positive margin; numerator and denominator uncertainties are propagated before weighting and summation. An unresolved denominator, integration or oracle uncertainty invalidates the audit globally.

The post-intersection winner check is **compatibility with the declared production intervals**, together with independent full-grid ranking. It is not a quadrature-only argmax proof: intersecting intervals cannot undo a production separation if every intersection is nonempty. The1e-8 floating-point allowance remains engineering padding, QUADPACK errors remain estimates, and no rigorous IEEE enclosure is claimed. Shared SciPy normal CDFs, NumPy/BLAS operations and hardware remain explicit numerical limitations.

Exact rho zero requires intact original forecasts for both caps and the exact identity reason. Recoverable fallback must retain both original forecasts and a reproducible finite-arithmetic failure. An unresolved or failed cap cannot be replaced after publication or dropped from the audit. Invalid source/schema, parity, geometry, grid, hash, oracle or winner evidence makes the whole candidate fail. Private/public audit outputs are exclusive, preserving earlier failures rather than silently resuming or repairing published zones.

## Chronology, source identity and ALL-session obligations

The historical CLI is guarded by a full final freeze SHA and `implementation_only:false`. It verifies exact frozen config/source bytes, required source/test/protocol/incident bindings, Python/numerical package versions, an exact artifact hash set, original cache/groups/manifest pins and pre-frozen EXP022 manifest/journal pins **before decoding the market cache**. Synthetic preflight tests cover missing bindings, source/artifact/reference corruption, environment mismatch and the implementation-only stop. Imports/tests do not execute the historical CLI.

A fresh `MonthlyDistribution` instance is used chronologically, once per eligible query, with the unchanged monthly fitting cadence and closed historical rows. The audit independently rebuilds donor targets and checks the fresh payload/lineage against saved diagnostics. Its current query is an explicit allowlist without current outcomes or target-quality labels. The original forest implementation is shared intentionally; this is independent refitting and surrounding-source reconstruction, not a separately implemented forest. Generic source/feature lineage verification remains necessary.

The audit requires all4130 original cache rows and2065 midnight rows under fixed historical hashes; exact1551 evaluation-date sets and row counts in every declared journal; explicit missing forecasts; and an exact sidecar-publication set. Original022 forecast values and metadata are compared without numeric tolerances against preserved, byte-hash-bound journals. Newly published state probabilities and legacy metadata must also match the reconstructed baseline except for the declared renderer diagnostics. A synthetic CLI test constructs an invented all-missing1551-session cohort, forbids source sampling/fitting and verifies retained denominator/missingness; it does not access a real cache or establish real historical parity.

Any recorded per-session audit error causes a global failure summary while retaining evidence. No success labels are required to construct the query; this auditor computes no predictive coverage. Real ALL1551 outcomes, source parity and improvement claims remain untested in this review. NQ2025+ is closed and production prohibited.

## Independent verification

Reviewer command:

```powershell
rtk proxy python -m pytest -q tests/test_audit_correlated_renderer_v55.py tests/test_correlated_renderer_v55.py tests/test_correlated_renderer_transport_v55.py tests/test_correlated_selection_v55.py tests/test_correlated_kernel_v55.py tests/test_correlated_kernel_v55r1.py --basetemp D:/Projets/nq_globex_extreme_lab/tmp/pytest_v55_auditor_independent_review
```

Result: **341 passed in 19.69 seconds**, exit 0, no warnings reported: 64 auditor, 35 renderer, 5 transport, 47 selection, 103 V0 and 87 R1 tests. All fixtures are synthetic. The builder's separate 344-test total includes three original SmoothRectangle tests; it is not a second historical experiment or an independent performance observation. The reviewer additionally replayed the five original tamper demonstrations and the exact original seed 552 stream after the repairs.

Reviewed working-byte SHA256:

| File | SHA256 |
|---|---|
| scripts/audit_correlated_renderer_v55.py | df8a3ac2cee75818b91dfb45a69c210e8a7eee8b67db116b86bbdc1b9c75c8e0 |
| tests/test_audit_correlated_renderer_v55.py | c55aaf9f1261dc1d0347f3299710fad0a6dcc49c939839597fe8d66d3a16ceb5 |
| src/models/correlated_renderer_v55.py | 17e287c16a0e285bc652803943672afc50c0342c8b224f3094608800cfa9e775 |
| tests/test_correlated_renderer_v55.py | 52dbf9f7c29010e886ba5f93ad910a9a24a71cfb21949566284688c982e32059 |
| docs/CORRELATED_RENDERER_V55_AUDIT_PROTOCOL.md | 41e676e5e88939ab90ebf6aa24d3c467a31a4f45b08359225c37bef0400d4e23 |
| docs/CORRELATED_RENDERER_V55_STATISTICAL_PROTOCOL.md | 86d7125906f2c10bec2b374f6d5b92be7374e4b8d1fc42177b31b7e470fb48d3 |
| results/CORRELATED_RENDERER_V55_CONSTANT_AXIS_INCIDENT.json | ea2b54565e89f80601e791dcf84c8bc5eb26fe73f07b660d88bc7442034ee0ae |
| src/numerics/correlated_kernel_v55r1.py | 6e7d00aed4f57017fbff0037170271611dd697c25ad6fa6cc6f904d6ddcb8ac0 |
| src/numerics/correlated_selection_v55.py | 924d2062101eb54a865b22a2bce5864803355a02e5de934ea728b3ef517e0a83 |

Approval is limited to this implementation snapshot and the declared conditional numerical audit. The final frozen bindings and actual historical audits must still pass; no performance, formal numerical-certification or deployment conclusion follows.
