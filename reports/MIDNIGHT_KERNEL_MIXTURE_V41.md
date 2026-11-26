# Separate-kernel archived likelihood mixture — v41

26 novembre 2026. 4 méthodes figées avant scores, 8 évaluations, gel 6f158e0cb50ae509b9955f22d1aa2751763667f6.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| mixture_reference__mixture_context | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| mixture_reference__mixture_context | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| mixture_native__mixture_context | W1 | 1545/1551 | 37.07 | 45.39 | 16.89 | [13.73; 20.25] | -1.10 [-2.71; +0.58] |
| mixture_native__mixture_context | W2 | 1545/1551 | 21.92 | 32.88 | 5.54 | [4.32; 6.77] | +0.39 [-1.03; +1.87] |
| mixture_fixed__mixture_context | W1 | 1545/1551 | 37.27 | 45.58 | 17.60 | [14.44; 21.02] | -0.39 [-1.93; +1.16] |
| mixture_fixed__mixture_context | W2 | 1545/1551 | 21.86 | 32.43 | 5.22 | [4.06; 6.32] | +0.06 [-1.29; +1.55] |
| mixture_learned__mixture_context | W1 | 1545/1551 | 37.40 | 45.45 | 17.28 | [14.12; 20.57] | -0.71 [-2.19; +0.71] |
| mixture_learned__mixture_context | W2 | 1545/1551 | 21.60 | 32.43 | 5.29 | [4.19; 6.38] | +0.13 [-1.16; +1.61] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| mixture_reference__mixture_context | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| mixture_reference__mixture_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| mixture_native__mixture_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.87 | [-3.16; -0.58] |
| mixture_native__mixture_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.39 | [-1.74; +0.90] |
| mixture_fixed__mixture_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.16 | [-2.06; -0.32] |
| mixture_fixed__mixture_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.71 | [-2.00; +0.52] |
| mixture_learned__mixture_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.48 | [-2.45; -0.64] |
| mixture_learned__mixture_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.64 | [-1.87; +0.58] |

## W1 — mixture_reference__mixture_context (choix exploratoire global)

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

## W2 — mixture_native__mixture_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 10.47 |
| 2020 | 259 | 6.18 |
| 2021 | 259 | 3.86 |
| 2022 | 258 | 2.33 |
| 2023 | 258 | 5.81 |
| 2024 | 259 | 4.63 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 10.48 %.
- État 2 : 240 séances, joint 6.25 %.
- État 3 : 929 séances, joint 3.34 %.

Extrêmes futurs seuls : 2.00 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 12408 lignes et 12360 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Matched comparisons

Each source keeps its original weights and Scott bandwidths. Mixtures use the union of both candidate grids.
A mixture endpoint therefore need not select the original source zone. Learned versus fixed isolates the scalar weight.
The scalar is shared across caps and fitted only to closed archived source forecasts.
A better density score need not improve fixed-width coverage.

| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |
|---|---|---:|---:|---:|---|
| native vs reference | W1 | 36 / 65 | 1084 | -1.8698 | [-3.1593; -0.5803] |
| fixed vs reference | W1 | 15 / 33 | 878 | -1.1605 | [-2.0632; -0.3224] |
| learned vs fixed | W1 | 2 / 7 | 317 | -0.3224 | [-0.7092; +0.0000] |
| learned vs reference | W1 | 13 / 36 | 870 | -1.4829 | [-2.4500; -0.6447] |
| native vs reference | W2 | 40 / 30 | 1353 | +0.6447 | [-0.4529; +1.8053] |
| fixed vs reference | W2 | 21 / 16 | 1083 | +0.3224 | [-0.4513; +1.0961] |
| learned vs fixed | W2 | 5 / 4 | 367 | +0.0645 | [-0.3868; +0.4513] |
| learned vs reference | W2 | 21 / 15 | 1063 | +0.3868 | [-0.3868; +1.1605] |

## Annual joint coverage on all eligible sessions

