# Signed same-contract intersession gap — v47

26 novembre 2026. 4 méthodes figées avant scores, 8 évaluations, gel 152790dc0b9945d7b06325d8e5e302d05bc90ef2.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| gap_baseline__gap_context | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| gap_baseline__gap_context | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| gap_blank__gap_context | W1 | 1545/1551 | 37.85 | 45.52 | 18.38 | [15.15; 21.54] | +0.39 [-1.03; +1.81] |
| gap_blank__gap_context | W2 | 1545/1551 | 21.41 | 32.04 | 4.77 | [3.68; 5.93] | -0.39 [-1.68; +0.90] |
| gap_quality__gap_context | W1 | 1545/1551 | 38.62 | 45.20 | 18.38 | [15.15; 21.73] | +0.39 [-1.03; +1.87] |
| gap_quality__gap_context | W2 | 1545/1551 | 21.53 | 31.91 | 4.58 | [3.48; 5.74] | -0.58 [-1.81; +0.77] |
| gap_values__gap_context | W1 | 1545/1551 | 37.78 | 46.23 | 18.63 | [15.47; 21.99] | +0.64 [-0.77; +2.06] |
| gap_values__gap_context | W2 | 1545/1551 | 21.86 | 32.50 | 5.09 | [4.00; 6.19] | -0.06 [-1.35; +1.29] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| gap_baseline__gap_context | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| gap_baseline__gap_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.29 | [-2.71; +0.13] |
| gap_blank__gap_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.39 | [-1.16; +0.39] |
| gap_blank__gap_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.42 | [-2.77; -0.06] |
| gap_quality__gap_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.39 | [-1.16; +0.45] |
| gap_quality__gap_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.61 | [-2.97; -0.26] |
| gap_values__gap_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.13 | [-1.03; +0.77] |
| gap_values__gap_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.10 | [-2.45; +0.32] |

## W1 — gap_baseline__gap_context (choix exploratoire global)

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

## W2 — gap_values__gap_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 9.69 |
| 2020 | 259 | 5.41 |
| 2021 | 259 | 3.47 |
| 2022 | 258 | 1.55 |
| 2023 | 258 | 6.59 |
| 2024 | 259 | 3.86 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 33.33 %.
- État 1 : 353 séances, joint 8.78 %.
- État 2 : 240 séances, joint 5.83 %.
- État 3 : 929 séances, joint 3.44 %.

Extrêmes futurs seuls : 2.06 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 12408 lignes et 12360 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Matched gap comparisons

The signed gap uses exact calendar-boundary bar prices on the same contract, not an official settlement.
The immediately previous open session is selected before checking its quality. No older valid session substitutes for it.
Values minus quality preserves availability, elapsed closed hours and every missingness bit.
All1551eligible sessions remain; missing forecasts and unknown targets count as failures.

| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |
|---|---|---:|---:|---:|---|
| blank vs baseline | W1 | 17 / 23 | 986 | -0.3868 | [-1.1605; +0.3868] |
| quality vs blank | W1 | 21 / 21 | 999 | +0.0000 | [-0.7737; +0.7737] |
| values vs quality | W1 | 22 / 18 | 1014 | +0.2579 | [-0.5158; +1.0316] |
| values vs baseline | W1 | 23 / 25 | 1013 | -0.1289 | [-1.0316; +0.7737] |
| blank vs baseline | W2 | 18 / 20 | 1246 | -0.1289 | [-0.8382; +0.6447] |
| quality vs blank | W2 | 18 / 21 | 1267 | -0.1934 | [-1.0316; +0.5803] |
| values vs quality | W2 | 23 / 15 | 1242 | +0.5158 | [-0.2579; +1.2895] |
| values vs baseline | W2 | 17 / 14 | 1259 | +0.1934 | [-0.4513; +0.8382] |

## Annual joint coverage on all eligible sessions

| Cap | Year | Method | Sessions | Joint % |
|---|---|---|---:|---:|
| W1 | 2019 | baseline | 258 | 50.7752 |
| W1 | 2019 | blank | 258 | 49.6124 |
| W1 | 2019 | quality | 258 | 50.0000 |
| W1 | 2019 | values | 258 | 50.0000 |
| W1 | 2020 | baseline | 259 | 19.6911 |
| W1 | 2020 | blank | 259 | 19.6911 |
| W1 | 2020 | quality | 259 | 18.9189 |
| W1 | 2020 | values | 259 | 20.0772 |
| W1 | 2021 | baseline | 259 | 15.8301 |
| W1 | 2021 | blank | 259 | 15.0579 |
| W1 | 2021 | quality | 259 | 13.8996 |
| W1 | 2021 | values | 259 | 14.6718 |
| W1 | 2022 | baseline | 258 | 4.6512 |
| W1 | 2022 | blank | 258 | 5.4264 |
| W1 | 2022 | quality | 258 | 4.6512 |
| W1 | 2022 | values | 258 | 5.8140 |
| W1 | 2023 | baseline | 258 | 15.1163 |
| W1 | 2023 | blank | 258 | 13.5659 |
| W1 | 2023 | quality | 258 | 14.3411 |
| W1 | 2023 | values | 258 | 13.5659 |
| W1 | 2024 | baseline | 259 | 6.5637 |
| W1 | 2024 | blank | 259 | 6.9498 |
| W1 | 2024 | quality | 259 | 8.4942 |
| W1 | 2024 | values | 259 | 7.7220 |
| W2 | 2019 | baseline | 258 | 9.6899 |
| W2 | 2019 | blank | 258 | 9.3023 |
| W2 | 2019 | quality | 258 | 9.6899 |
| W2 | 2019 | values | 258 | 9.6899 |
| W2 | 2020 | baseline | 259 | 5.0193 |
| W2 | 2020 | blank | 259 | 3.8610 |
| W2 | 2020 | quality | 259 | 3.8610 |
| W2 | 2020 | values | 259 | 5.4054 |
| W2 | 2021 | baseline | 259 | 3.0888 |
| W2 | 2021 | blank | 259 | 3.4749 |
| W2 | 2021 | quality | 259 | 4.2471 |
| W2 | 2021 | values | 259 | 3.4749 |
| W2 | 2022 | baseline | 258 | 1.1628 |
| W2 | 2022 | blank | 258 | 1.9380 |
| W2 | 2022 | quality | 258 | 0.7752 |
| W2 | 2022 | values | 258 | 1.5504 |
| W2 | 2023 | baseline | 258 | 6.9767 |
| W2 | 2023 | blank | 258 | 5.8140 |
| W2 | 2023 | quality | 258 | 6.5891 |
| W2 | 2023 | values | 258 | 6.5891 |
| W2 | 2024 | baseline | 259 | 3.4749 |
| W2 | 2024 | blank | 259 | 4.2471 |
| W2 | 2024 | quality | 259 | 2.3166 |
| W2 | 2024 | values | 259 | 3.8610 |

## Interpretation and limits

No gap-fill behavior or predictive improvement was assumed. After six hours the opening jump may already be absorbed by prefix prices.
No subgroup, gap threshold, source frequency, cap or rollover adjustment search is introduced.
Raw outright prices are used; no cross-roll True Range is computed and the ATR remains the inherited closed-session proxy.
Calendar exceptions remain partly certified; bar availability is a historical aggregation convention, not a receipt-time certificate.
Validation has been repeatedly consulted; temporal intervals do not correct for adaptive hypothesis selection.
FinalNQ2025+closed, W1/W2 unchanged, no production activation.
