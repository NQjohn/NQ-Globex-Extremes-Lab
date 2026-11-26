# Known geometry as conditional bias before tanh — v39

26 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel 0718c818e28c38699a0c46aecad8653d8deeab8b.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| conditional_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| conditional_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| conditional_blank__deviations | W1 | 1545/1551 | 37.72 | 43.58 | 15.28 | [12.19; 18.51] | -2.71 [-4.51; -0.84] |
| conditional_blank__deviations | W2 | 1545/1551 | 14.83 | 31.66 | 4.26 | [3.16; 5.35] | -0.90 [-2.19; +0.52] |
| conditional_physical__deviations | W1 | 1545/1551 | 34.75 | 41.78 | 14.12 | [11.09; 17.22] | -3.87 [-5.48; -2.19] |
| conditional_physical__deviations | W2 | 1545/1551 | 13.28 | 31.98 | 3.93 | [2.90; 5.09] | -1.23 [-2.58; +0.06] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| conditional_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| conditional_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| conditional_blank__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -3.48 | [-5.22; -1.87] |
| conditional_blank__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.68 | [-3.09; -0.26] |
| conditional_physical__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -4.64 | [-6.38; -3.16] |
| conditional_physical__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -2.00 | [-3.42; -0.58] |

## W1 — conditional_baseline__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 50.78 |
| 2020 | 259 | 19.69 |
| 2021 | 259 | 15.83 |
| 2022 | 258 | 4.65 |
| 2023 | 258 | 15.12 |
| 2024 | 259 | 6.56 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 24.36 %.
- État 2 : 240 séances, joint 16.25 %.
- État 3 : 929 séances, joint 17.55 %.

Extrêmes futurs seuls : 10.57 % (diagnostic distinct).

## W2 — conditional_baseline__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 9.69 |
| 2020 | 259 | 5.02 |
| 2021 | 259 | 3.09 |
| 2022 | 258 | 1.16 |
| 2023 | 258 | 6.98 |
| 2024 | 259 | 3.47 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 16.67 %.
- État 1 : 353 séances, joint 7.65 %.
- État 2 : 240 séances, joint 5.83 %.
- État 3 : 929 séances, joint 3.66 %.

Extrêmes futurs seuls : 2.19 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 9306 lignes et 9270 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Matched conditional-bias comparison

Both models have 728 parameters, original 722 indices and six zero-initialized conditional weights.
Physical geometry adds a shared bias before tanh, not a multiplicative gate or a physical constraint.
The primary contrast physical versus blank holds parameter count, inputs, scalers and fitting rules fixed.
Comparison with additive 914 also changes parameter count and function class; it cannot isolate only interaction.
Two combinations of geometry are shared across five positions; saturation and identifiability limits remain.

| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |
|---|---|---|---:|---:|---|
| physical vs blank | W1 | 43 / 61 | 902 | -1.1605 | [-2.5790; +0.1289] |
| blank vs original722 | W1 | 0 / 0 | 0 | +0.0000 | [+0.0000; +0.0000] |
| physical vs original722 | W1 | 43 / 61 | 902 | -1.1605 | [-2.5790; +0.1289] |
| physical vs additive914 | W1 | 41 / 38 | 776 | +0.1934 | [-0.9671; +1.2895] |
| physical vs baseline | W1 | 52 / 124 | 1286 | -4.6422 | [-6.3830; -3.1593] |
| physical vs blank | W2 | 27 / 32 | 756 | -0.3224 | [-1.3540; +0.7092] |
| blank vs original722 | W2 | 0 / 0 | 0 | +0.0000 | [+0.0000; +0.0000] |
| physical vs original722 | W2 | 27 / 32 | 756 | -0.3224 | [-1.3540; +0.7092] |
| physical vs additive914 | W2 | 25 / 33 | 675 | -0.5158 | [-1.5474; +0.4513] |
| physical vs baseline | W2 | 50 / 65 | 1516 | -0.9671 | [-2.3227; +0.3885] |

## Annual matched coverage

| Cap | Year | Sessions | Blank joint % | Physical joint % |
|---|---|---:|---:|---:|
| W1 | 2019 | 258 | 45.7364 | 45.3488 |
| W1 | 2020 | 259 | 13.8996 | 15.0579 |
| W1 | 2021 | 259 | 13.1274 | 10.8108 |
| W1 | 2022 | 258 | 3.8760 | 2.3256 |
| W1 | 2023 | 258 | 8.9147 | 5.0388 |
| W1 | 2024 | 259 | 6.1776 | 6.1776 |
| W2 | 2019 | 258 | 6.9767 | 7.7519 |
| W2 | 2020 | 259 | 3.0888 | 5.4054 |
| W2 | 2021 | 259 | 5.7915 | 2.7027 |
| W2 | 2022 | 258 | 2.3256 | 1.1628 |
| W2 | 2023 | 258 | 4.2636 | 3.1008 |
| W2 | 2024 | 259 | 3.0888 | 3.4749 |

## Numerical diagnostics

| Method | Cap | Fits | Reported success | Finite nonconverged | Iterations min / median / max | Fallback publications |
|---|---|---:|---:|---:|---|---:|
| blank | W1 | 72 | 72 | 0 | 180 / 270 / 525 | 0 |
| physical | W1 | 72 | 72 | 0 | 196 / 372 / 726 | 0 |
| blank | W2 | 72 | 72 | 0 | 118 / 162 / 262 | 0 |
| physical | W2 | 72 | 72 | 0 | 168 / 258 / 494 | 0 |

Audit: EXP-20261126-047_CONDITIONAL_VERIFICATION.json. Shared fitting implementation is disclosed; forward and geometry checked separately.
Audit-reader incident: a wrong input-manifest key failed before replay. The reader was corrected and the full audit rerun; models/configuration/journals were unchanged.
No original 045/046 model was refitted. No follow-up bias/gate-placement or architecture grid under 047.
All 1551 sessions retained; missing predictions and unknown targets fail. Scores are uncalibrated, not density masses.
Validation repeatedly reused; intervals do not correct selection. Calendar/ATR/receipt/vintage limits inherited.
Final 2025+ closed; widths unchanged; no production.
