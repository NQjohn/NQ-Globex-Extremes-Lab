# Known physical decision context for temporal coverage — v38

26 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel fbe06704e9bebd664b8a9fcc984565728dd2c781.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| geometry_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| geometry_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| geometry_blank__deviations | W1 | 1545/1551 | 37.72 | 43.58 | 15.28 | [12.19; 18.51] | -2.71 [-4.51; -0.84] |
| geometry_blank__deviations | W2 | 1545/1551 | 14.83 | 31.66 | 4.26 | [3.16; 5.35] | -0.90 [-2.19; +0.52] |
| geometry_physical__deviations | W1 | 1545/1551 | 35.14 | 42.49 | 13.93 | [10.83; 17.09] | -4.06 [-5.87; -2.26] |
| geometry_physical__deviations | W2 | 1545/1551 | 16.31 | 30.56 | 4.45 | [3.29; 5.67] | -0.71 [-2.00; +0.58] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| geometry_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| geometry_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| geometry_blank__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -3.48 | [-5.22; -1.87] |
| geometry_blank__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.68 | [-3.09; -0.26] |
| geometry_physical__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -4.84 | [-6.58; -3.22] |
| geometry_physical__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.48 | [-2.90; -0.06] |

## W1 — geometry_baseline__deviations (choix exploratoire global)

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

## W2 — geometry_baseline__deviations (choix exploratoire global)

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

## Matched physical versus blank inputs

Both networks have 914 parameters, identical real-input scalers and zero-initialized 192 extra weights.
Blank masks the three standardized inputs to zero. Physical retains known span/ATR and prefix barriers.
This tests an omission specific to this CNN. Other project models already use width or prefix geometry.
The addition is linear at the head; neither interactions nor width monotonicity are imposed.
Scores remain uncalibrated; active state probabilities and density masses are absent.

| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |
|---|---|---|---:|---:|---|
| physical vs blank | W1 | 28 / 49 | 758 | -1.3540 | [-2.5790; -0.1289] |
| blank vs original722 | W1 | 0 / 0 | 0 | +0.0000 | [+0.0000; +0.0000] |
| physical vs original722 | W1 | 28 / 49 | 758 | -1.3540 | [-2.5790; -0.1289] |
| physical vs baseline | W1 | 55 / 130 | 1270 | -4.8356 | [-6.5764; -3.2237] |
| physical vs blank | W2 | 22 / 19 | 569 | +0.1934 | [-0.6447; +1.0316] |
| blank vs original722 | W2 | 0 / 0 | 0 | +0.0000 | [+0.0000; +0.0000] |
| physical vs original722 | W2 | 22 / 19 | 569 | +0.1934 | [-0.6447; +1.0316] |
| physical vs baseline | W2 | 54 / 61 | 1519 | -0.4513 | [-1.8069; +0.9026] |

## Numerical diagnostics

| Method | Cap | Fits | Reported success | Finite nonconverged | Iterations min / median / max | Fallback publications |
|---|---|---:|---:|---:|---|---:|
| blank | W1 | 72 | 72 | 0 | 177 / 270 / 549 | 0 |
| physical | W1 | 72 | 72 | 0 | 136 / 278 / 532 | 0 |
| blank | W2 | 72 | 72 | 0 | 118 / 164 / 265 | 0 |
| physical | W2 | 72 | 72 | 0 | 127 / 184 / 288 | 0 |

Audit: EXP-20261126-046_PHYSICAL_VERIFICATION.json. Same closed support and geometry scalers checked for both modes.
Old 045 is an immutable secondary reference, not refitted. Blank need not reproduce every floating optimizer step of the smaller network.
All 1551 eligible sessions retained; missing predictions and unknown targets fail.
Validation repeatedly reused; intervals do not correct selection. No input/architecture/ridge/budget retuning under 046.
Calendar/ATR/receipt/vintage limitations inherited. Final 2025+ closed, caps unchanged, no production.
