# Observed next-quarter NQ context in matched event buckets — v45

26 novembre 2026. 4 méthodes figées avant scores, 8 évaluations, gel 164823a9c0f7074f887eb5879db0ad2069f1cb29.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| curve_baseline__curve_context | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| curve_baseline__curve_context | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| curve_blank__curve_context | W1 | 1545/1551 | 37.91 | 45.39 | 18.31 | [15.09; 21.73] | +0.32 [-1.10; +1.81] |
| curve_blank__curve_context | W2 | 1545/1551 | 21.86 | 31.91 | 4.84 | [3.74; 5.93] | -0.32 [-1.55; +0.97] |
| curve_quality__curve_context | W1 | 1545/1551 | 38.17 | 45.84 | 18.44 | [15.15; 21.92] | +0.45 [-0.97; +1.87] |
| curve_quality__curve_context | W2 | 1545/1551 | 21.73 | 32.24 | 4.71 | [3.55; 5.87] | -0.45 [-1.81; +0.97] |
| curve_values__curve_context | W1 | 1545/1551 | 38.17 | 45.52 | 18.38 | [15.09; 21.73] | +0.39 [-0.97; +1.74] |
| curve_values__curve_context | W2 | 1545/1551 | 22.37 | 32.56 | 5.48 | [4.32; 6.71] | +0.32 [-1.03; +1.74] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| curve_baseline__curve_context | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| curve_baseline__curve_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| curve_blank__curve_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.45 | [-1.16; +0.26] |
| curve_blank__curve_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.10 | [-2.39; +0.19] |
| curve_quality__curve_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.32 | [-1.10; +0.45] |
| curve_quality__curve_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.23 | [-2.64; +0.19] |
| curve_values__curve_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.39 | [-1.29; +0.45] |
| curve_values__curve_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.45 | [-1.81; +0.97] |

## W1 — curve_baseline__curve_context (choix exploratoire global)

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

## W2 — curve_values__curve_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 10.47 |
| 2020 | 259 | 4.63 |
| 2021 | 259 | 5.02 |
| 2022 | 258 | 1.16 |
| 2023 | 258 | 6.59 |
| 2024 | 259 | 5.02 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 33.33 %.
- État 1 : 353 séances, joint 9.35 %.
- État 2 : 240 séances, joint 5.83 %.
- État 3 : 929 séances, joint 3.88 %.

Extrêmes futurs seuls : 2.32 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 12408 lignes et 12360 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Matched next-quarter context comparisons

Values minus quality retains the flag, aligned-record fraction, bucket age and complete missingness pattern.
Four value inputs are last/mean/change of next-close minus front-close, divided by known ATR, and the log-volume ratio on those same observed5m records.
The front close comes from its native5s bucket containing the next contract last OHLCV1s record timestamp.
No synchronous quote, full-prefix volume, aggressor flow, fair value or sentiment measurement is claimed.
Context is available on 1543 of1551validation sessions; unavailable reasons: {"next_absent": 8}.
Missing context uses original imputation and does not omit publications.

| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |
|---|---|---:|---:|---:|---|
| blank vs baseline | W1 | 13 / 20 | 1007 | -0.4513 | [-1.1605; +0.2579] |
| quality vs blank | W1 | 20 / 18 | 1015 | +0.1289 | [-0.6447; +0.9026] |
| values vs quality | W1 | 19 / 20 | 1009 | -0.0645 | [-0.8382; +0.7092] |
| values vs baseline | W1 | 20 / 26 | 1015 | -0.3868 | [-1.2895; +0.4513] |
| blank vs baseline | W2 | 17 / 18 | 1259 | -0.0645 | [-0.7737; +0.6447] |
| quality vs blank | W2 | 19 / 21 | 1277 | -0.1289 | [-0.9026; +0.6447] |
| values vs quality | W2 | 23 / 11 | 1281 | +0.7737 | [+0.0000; +1.4829] |
| values vs baseline | W2 | 28 / 19 | 1268 | +0.5803 | [-0.2579; +1.4184] |

## Annual joint coverage on all eligible sessions

