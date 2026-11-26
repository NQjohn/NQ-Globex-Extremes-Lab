# Last closed session variance shares — v42

26 novembre 2026. 4 méthodes figées avant scores, 8 évaluations, gel a575613260c5acc8180e6d1d1cd9f22341fcb20c.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| phase_baseline__prior_context | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| phase_baseline__prior_context | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| phase_blank__prior_context | W1 | 1545/1551 | 37.91 | 45.65 | 18.18 | [15.02; 21.41] | +0.19 [-1.10; +1.55] |
| phase_blank__prior_context | W2 | 1545/1551 | 21.08 | 32.17 | 4.45 | [3.35; 5.54] | -0.71 [-2.00; +0.64] |
| phase_availability__prior_context | W1 | 1545/1551 | 38.23 | 45.91 | 18.38 | [15.09; 21.79] | +0.39 [-1.03; +1.87] |
| phase_availability__prior_context | W2 | 1545/1551 | 21.47 | 31.98 | 4.71 | [3.68; 5.74] | -0.45 [-1.74; +0.90] |
| phase_values__prior_context | W1 | 1545/1551 | 37.20 | 45.52 | 17.99 | [14.76; 21.34] | +0.00 [-1.42; +1.35] |
| phase_values__prior_context | W2 | 1545/1551 | 22.18 | 31.85 | 5.03 | [3.93; 6.13] | -0.13 [-1.42; +1.23] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| phase_baseline__prior_context | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| phase_baseline__prior_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| phase_blank__prior_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.58 | [-1.42; +0.26] |
| phase_blank__prior_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.48 | [-2.77; -0.19] |
| phase_availability__prior_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.39 | [-1.29; +0.52] |
| phase_availability__prior_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.23 | [-2.45; +0.06] |
| phase_values__prior_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.77 | [-1.61; +0.00] |
| phase_values__prior_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.90 | [-2.26; +0.45] |

## W1 — phase_baseline__prior_context (choix exploratoire global)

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

## W2 — phase_values__prior_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 9.30 |
| 2020 | 259 | 4.25 |
| 2021 | 259 | 3.86 |
| 2022 | 258 | 1.94 |
| 2023 | 258 | 5.43 |
| 2024 | 259 | 5.41 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 7.93 %.
- État 2 : 240 séances, joint 5.00 %.
- État 3 : 929 séances, joint 3.77 %.

Extrêmes futurs seuls : 2.26 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 12408 lignes et 12360 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Matched phase-profile comparisons

The main contrast values minus availability preserves source missingness and model dimension.
Blank minus baseline measures the effect of added blank columns; availability minus blank adds source availability.
Availability minus blank changes the explicit flag and the three missing-value indicators carrying that same availability information; it is not a flag-only coefficient test.
Three shares describe the last closed session, normalized by its total realized variance. The remaining share is implicit.
The new context is available on 1506 of 1551 eligible validation sessions; missing context uses the original imputation and does not omit publications.
Context missing reasons on this same validation denominator: {"prior_contract_mismatch": 24, "prior_training_invalid": 21}.
No current-session target or completed midnight-start bar is an input.

| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |
|---|---|---:|---:|---:|---|
| blank vs baseline | W1 | 15 / 24 | 993 | -0.5803 | [-1.4184; +0.2579] |
| availability vs blank | W1 | 24 / 21 | 998 | +0.1934 | [-0.6447; +1.0316] |
| values vs availability | W1 | 17 / 23 | 1012 | -0.3868 | [-1.1622; +0.3868] |
| values vs baseline | W1 | 14 / 26 | 1001 | -0.7737 | [-1.6119; +0.0000] |
| blank vs baseline | W2 | 18 / 25 | 1252 | -0.4513 | [-1.2895; +0.3868] |
| availability vs blank | W2 | 17 / 13 | 1277 | +0.2579 | [-0.4513; +0.9671] |
| values vs availability | W2 | 19 / 14 | 1270 | +0.3224 | [-0.3868; +1.0316] |
| values vs baseline | W2 | 22 / 20 | 1246 | +0.1289 | [-0.7092; +0.9671] |

