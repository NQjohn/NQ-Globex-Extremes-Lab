# Frozen curve context at the archived forecast-error stage — v46

26 novembre 2026. 4 méthodes figées avant scores, 8 évaluations, gel bbec4be1b8753865e761a0a5bafcb58436900bc1.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| residual_curve_baseline__fixed_curve_context | W1 | 1545/1551 | 36.88 | 43.97 | 17.28 | [14.05; 20.70] | -0.71 [-2.32; +0.90] |
| residual_curve_baseline__fixed_curve_context | W2 | 1545/1551 | 22.05 | 31.79 | 5.93 | [4.64; 7.22] | +0.77 [-0.71; +2.32] |
| residual_curve_blank__fixed_curve_context | W1 | 1545/1551 | 37.46 | 43.91 | 17.41 | [14.18; 20.76] | -0.58 [-2.13; +1.03] |
| residual_curve_blank__fixed_curve_context | W2 | 1545/1551 | 21.66 | 31.72 | 5.67 | [4.38; 6.90] | +0.52 [-0.90; +2.00] |
| residual_curve_quality__fixed_curve_context | W1 | 1545/1551 | 37.01 | 44.42 | 17.41 | [14.25; 20.76] | -0.58 [-2.19; +1.03] |
| residual_curve_quality__fixed_curve_context | W2 | 1545/1551 | 22.11 | 31.27 | 5.87 | [4.51; 7.16] | +0.71 [-0.71; +2.32] |
| residual_curve_values__fixed_curve_context | W1 | 1545/1551 | 37.27 | 43.71 | 17.34 | [14.31; 20.57] | -0.64 [-2.26; +1.03] |
| residual_curve_values__fixed_curve_context | W2 | 1545/1551 | 22.63 | 31.53 | 6.19 | [4.90; 7.48] | +1.03 [-0.52; +2.64] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| residual_curve_baseline__fixed_curve_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.48 | [-2.77; -0.26] |
| residual_curve_baseline__fixed_curve_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | +0.00 | [+0.00; +0.00] |
| residual_curve_blank__fixed_curve_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.35 | [-2.52; -0.26] |
| residual_curve_blank__fixed_curve_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.26 | [-0.71; +0.19] |
| residual_curve_quality__fixed_curve_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.35 | [-2.58; -0.06] |
| residual_curve_quality__fixed_curve_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.06 | [-0.64; +0.45] |
| residual_curve_values__fixed_curve_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.42 | [-2.71; -0.06] |
| residual_curve_values__fixed_curve_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | +0.26 | [-0.32; +0.90] |

## W1 — residual_curve_blank__fixed_curve_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 49.22 |
| 2020 | 259 | 20.08 |
| 2021 | 259 | 15.06 |
| 2022 | 258 | 3.49 |
| 2023 | 258 | 11.24 |
| 2024 | 259 | 5.41 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 22.66 %.
- État 2 : 240 séances, joint 17.50 %.
- État 3 : 929 séances, joint 15.61 %.

Extrêmes futurs seuls : 9.41 % (diagnostic distinct).

## W2 — residual_curve_values__fixed_curve_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 10.47 |
| 2020 | 259 | 5.79 |
| 2021 | 259 | 8.49 |
| 2022 | 258 | 4.65 |
| 2023 | 258 | 3.88 |
| 2024 | 259 | 3.86 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 10.48 %.
- État 2 : 240 séances, joint 7.08 %.
- État 3 : 929 séances, joint 4.20 %.

Extrêmes futurs seuls : 2.51 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 12408 lignes et 12360 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Matched residual-stage comparisons

This crosses two already consulted experiments. It is a bounded exploratory interaction, not new market information or independent confirmation.
The original031 engine conditions archived paired forecast errors, rather than the raw extension targets partitioned in053.
Sources stay022forW1and027forW2. No031output becomes a recursive source and no pre2019publication is invented.
Every historical curve context is joined to its own source publication metadata and availability, then its truth is accessed only after closure.
Baseline retains the original12raw dimensions. The three other methods use19, with values minus quality preserving all quality fields and missingness.
All1551sessions remain in the primary denominator; missing forecasts and unknown targets fail.

| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |
|---|---|---:|---:|---:|---|
| blank vs baseline | W1 | 9 / 7 | 857 | +0.1289 | [-0.3224; +0.6447] |
| quality vs blank | W1 | 8 / 8 | 892 | +0.0000 | [-0.5158; +0.5158] |
| values vs quality | W1 | 14 / 15 | 895 | -0.0645 | [-0.7092; +0.6447] |
| values vs baseline | W1 | 19 / 18 | 911 | +0.0645 | [-0.7737; +0.9043] |
| blank vs baseline | W2 | 5 / 9 | 948 | -0.2579 | [-0.7092; +0.1934] |
| quality vs blank | W2 | 9 / 6 | 991 | +0.1934 | [-0.2579; +0.6447] |
| values vs quality | W2 | 11 / 6 | 980 | +0.3224 | [-0.1289; +0.8382] |
| values vs baseline | W2 | 14 / 10 | 995 | +0.2579 | [-0.3224; +0.9026] |

## Annual coverage on all eligible sessions

| Cap | Year | Method | Sessions | Joint % |
|---|---|---|---:|---:|
| W1 | 2019 | baseline | 258 | 49.6124 |
| W1 | 2019 | blank | 258 | 49.2248 |
| W1 | 2019 | quality | 258 | 49.2248 |
| W1 | 2019 | values | 258 | 49.2248 |
| W1 | 2020 | baseline | 259 | 18.5328 |
| W1 | 2020 | blank | 259 | 20.0772 |
| W1 | 2020 | quality | 259 | 20.0772 |
| W1 | 2020 | values | 259 | 20.0772 |
| W1 | 2021 | baseline | 259 | 14.2857 |
| W1 | 2021 | blank | 259 | 15.0579 |
| W1 | 2021 | quality | 259 | 14.6718 |
| W1 | 2021 | values | 259 | 13.8996 |
| W1 | 2022 | baseline | 258 | 3.8760 |
| W1 | 2022 | blank | 258 | 3.4884 |
| W1 | 2022 | quality | 258 | 3.4884 |
| W1 | 2022 | values | 258 | 3.8760 |
| W1 | 2023 | baseline | 258 | 11.6279 |
| W1 | 2023 | blank | 258 | 11.2403 |
| W1 | 2023 | quality | 258 | 11.2403 |
| W1 | 2023 | values | 258 | 10.4651 |
| W1 | 2024 | baseline | 259 | 5.7915 |
| W1 | 2024 | blank | 259 | 5.4054 |
| W1 | 2024 | quality | 259 | 5.7915 |
| W1 | 2024 | values | 259 | 6.5637 |
| W2 | 2019 | baseline | 258 | 10.8527 |
| W2 | 2019 | blank | 258 | 10.4651 |
| W2 | 2019 | quality | 258 | 10.8527 |
| W2 | 2019 | values | 258 | 10.4651 |
| W2 | 2020 | baseline | 259 | 4.2471 |
| W2 | 2020 | blank | 259 | 4.2471 |
| W2 | 2020 | quality | 259 | 3.8610 |
| W2 | 2020 | values | 259 | 5.7915 |
| W2 | 2021 | baseline | 259 | 6.9498 |
| W2 | 2021 | blank | 259 | 6.9498 |
| W2 | 2021 | quality | 259 | 8.1081 |
| W2 | 2021 | values | 259 | 8.4942 |
| W2 | 2022 | baseline | 258 | 4.6512 |
| W2 | 2022 | blank | 258 | 5.0388 |
| W2 | 2022 | quality | 258 | 4.6512 |
| W2 | 2022 | values | 258 | 4.6512 |
| W2 | 2023 | baseline | 258 | 4.6512 |
| W2 | 2023 | blank | 258 | 3.4884 |
| W2 | 2023 | quality | 258 | 3.4884 |
| W2 | 2023 | values | 258 | 3.8760 |
| W2 | 2024 | baseline | 259 | 4.2471 |
| W2 | 2024 | blank | 259 | 3.8610 |
| W2 | 2024 | quality | 259 | 4.2471 |
| W2 | 2024 | values | 259 | 3.8610 |

## Interpretation and limits

Source libraries and forest fits shared; closed support selection, publication joins, raw matrices/masks, imputation, leaf-weight arithmetic and Scott candidates/CDF independently checked; rendering uses original weights after tolerance comparison
The252closed-error history, min60warmup, forest threshold180, monthly cadence and original tree/Scott parameters are unchanged.
Scenario dates, source centres and normalized historical error labels remain the original031 ones before context weighting.
Curve values retain the same sparse same5s-bucket proxy and assumed60second delay from053; receipts and security master remain uncertified.
No new source, frequency, lag, field, cap, year or threshold search follows under054. A negative result closes this bounded interaction branch.
Validation was repeatedly reused. Intervals are not adjusted for adaptive hypothesis selection.
Calendar/ATR/vintage/receipt limits remain. FinalNQ2025+closed, widths unchanged, no production activation.