| Cap | Year | Method | Sessions | Joint % |
|---|---|---|---:|---:|
| W1 | 2019 | reference | 258 | 50.7752 |
| W1 | 2019 | native | 258 | 48.8372 |
| W1 | 2019 | fixed | 258 | 50.0000 |
| W1 | 2019 | learned | 258 | 49.6124 |
| W1 | 2020 | reference | 259 | 19.6911 |
| W1 | 2020 | native | 259 | 17.3745 |
| W1 | 2020 | fixed | 259 | 17.7606 |
| W1 | 2020 | learned | 259 | 18.1467 |
| W1 | 2021 | reference | 259 | 15.8301 |
| W1 | 2021 | native | 259 | 13.8996 |
| W1 | 2021 | fixed | 259 | 15.4440 |
| W1 | 2021 | learned | 259 | 15.0579 |
| W1 | 2022 | reference | 258 | 4.6512 |
| W1 | 2022 | native | 258 | 3.8760 |
| W1 | 2022 | fixed | 258 | 5.8140 |
| W1 | 2022 | learned | 258 | 5.0388 |
| W1 | 2023 | reference | 258 | 15.1163 |
| W1 | 2023 | native | 258 | 11.6279 |
| W1 | 2023 | fixed | 258 | 12.7907 |
| W1 | 2023 | learned | 258 | 12.0155 |
| W1 | 2024 | reference | 259 | 6.5637 |
| W1 | 2024 | native | 259 | 5.7915 |
| W1 | 2024 | fixed | 259 | 3.8610 |
| W1 | 2024 | learned | 259 | 3.8610 |
| W2 | 2019 | reference | 258 | 9.6899 |
| W2 | 2019 | native | 258 | 10.4651 |
| W2 | 2019 | fixed | 258 | 10.4651 |
| W2 | 2019 | learned | 258 | 11.2403 |
| W2 | 2020 | reference | 259 | 5.0193 |
| W2 | 2020 | native | 259 | 6.1776 |
| W2 | 2020 | fixed | 259 | 5.4054 |
| W2 | 2020 | learned | 259 | 4.6332 |
| W2 | 2021 | reference | 259 | 3.0888 |
| W2 | 2021 | native | 259 | 3.8610 |
| W2 | 2021 | fixed | 259 | 3.0888 |
| W2 | 2021 | learned | 259 | 3.8610 |
| W2 | 2022 | reference | 258 | 1.1628 |
| W2 | 2022 | native | 258 | 2.3256 |
| W2 | 2022 | fixed | 258 | 1.1628 |
| W2 | 2022 | learned | 258 | 1.1628 |
| W2 | 2023 | reference | 258 | 6.9767 |
| W2 | 2023 | native | 258 | 5.8140 |
| W2 | 2023 | fixed | 258 | 6.5891 |
| W2 | 2023 | learned | 258 | 6.9767 |
| W2 | 2024 | reference | 259 | 3.4749 |
| W2 | 2024 | native | 259 | 4.6332 |
| W2 | 2024 | fixed | 259 | 4.6332 |
| W2 | 2024 | learned | 259 | 3.8610 |

## Interpretation and limits

Monthly fits: 72; alpha min / median / max: 0.309171 / 0.492890 / 0.905018.
Endpoint alpha=0: 0; alpha=1: 0; fallbacks: 0; reported optimizer successes: 72.
Double-zero fitting rows summed across windows: 0.
Double-zero fitting counts sum overlapping monthly windows and are not unique sessions.
Independent arithmetic audit rebuilt 6180 mixture outputs and checked 72 closed monthly fits.
Forest and optimizer replay shared; closed selection, density, objective, bandwidth, grids and CDF arithmetic independently checked
Source archive contains 2065 rows; its public manifest preserves source parity and zero-density counts.
All 1551 eligible sessions remain in the primary denominator. Missing forecasts and unknown targets fail.
Source kernels combine atomic zero extensions with continuous positive extensions on a common mixed measure.
Rows with structural zero likelihood under both sources cannot inform alpha. Their constant numerical penalty is a surrogate, not finite true log likelihood or invented support.
Finite very small likelihoods are evaluated in the log domain without clipping.
Nominal publication and closure timestamps are not certified receipt times.
Calendar, ATR and source-vintage limitations remain. Validation was repeatedly reused; intervals do not adjust for selection.
Final NQ2025+ remains closed, W1/W2 unchanged, no production activation.
