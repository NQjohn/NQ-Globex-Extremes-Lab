# Observed OHLCV1s record activity — v48

26 novembre 2026. 4 méthodes figées avant scores, 8 évaluations, gel 80bb33f55ef19db66d30a4f2a73c18aa6fa33e3f.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| activity_baseline__activity_context | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| activity_baseline__activity_context | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| activity_blank__activity_context | W1 | 1545/1551 | 37.91 | 45.65 | 18.18 | [15.02; 21.41] | +0.19 [-1.10; +1.55] |
| activity_blank__activity_context | W2 | 1545/1551 | 21.08 | 32.17 | 4.45 | [3.35; 5.54] | -0.71 [-2.00; +0.64] |
| activity_quality__activity_context | W1 | 1545/1551 | 37.91 | 45.65 | 18.18 | [15.02; 21.41] | +0.19 [-1.10; +1.55] |
| activity_quality__activity_context | W2 | 1545/1551 | 21.08 | 32.17 | 4.45 | [3.35; 5.54] | -0.71 [-2.00; +0.64] |
| activity_values__activity_context | W1 | 1545/1551 | 38.17 | 45.78 | 18.12 | [14.96; 21.41] | +0.13 [-1.29; +1.55] |
| activity_values__activity_context | W2 | 1545/1551 | 21.02 | 31.59 | 4.58 | [3.48; 5.61] | -0.58 [-1.87; +0.77] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| activity_baseline__activity_context | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| activity_baseline__activity_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.29 | [-2.71; +0.13] |
| activity_blank__activity_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.58 | [-1.42; +0.26] |
| activity_blank__activity_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.74 | [-3.16; -0.39] |
| activity_quality__activity_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.58 | [-1.42; +0.26] |
| activity_quality__activity_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.74 | [-3.16; -0.39] |
| activity_values__activity_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.64 | [-1.55; +0.26] |
| activity_values__activity_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.61 | [-2.97; -0.26] |

## W1 — activity_baseline__activity_context (choix exploratoire global)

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

## W2 — activity_baseline__activity_context (choix exploratoire global)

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
Audit : 12408 lignes et 12360 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Matched record-activity comparisons

These are retained OHLCV1s record counts, not transactions, aggressor flow, quotes or certified unique seconds.
A complete72-bar prefix is required for mean activity and temporal concentration. Absent bars are never filled with zero.
Values minus quality preserves availability, observed coverage and every missingness bit.
Activity context is available on 1545/1551validation sessions. All1551 remain in every metric.
W1 is the declared priority; W2 and all annual results are also reported.

| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |
|---|---|---:|---:|---:|---|
| blank vs baseline | W1 | 15 / 24 | 993 | -0.5803 | [-1.4184; +0.2579] |
| quality vs blank | W1 | 0 / 0 | 0 | +0.0000 | [+0.0000; +0.0000] |
| values vs quality | W1 | 21 / 22 | 1001 | -0.0645 | [-0.9026; +0.7737] |
| values vs baseline | W1 | 22 / 32 | 1005 | -0.6447 | [-1.5474; +0.2579] |
| blank vs baseline | W2 | 18 / 25 | 1252 | -0.4513 | [-1.2895; +0.3868] |
| quality vs blank | W2 | 0 / 0 | 0 | +0.0000 | [+0.0000; +0.0000] |
| values vs quality | W2 | 16 / 14 | 1269 | +0.1289 | [-0.5803; +0.8382] |
| values vs baseline | W2 | 15 / 20 | 1263 | -0.3224 | [-1.0316; +0.3868] |

## Annual coverage on all eligible sessions

| Cap | Year | Method | Sessions | Joint % |
|---|---|---|---:|---:|
| W1 | 2019 | baseline | 258 | 50.7752 |
| W1 | 2019 | blank | 258 | 49.6124 |
| W1 | 2019 | quality | 258 | 49.6124 |
| W1 | 2019 | values | 258 | 48.4496 |
| W1 | 2020 | baseline | 259 | 19.6911 |
| W1 | 2020 | blank | 259 | 18.5328 |
| W1 | 2020 | quality | 259 | 18.5328 |
| W1 | 2020 | values | 259 | 18.9189 |
| W1 | 2021 | baseline | 259 | 15.8301 |
| W1 | 2021 | blank | 259 | 15.4440 |
| W1 | 2021 | quality | 259 | 15.4440 |
| W1 | 2021 | values | 259 | 14.6718 |
| W1 | 2022 | baseline | 258 | 4.6512 |
| W1 | 2022 | blank | 258 | 6.2016 |
| W1 | 2022 | quality | 258 | 6.2016 |
| W1 | 2022 | values | 258 | 6.2016 |
| W1 | 2023 | baseline | 258 | 15.1163 |
| W1 | 2023 | blank | 258 | 14.3411 |
| W1 | 2023 | quality | 258 | 14.3411 |
| W1 | 2023 | values | 258 | 13.9535 |
| W1 | 2024 | baseline | 259 | 6.5637 |
| W1 | 2024 | blank | 259 | 5.0193 |
| W1 | 2024 | quality | 259 | 5.0193 |
| W1 | 2024 | values | 259 | 6.5637 |
| W2 | 2019 | baseline | 258 | 9.6899 |
| W2 | 2019 | blank | 258 | 8.9147 |
| W2 | 2019 | quality | 258 | 8.9147 |
| W2 | 2019 | values | 258 | 9.6899 |
| W2 | 2020 | baseline | 259 | 5.0193 |
| W2 | 2020 | blank | 259 | 3.4749 |
| W2 | 2020 | quality | 259 | 3.4749 |
| W2 | 2020 | values | 259 | 3.8610 |
| W2 | 2021 | baseline | 259 | 3.0888 |
| W2 | 2021 | blank | 259 | 5.4054 |
| W2 | 2021 | quality | 259 | 5.4054 |
| W2 | 2021 | values | 259 | 3.8610 |
| W2 | 2022 | baseline | 258 | 1.1628 |
| W2 | 2022 | blank | 258 | 0.7752 |
| W2 | 2022 | quality | 258 | 0.7752 |
| W2 | 2022 | values | 258 | 1.1628 |
| W2 | 2023 | baseline | 258 | 6.9767 |
| W2 | 2023 | blank | 258 | 5.0388 |
| W2 | 2023 | quality | 258 | 5.0388 |
| W2 | 2023 | values | 258 | 5.0388 |
| W2 | 2024 | baseline | 259 | 3.4749 |
| W2 | 2024 | blank | 259 | 3.0888 |
| W2 | 2024 | quality | 259 | 3.0888 |
| W2 | 2024 | values | 259 | 3.8610 |

## Interpretation and limits

The feature builder decodes timestamps, availability, contract and record counts only. Original target and feature rows remain unchanged.
Counts can overlap information in volume and native5s coverage. A gain would not establish a causal participation mechanism or independence from027.
No window, threshold, ratio, year, cap or model-stage search follows a negative result in this branch.
Repeated validation and unadjusted temporal intervals remain exploratory. Calendar, ATR, vintage and receipt limits persist.
FinalNQ2025+closed, W1/W2 unchanged, no production activation.