## Annual joint coverage on all eligible sessions

| Cap | Year | Method | Sessions | Joint % |
|---|---|---|---:|---:|
| W1 | 2019 | baseline | 258 | 50.7752 |
| W1 | 2019 | blank | 258 | 49.6124 |
| W1 | 2019 | availability | 258 | 50.7752 |
| W1 | 2019 | values | 258 | 50.0000 |
| W1 | 2020 | baseline | 259 | 19.6911 |
| W1 | 2020 | blank | 259 | 18.5328 |
| W1 | 2020 | availability | 259 | 18.9189 |
| W1 | 2020 | values | 259 | 17.3745 |
| W1 | 2021 | baseline | 259 | 15.8301 |
| W1 | 2021 | blank | 259 | 15.4440 |
| W1 | 2021 | availability | 259 | 14.6718 |
| W1 | 2021 | values | 259 | 15.0579 |
| W1 | 2022 | baseline | 258 | 4.6512 |
| W1 | 2022 | blank | 258 | 6.2016 |
| W1 | 2022 | availability | 258 | 5.4264 |
| W1 | 2022 | values | 258 | 5.0388 |
| W1 | 2023 | baseline | 258 | 15.1163 |
| W1 | 2023 | blank | 258 | 14.3411 |
| W1 | 2023 | availability | 258 | 13.1783 |
| W1 | 2023 | values | 258 | 13.5659 |
| W1 | 2024 | baseline | 259 | 6.5637 |
| W1 | 2024 | blank | 259 | 5.0193 |
| W1 | 2024 | availability | 259 | 7.3359 |
| W1 | 2024 | values | 259 | 6.9498 |
| W2 | 2019 | baseline | 258 | 9.6899 |
| W2 | 2019 | blank | 258 | 8.9147 |
| W2 | 2019 | availability | 258 | 8.1395 |
| W2 | 2019 | values | 258 | 9.3023 |
| W2 | 2020 | baseline | 259 | 5.0193 |
| W2 | 2020 | blank | 259 | 3.4749 |
| W2 | 2020 | availability | 259 | 5.0193 |
| W2 | 2020 | values | 259 | 4.2471 |
| W2 | 2021 | baseline | 259 | 3.0888 |
| W2 | 2021 | blank | 259 | 5.4054 |
| W2 | 2021 | availability | 259 | 5.4054 |
| W2 | 2021 | values | 259 | 3.8610 |
| W2 | 2022 | baseline | 258 | 1.1628 |
| W2 | 2022 | blank | 258 | 0.7752 |
| W2 | 2022 | availability | 258 | 0.7752 |
| W2 | 2022 | values | 258 | 1.9380 |
| W2 | 2023 | baseline | 258 | 6.9767 |
| W2 | 2023 | blank | 258 | 5.0388 |
| W2 | 2023 | availability | 258 | 4.6512 |
| W2 | 2023 | values | 258 | 5.4264 |
| W2 | 2024 | baseline | 259 | 3.4749 |
| W2 | 2024 | blank | 259 | 3.0888 |
| W2 | 2024 | availability | 259 | 4.2471 |
| W2 | 2024 | values | 259 | 5.4054 |

## Interpretation and limits

All 1551 eligible sessions remain in the primary denominator; missing forecasts and unknown targets fail.
Calendar windows and coverage checks inherit the product-calendar certification limits. These clock phases are not a claim about official cash-session trading hours.
Only the immediately previous actual calendar session may supply a profile; an invalid or different-contract source remains missing.
Source feature availability is distinct from current target eligibility. No dates are dropped or recertified.
Validation was repeatedly reused, and intervals do not correct selection. ATR, source vintages and receipt limitations remain.
Final NQ2025+ closed, widths unchanged, no production activation.
