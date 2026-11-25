# Supervised temporal coverage filters — v36

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel 8df39b50976e4a60249e8f73ca9486508af9eefc.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| temporal_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| temporal_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| temporal_chronological__deviations | W1 | 1545/1551 | 37.72 | 43.58 | 15.28 | [12.19; 18.51] | -2.71 [-4.51; -0.84] |
| temporal_chronological__deviations | W2 | 1545/1551 | 14.83 | 31.66 | 4.26 | [3.16; 5.35] | -0.90 [-2.19; +0.52] |
| temporal_permuted__deviations | W1 | 1545/1551 | 36.49 | 44.23 | 15.15 | [11.93; 18.44] | -2.84 [-4.45; -1.16] |
| temporal_permuted__deviations | W2 | 1545/1551 | 14.25 | 30.69 | 3.80 | [2.77; 4.90] | -1.35 [-2.58; +0.00] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| temporal_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| temporal_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| temporal_chronological__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -3.48 | [-5.22; -1.87] |
| temporal_chronological__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.68 | [-3.09; -0.26] |
| temporal_permuted__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -3.61 | [-5.16; -2.26] |
| temporal_permuted__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -2.13 | [-3.48; -0.77] |

## W1 — temporal_baseline__deviations (choix exploratoire global)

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

## W2 — temporal_baseline__deviations (choix exploratoire global)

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

## Matched adjacency comparison

Chronological and permuted models share all 24 values, architecture, initialization, labels and optimizer.
The fixed permutation is invertible; it changes filter adjacency rather than removing information.
The contrast tests this chronological inductive bias, not the value of all possible sequence models.
Comparisons with Scott additionally change context, renderer and objective. Active scores are uncalibrated, not density masses.

| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |
|---|---|---|---:|---:|---|
| chronological vs permuted | W1 | 37 / 35 | 636 | +0.1289 | [-0.9671; +1.2250] |
| chronological vs baseline | W1 | 62 / 116 | 1204 | -3.4816 | [-5.2224; -1.8698] |
| permuted vs baseline | W1 | 58 / 114 | 1192 | -3.6106 | [-5.1580; -2.2566] |
| chronological vs permuted | W2 | 22 / 15 | 521 | +0.4513 | [-0.2579; +1.1605] |
| chronological vs baseline | W2 | 55 / 65 | 1524 | -0.6447 | [-2.1277; +0.7737] |
| permuted vs baseline | W2 | 50 / 67 | 1525 | -1.0961 | [-2.4500; +0.2579] |

## Optimizer diagnostics

| Method | Cap | Fits | Successful | Finite nonconverged | Fallback publications | Status counts |
|---|---|---:|---:|---:|---:|---|
| chronological | W1 | 72 | 7 | 65 | 0 | {"0": 7, "1": 65} |
| permuted | W1 | 72 | 7 | 65 | 0 | {"0": 7, "1": 65} |
| chronological | W2 | 72 | 58 | 14 | 0 | {"0": 58, "1": 14} |
| permuted | W2 | 72 | 49 | 23 | 0 | {"0": 49, "1": 23} |
Finite nonconverged outputs are usable under the frozen rule, including abnormal terminations; this is not a convergence claim.
Reconstructed audit: EXP-20261125-044_TEMPORAL_VERIFICATION.json.
722 parameters and correlated action labels do not create more independent sessions.
All 1551 sessions retained; missing forecasts and unknown targets fail. No optimizer/seed/architecture retuning after scores.
Validation repeatedly reused; intervals do not correct selection. Calendar/ATR/receipts/vintage limits inherited.
Final 2025+ closed; caps unchanged; no production.
