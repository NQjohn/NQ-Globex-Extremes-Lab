# Local spline gradient v57R1: independent efficiency review

Reviewed 2026-11-26. Disposition: no blocking defect reproduced within the declared supplied-parameter scalar domain. This is bounded engineering acceptance of the new standalone module, not a validated derivative enclosure, learned flow, optimizer, source/PIT certificate or historical experiment. No producer, supplied test, frozen 115d/f188 artifact, Fed file or scalar reference was edited.

## Exact snapshot and test execution

- Module `src/numerics/spline_local_gradient_v57r1.py`: SHA256 e5b55b95e7c250a1813c53d4de1be0ddb254e2cc5d276bb3b70dfc604500c736.
- Tests `tests/test_spline_local_gradient_v57r1.py`: SHA256 104b53816ed2344eb44cd91366b51038f09e33c750dd7bd5e47d5b5f82abbded.
- Protocol `docs/SPLINE_LOCAL_GRADIENT_V57R1_EFFICIENCY_PROTOCOL.md`: SHA256 7d0d20c3a3aadebf61c69d831df8a7dfac36c41aae9d3c99843d9990f98f4fb1.

The reviewer read these files and the frozen scalar density formulas, then independently ran the complete supplied suite: 61 passed in 2.94 seconds. The earlier independent R0 gradient review remains applicable to the unchanged implicit/Jacobian algebra; this review concentrates on grouping, reference control, REAL query and exposed score.

## Content grouping and reference admission

Inputs are copied into float64 arrays before grouping. Keys are complete x/y/d row bytes inside one matching-shape call. Signed zeros may remain separate keys; there is no approximate grouping. The dictionary, frozen scalar constructors and affinity proofs are local to the call and do not survive it. Mutation between calls produces a new content group and fresh proof; no object-id cache or prior output is reused.

Each row still receives its own frozen scalar inverse admission. Nonaffine reference density is reconstructed from that returned root and inverse log derivative, exactly the existing scalar density formula. Exact global affinity retains the frozen Fraction preimage and slope calculation as a separate reference rather than substituting the generic centered inverse. The original inverse admission is still performed even in that affine case. The vectorized local primal retains its fixed compatibility check against this reference in the relevant measure. The optimization removes repeated identical construction/proof and duplicate inverse work, not admission, residual or local derivative guards.

Instrumented supplied tests prove one constructor/proof and 504 inverse admissions for a one-law batch, then repeat those counts afresh on the next call. Three-law batches use three constructors/proofs and still 504 admissions. Changed valid contents affect only their corresponding outputs; invalid contents reject the complete batch. Exact positive-wrapper log densities, parameter Jacobians and routes match the frozen R0 gradient on the complete 504-row three-law fixture. Reversal and scalar/batch comparisons remain exact on the checked fixtures. This is finite-fixture compatibility, not a proof for all float inputs.

## REAL query, scores and independent oracle

The new REAL interface never exponentiates its query and represents density with respect to the real log-severity coordinate. It admits only the explicitly inclusive interval [log(minimum positive float64 subnormal),log(maximum finite float64)]. Adjacent outside-range floats and +/-2000 reject before scalar construction. The range endpoints match the unchanged positive input reference on the tested laws. These bounds do not extend the original real numerical domain to all finite query values, nor do they imply exact exp/log roundtrips for arbitrary real inputs within the interval.

Translating every y knot by the same amount translates the real density: query_score=-sum(parameter_Jacobian_y). The positive wrapper subtracts query from log density, leaves the parameter Jacobian unchanged, and subtracts one from this exposed score. That score is with respect to LOG severity; it is not the derivative with respect to raw positive severity. Metadata identifies both coordinate and measure. The identity follows from the full mathematical translation, not a learned parameter map. Tests check fresh real-query central differences, all-y translation directions and Decimal affine closed forms.

Additional reviewer oracle: a separate Decimal90 evaluator uses a fresh real bin search, direct high-precision quadratic roots selected inside [0,1] (or its linear case), an independently written forward derivative and normal log density. Query central differences use +/-1e-24; no producer Jet, translation sum or root trace is used. Seed872 generates 150 invented M4 cases: x0=0, y0=-2, widths/heights 10**Uniform(-3,2), derivatives 10**Uniform(-3,3), query Uniform(y0-2,min(700,y_last+2)). Of these, 141 were admitted and nine explicitly rejected. The maximum abs(score-oracle)/(1+abs(oracle)) was 1.2392970743660633e-15. This measured accuracy does not constitute a universal bound or a new fitting tolerance.

The original a=0 implicit term t*t*da, reflected reconstruction, tails and all supplied x/y/d effects remain present. Exact/marginal moving knots reject; extreme derivative and other conditioning/domain fences remain. The module does not fabricate a boundary derivative, suppress failed rows, average an objective, or differentiate its guards. Query-score summation is ordinary FP arithmetic, not a validated cancellation-free or interval operation.

## API and batch boundaries

The existing positive function call signature is retained in this NEW module. Its result additionally exposes query_gradient, grouping_counts, measure and query_coordinate; this is a new result type, not a promise of binary/dataclass-constructor compatibility with the old module. Parameter order remains x then y then d, and the array shapes remain N and N-by-3M. No existing caller or frozen API was changed. Arrays are copied/read-only by convention; this is not a Python security boundary.

One failed row rejects the whole call. There is no partial result, row reduction, batch mixing, parameter update or unchecked fast path. All admitted laws have the same explicit M in a call; construction/proof grouping has no persistent state. General arithmetic failures may lack individual row locators, but still return no partial gradient.

## Independently repeated complete cost fixtures

| Distinct laws | N / D | Untraced seconds | Traced seconds | Peak traced bytes | Constructors / proofs | Inverse admissions |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 504 / 12 | 0.0217990 | 0.2650739 | 1066022 | 1 / 1 | 504 |
| 3 | 504 / 12 | 0.0187258 | 0.2666939 | 1056548 | 3 / 3 | 504 |

Both complete benchmark tests passed in 2.15 seconds including pytest overhead. The traced/untraced Jacobians and scores match exactly. Measurements cover scalar admission, reference control, local parameter/query Jacobians and result construction, after inputs are built. Timing varies; no speed factor against a separately run R0, process-memory guarantee, 504-unique-law cost, larger-M cost, training runtime or 1551-publication extrapolation is claimed. There were zero fits and parameter updates.

## Limits and disposition

The earlier R0 row313 incident remains algorithmically documented; unarchived initial bytes cannot be certified retroactively. The reviewed delivered hashes above are the acceptance identities. This review uses invented parameters only, no market/cache/source decode, network, installation or training.

The conclusion is limited to the declared real scalar local-gradient domain and tested numerical routes. It does not establish validated FP derivative bounds, all moving-knot derivatives, learned parameterization/backprop, four-state likelihood, conditional normalization/integration, rectangle-mass accuracy, all-contender selection, sparse-support policy, source/PIT correctness or any empirical market outcome. Those require separate authorized designs and reviews. Frozen 115d/f188/scalar/Fed conclusions remain separate and unchanged.
