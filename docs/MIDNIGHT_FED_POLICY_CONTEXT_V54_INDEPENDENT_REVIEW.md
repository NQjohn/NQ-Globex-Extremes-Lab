# EXP061 Fed context model — independent synthetic review

26 November 2026. **Approved for the next implementation freeze, with no unresolved blocking finding in the reviewed snapshot.** This review does not approve a real model run or establish historical parity/performance. No real feature cache, fitted forest, source ledger or market data was read. No PolicyEvents, features, scores or forecasts from real data were generated. Historical producers, `SmoothRectangle` and EXP062 were not changed by the reviewer.

Reviewed: `src/models/fed_policy_context_v54.py`, its config, [protocol](MIDNIGHT_FED_POLICY_CONTEXT_V54_PROTOCOL.md), synthetic tests and the unchanged parent interfaces. The reviewer wrote only this document; the builder made root-authorized prefreeze repairs. Conditional source admission was a separate root decision. The model config is still implementation-only, with its source-gate flag false and external certificate path/SHA unbound. Real feature construction, independent lineage verification, final binding/freeze and fit authorization remain separate steps.

## Findings repaired before fitting

Four independent synthetic reproductions exposed defects in the first snapshot:

1. Mutating the returned W1 probability array corrupted cached donor state; W2 then returned zero state probabilities.
2. Changing the observed prefix under the same publication/cap produced different zones.
3. A historical close equal to its own publication cutoff was accepted despite the strict-after-own-publication requirement.
4. Appending a selected evidence ID dated2030 was accepted.

The fixed wrapper stores defensive copies for each publication/cap and returns fresh deep copies, including nested metadata and state probabilities. Its causal input fingerprint rejects changed relevant inputs before a cached return or another cap computation. Current HOD/LOD, future targets and quality labels are excluded before serialization; strong poison objects verify they are neither cast, pickled nor deep-copied. Closed historical labels may enter identity only after the closure fence.

History metadata is now checked before historical feature/provenance access: own cutoff and close must be aware/nonmissing, close strictly after own cutoff and no later than the current cutoff, and the row must precede the current publication. Future feature and target poison objects confirm this order. Support remains unique, chronological and within60–504 rows.

All evidence IDs now require canonical HTML/PDF date syntax, source-budget dates2016–2024, and announcement dates no later than the active announcement. PDF identities are restricted to the two admitted primary PDF families. This guards row consistency; exact complete selected-ID sets and version selection remain the external feature-lineage auditor's responsibility.

An invalid encoding byte introduced in the protocol append was also repaired by the builder before freeze. The final protocol was read successfully as UTF-8; model/config semantics were unchanged by that documentary repair.

## Fixed contrast and parent mechanics

The four masks match the declared design:

| Method | Fed inputs after original-source validation |
|---|---|
| baseline | Remove all three Fed columns, preserving every parent column and order |
| blank | Availability/upper/age supplied as0/0/0 |
| quality | Preserve availability; upper and age zero |
| values | Preserve admitted availability, raw upper percentage and actual-change age |

Original source validation precedes masking, so blank/baseline cannot hide unknown source fields. Every admitted midnight must have availability1; this is not a missing-data or retrospective day mask. Primary comparison remains values minus quality, identifying upper and age jointly. No separate attribution or added variant is justified.

The wrapper subclasses unchanged `SmoothRectangle` with rule scott and the original `MonthlyDistribution` leaf-forest machinery. Forest parameters, support targets, state definitions, imputation, monthly fitting, weighted Scott bands, candidate construction, tick projection and W1/W2 caps remain inherited. Baseline removes only the three declared columns. Synthetic fixed donors verify exact baseline zones/caps/state probabilities and matching support/provenance against the parent, with predictive mass checked under the predeclared absolute1e-12 bound.

Constant extra columns can affect forest mechanics through dimensionality; blank/quality are controls for that issue, not claims that all four methods must share fitted weights. This review fits no forest and does not establish real monthly source/weight parity. Those obligations remain for the independent historical audit.