| Cap | Year | Method | Sessions | Joint % |
|---|---|---|---:|---:|
| W1 | 2019 | baseline | 258 | 50.7752 |
| W1 | 2019 | blank | 258 | 50.7752 |
| W1 | 2019 | quality | 258 | 50.3876 |
| W1 | 2019 | values | 258 | 50.3876 |
| W1 | 2020 | baseline | 259 | 19.6911 |
| W1 | 2020 | blank | 259 | 18.9189 |
| W1 | 2020 | quality | 259 | 18.9189 |
| W1 | 2020 | values | 259 | 20.4633 |
| W1 | 2021 | baseline | 259 | 15.8301 |
| W1 | 2021 | blank | 259 | 15.4440 |
| W1 | 2021 | quality | 259 | 15.8301 |
| W1 | 2021 | values | 259 | 15.4440 |
| W1 | 2022 | baseline | 258 | 4.6512 |
| W1 | 2022 | blank | 258 | 5.4264 |
| W1 | 2022 | quality | 258 | 4.6512 |
| W1 | 2022 | values | 258 | 5.0388 |
| W1 | 2023 | baseline | 258 | 15.1163 |
| W1 | 2023 | blank | 258 | 12.4031 |
| W1 | 2023 | quality | 258 | 14.3411 |
| W1 | 2023 | values | 258 | 12.7907 |
| W1 | 2024 | baseline | 259 | 6.5637 |
| W1 | 2024 | blank | 259 | 6.9498 |
| W1 | 2024 | quality | 259 | 6.5637 |
| W1 | 2024 | values | 259 | 6.1776 |
| W2 | 2019 | baseline | 258 | 9.6899 |
| W2 | 2019 | blank | 258 | 9.6899 |
| W2 | 2019 | quality | 258 | 8.5271 |
| W2 | 2019 | values | 258 | 10.4651 |
| W2 | 2020 | baseline | 259 | 5.0193 |
| W2 | 2020 | blank | 259 | 4.6332 |
| W2 | 2020 | quality | 259 | 4.2471 |
| W2 | 2020 | values | 259 | 4.6332 |
| W2 | 2021 | baseline | 259 | 3.0888 |
| W2 | 2021 | blank | 259 | 3.8610 |
| W2 | 2021 | quality | 259 | 3.8610 |
| W2 | 2021 | values | 259 | 5.0193 |
| W2 | 2022 | baseline | 258 | 1.1628 |
| W2 | 2022 | blank | 258 | 1.5504 |
| W2 | 2022 | quality | 258 | 0.7752 |
| W2 | 2022 | values | 258 | 1.1628 |
| W2 | 2023 | baseline | 258 | 6.9767 |
| W2 | 2023 | blank | 258 | 5.0388 |
| W2 | 2023 | quality | 258 | 6.5891 |
| W2 | 2023 | values | 258 | 6.5891 |
| W2 | 2024 | baseline | 259 | 3.4749 |
| W2 | 2024 | blank | 259 | 4.2471 |
| W2 | 2024 | quality | 259 | 4.2471 |
| W2 | 2024 | values | 259 | 5.0193 |

## Source interpretation and limits

Metadata feasibility preceded any new source-value analysis. Raw5m close-event skew had median95seconds, so it was not treated as synchronous.
The chosen same5s bucket limits observational timing mismatch under the source aggregation convention; actual last-trade and receipt times remain unknown.
Both5m records and front5s bucket must be closed plus a fixed60second assumed delivery lag. This is not receipt certification.
No missing bars are filled or treated as zero trades. Mean and volume ratio describe observed alignable records, not an unobserved complete prefix.
The next-quarter label uses the existing as_of-relative expiry parser, not a certified security master. Ambiguous aliases or duplicates produce missing context.
Prices are raw unadjusted outrights. No cross-roll TR, return adjustment, new ATR or target-calendar change is introduced.
All1551sessions remain in the primary denominator; missing forecasts and unknown targets fail.
Repeated validation and unadjusted intervals do not provide independent confirmation. Calendar/ATR/vintage/receipt limits remain.
FinalNQ2025+closed, W1/W2 unchanged, no production activation.
