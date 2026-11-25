# Archived Quant/Kestrel context with Scott density — v33

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel 718db8ae7f9a39743ea214e74a04799d913e1d64.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| reference_baseline__reference_context | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| reference_baseline__reference_context | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| reference_blank__reference_context | W1 | 1545/1551 | 38.49 | 45.45 | 18.63 | [15.28; 22.05] | +0.64 [-0.77; +2.13] |
| reference_blank__reference_context | W2 | 1545/1551 | 21.86 | 32.11 | 4.71 | [3.61; 5.87] | -0.45 [-1.74; +0.90] |
| reference_references__reference_context | W1 | 1545/1551 | 38.10 | 45.71 | 18.05 | [14.83; 21.47] | +0.06 [-1.42; +1.55] |
| reference_references__reference_context | W2 | 1545/1551 | 22.11 | 32.30 | 5.16 | [3.93; 6.32] | +0.00 [-1.29; +1.42] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| reference_baseline__reference_context | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| reference_baseline__reference_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| reference_blank__reference_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.13 | [-0.90; +0.64] |
| reference_blank__reference_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.23 | [-2.58; +0.13] |
| reference_references__reference_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.71 | [-1.61; +0.19] |
| reference_references__reference_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.77 | [-2.06; +0.52] |

## W1 — reference_baseline__reference_context (choix exploratoire global)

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

## W2 — reference_references__reference_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 11.24 |
| 2020 | 259 | 4.25 |
| 2021 | 259 | 4.63 |
| 2022 | 258 | 0.78 |
| 2023 | 258 | 5.81 |
| 2024 | 259 | 4.25 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 33.33 %.
- État 1 : 353 séances, joint 6.80 %.
- État 2 : 240 séances, joint 5.83 %.
- État 3 : 929 séances, joint 4.31 %.

Extrêmes futurs seuls : 2.58 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 9306 lignes et 9270 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Matched input comparisons

References versus blank compares archived input content at equal feature dimension.
Blank versus baseline diagnoses dimension and forest randomness effects. Same Scott kernel and caps.
Neither comparison certifies Pine/feed/receipt parity or historical indicator publication.

| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |
|---|---|---|---:|---:|---|
| references vs blank | W1 | 21 / 30 | 1040 | -0.5803 | [-1.4829; +0.3868] |
| references vs baseline | W1 | 20 / 31 | 1030 | -0.7092 | [-1.6119; +0.1934] |
| blank vs baseline | W1 | 18 / 20 | 1007 | -0.1289 | [-0.9026; +0.6447] |
| references vs blank | W2 | 26 / 19 | 1280 | +0.4513 | [-0.3868; +1.2895] |
| references vs baseline | W2 | 25 / 21 | 1272 | +0.2579 | [-0.5803; +1.0316] |
| blank vs baseline | W2 | 15 / 18 | 1254 | -0.1934 | [-0.9687; +0.5158] |

Nine source copies verified; twenty values preserved across 4130 snapshots.
16392 native event feature groups replayed. Source copies preserved with their one appended LF.
Existing native 5s/15s Kestrel ports need no correction supported by this audit.
No manual LIT or personal Josh inputs; no raw source or event prices redistributed.
All 1551 eligible sessions retained; missing predictions and 23 unknown targets fail.
Validation repeatedly reused; exploratory comparisons and unadjusted selection intervals.
No post-score family ablation or parameter changes under 041. Final 2025+ closed, no production.