The mass allowance is fixed before outcomes and applies **only to EXP061**. It does not allow zone, tick, cap, support, weight or candidate-winner differences; it does not modify or excuse EXP062. No relative tolerance, post-result adjustment, width change or statistical tuning was introduced.

## Source metadata and causal scope

Current and historical rows must be exact aware NY civil midnights with their own matching session and zero subsecond/nanosecond component. Final2025+ is rejected before source fields are used. The row's global proof flag must be literalTrue; availability must be1, upper finite/positive and age a positive integral civil-day count.

Announcement, version, actual pair-change and latest evidence days must have consistent ordering. Active target availability is next civil midnight of its version day; complete evidence availability is next civil midnight of the latest evidence day, no later than the row cutoff. Complete feature lineage must include that evidence. Active IDs/URLs must agree with the announcement and approved source family. Age is checked at each historical row's own date, not copied from the current row.

An old-announcement correction may leave the active pair unchanged while giving the age derivation later evidence. The wrapper preserves that distinction rather than resetting age or backdating complete availability. It does not reconstruct policy rates or prove the selected source set from row flags alone. The externally certified cache, manifest, groups and exact feature-lineage audit remain required before fitting.

The immutable publication cache is keyed by session/instant and cap. All source/history guards still run before returning cached outputs, followed by content identity checks. There is no validation memo tied merely to a mutable object's identity. Returned dictionary/array mutations cannot modify stored predictions or later cap results. Same-publication mutations in geometry, current/historical selected features, closed labels or evidence IDs are rejected.

## Verification and cost

Independent reviewer command:

```powershell
rtk proxy python -m pytest -q tests/test_fed_policy_context_model_v54.py tests/test_smooth_rectangle_v12.py --basetemp D:/Projets/nq_globex_extreme_lab/tmp/pytest_fed_context_model_independent_final
```

Result: **58 passed in 4.53 seconds**, exit0:55 model tests and3 unchanged parent tests. All rows, values and donors are invented; no forest was fitted. Tests cover masks, parent geometry, control mass bound, source/provenance failures, closure/chronology, current and future-history poison, publication mutation, defensive copies, selected evidence IDs, cap restrictions and implementation-only config state.

The reviewer separately reran the builder's reproducible `benchmark_synthetic_504_75()` fixture. It uses504 invented closed rows,75 IDs per row, a small invented feature set and a504-donor stub. W1/W2/repeated-W1 took **0.12665/0.12125/0.12025 seconds**, with one donor query and zero fits. Full validation remains enabled on each call. These single-run engineering timings are not whole-experiment latency, memory or forecast-quality claims; no real session calendar was inferred from the invented dates.

Reviewed SHA256:

| File | SHA256 |
|---|---|
| src/models/fed_policy_context_v54.py | 2926a472d2f3c25c2221a29a189ee4095e1022ca7e2f48dd45bbc630a5fad758 |
| configs/midnight_fed_policy_context_v54.json | 256e5ea7aa2fb8dd92aa187a811ce3f334b897217aebe80630f80b758a385be1 |
| docs/MIDNIGHT_FED_POLICY_CONTEXT_V54_PROTOCOL.md | d365172fca17b7722415fa96ead8fe9e7e9440403f29bd507f5a1cc6aa25c72f |
| tests/test_fed_policy_context_model_v54.py | 5bc9022a657051678854f77c9928a9c9ac05947e74778d76879b23a84328bb2a |
| src/models/smooth_rectangle_v12.py | ca1a90e93a4a36b44f27a344326f9a0da02d01c1f5e2ec4ec7c1308d811834d6 |
| src/models/extension_distributions.py | 996b5d76eba505df23d54ce5a3fff3e76ab1a36aa3c4244ce8e22534bd0640d1 |

Approval is limited to this synthetic implementation snapshot. All1551 denominator checks, real control parity, monthly chronology, source/feature integrity and matched-model replay remain pending. Conditional R1 source evidence does not become visual, forensic, receipt or exhaustive-edit certification. Final NQ2025+ remains closed and production prohibited.
