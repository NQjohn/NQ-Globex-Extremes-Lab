# Direct joint coverage split objective — v35

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel 9e39445fe0945f38177f7823eed19054fa6ccf18.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| policy_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| policy_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| policy_l2__deviations | W1 | 1545/1551 | 36.69 | 44.29 | 16.70 | [13.41; 20.05] | -1.29 [-2.97; +0.58] |
| policy_l2__deviations | W2 | 1545/1551 | 16.12 | 31.46 | 4.38 | [3.29; 5.54] | -0.77 [-2.06; +0.64] |
| policy_decision__deviations | W1 | 1545/1551 | 35.53 | 45.45 | 16.38 | [13.02; 19.73] | -1.61 [-3.35; +0.13] |
| policy_decision__deviations | W2 | 1545/1551 | 15.67 | 31.21 | 4.51 | [3.42; 5.61] | -0.64 [-1.81; +0.58] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| policy_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| policy_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| policy_l2__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -2.06 | [-3.68; -0.45] |
| policy_l2__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.55 | [-3.09; +0.00] |
| policy_decision__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -2.39 | [-4.06; -0.84] |
| policy_decision__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.42 | [-2.71; -0.06] |

## W1 — policy_baseline__deviations (choix exploratoire global)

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

## W2 — policy_baseline__deviations (choix exploratoire global)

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

## Matched split objectives

Decision versus custom L2 changes only split gain. Same 64-action menu, cap-specific fits and leaf outputs.
Path RNG uniforms match; subsequent node ranges and thresholds may differ after splits diverge.
Contrasts with Scott additionally change rendering and learning targets.
Custom scores are uncalibrated finite-menu coverage estimates, not density or state probabilities.

| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |
|---|---|---|---:|---:|---|
| decision vs l2 | W1 | 40 / 45 | 563 | -0.3224 | [-1.5490; +0.9671] |
| l2 vs baseline | W1 | 65 / 97 | 1120 | -2.0632 | [-3.6767; -0.4513] |
| decision vs baseline | W1 | 55 / 92 | 1124 | -2.3856 | [-4.0619; -0.8382] |
| decision vs l2 | W2 | 35 / 33 | 773 | +0.1289 | [-0.9026; +1.1605] |
| l2 vs baseline | W2 | 53 / 61 | 1513 | -0.5158 | [-1.8053; +0.8382] |
| decision vs baseline | W2 | 54 / 60 | 1518 | -0.3868 | [-1.8053; +0.9671] |

Audit: EXP-20261125-043_POLICY_VERIFICATION.json.
The menu is fixed from 025; no post-score grid or stopping changes under 043.
Greedy positive-gain stopping can miss multi-step policies; maxima of training frequencies can be optimistic.
All 1551 sessions remain in the denominator, including missing forecasts and unknown targets.
Validation repeatedly reused; intervals do not adjust for selection. Calendar/ATR/receipts/vintage limitations inherited.
Final 2025+ closed; widths unchanged; no production activation.
