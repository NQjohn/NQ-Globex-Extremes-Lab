# Paired future excursion transport — v34

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel a5f4f502897aca174c9b9d583c5a4e5078ca9a12.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| future_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| future_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| future_transport__deviations | W1 | 1545/1551 | 38.30 | 44.62 | 18.05 | [14.89; 21.28] | +0.06 [-1.48; +1.74] |
| future_transport__deviations | W2 | 1545/1551 | 22.05 | 31.08 | 4.77 | [3.68; 5.93] | -0.39 [-1.61; +0.97] |
| future_learned__deviations | W1 | 1545/1551 | 38.81 | 43.84 | 17.15 | [14.12; 20.31] | -0.84 [-2.45; +0.77] |
| future_learned__deviations | W2 | 1545/1551 | 22.70 | 30.69 | 5.09 | [4.13; 6.13] | -0.06 [-1.35; +1.29] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| future_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| future_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| future_transport__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -0.71 | [-2.26; +0.77] |
| future_transport__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.16 | [-2.39; +0.26] |
| future_learned__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -1.61 | [-3.03; -0.26] |
| future_learned__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.84 | [-2.13; +0.58] |

## W1 — future_baseline__deviations (choix exploratoire global)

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

## W2 — future_learned__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 8.14 |
| 2020 | 259 | 4.25 |
| 2021 | 259 | 3.86 |
| 2022 | 258 | 3.10 |
| 2023 | 258 | 6.98 |
| 2024 | 259 | 4.25 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 33.33 %.
- État 1 : 353 séances, joint 8.22 %.
- État 2 : 240 séances, joint 6.67 %.
- État 3 : 929 séances, joint 3.44 %.

Extrêmes futurs seuls : 2.06 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 9306 lignes et 9270 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Representation and partition contrasts

Transport versus baseline changes historical-prefix censoring and the resulting Scott atoms/bandwidth.
Learned versus transport changes partition targets. Both preserve same-date future pairs and current barriers.
These are predictive scenarios, not newly observed paths or independently confirmed forecasts.

| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |
|---|---|---|---:|---:|---|
| transport vs baseline | W1 | 55 / 66 | 1179 | -0.7092 | [-2.2566; +0.7737] |
| learned vs transport | W1 | 32 / 46 | 1116 | -0.9026 | [-2.0632; +0.2579] |
| learned vs baseline | W1 | 50 / 75 | 1182 | -1.6119 | [-3.0303; -0.2579] |
| transport vs baseline | W2 | 33 / 35 | 1433 | -0.1289 | [-1.1605; +0.9671] |
| learned vs transport | W2 | 28 / 23 | 1341 | +0.3224 | [-0.5158; +1.1622] |
| learned vs baseline | W2 | 45 / 42 | 1449 | +0.1934 | [-0.9043; +1.3540] |

Support, barriers, state probabilities and CDF zone masses reconstructed from closed source history.
See EXP-20261125-042_SUPPORT_VERIFICATION.json for aggregate audit details.
All 1551 sessions retained, missing predictions and 23 unknown targets fail.
Validation repeatedly reused; intervals do not correct for model selection.
Calendar, ATR, receipts and vintages retain existing limitations. Final 2025+ closed; caps unchanged; no production.
