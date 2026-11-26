# Local leave-one-out positive-severity transport — v43

26 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel ee6c4d7b677f7b056d939d8afa57b45416aa84f3.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| local_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| local_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| local_zero__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| local_zero__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| local_loo__deviations | W1 | 1545/1551 | 37.20 | 46.62 | 17.92 | [14.70; 21.34] | -0.06 [-1.55; +1.48] |
| local_loo__deviations | W2 | 1545/1551 | 21.66 | 32.17 | 4.32 | [3.22; 5.48] | -0.84 [-2.13; +0.52] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| local_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| local_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| local_zero__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| local_zero__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| local_loo__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -0.84 | [-1.61; -0.13] |
| local_loo__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.61 | [-2.77; -0.32] |

## W1 — local_baseline__deviations (choix exploratoire global)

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

## W2 — local_baseline__deviations (choix exploratoire global)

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

## Matched local transport comparisons

The zero-slope method is an exact plumbing control, not an independent experiment.
Active transport changes support positions. Historical row identities, weights and four-state masses remain fixed.
Conditioning uses the states of closed historical scenarios, never the realized state of the current session.
Positive severities use local ridge slopes estimated without the individual response being adjusted.
This exclusion concerns the numeric log-response within its historical state; original state membership and forest weights still depend on historical targets.
This does not make the original forest honest: its partitions still use historical targets.
The monthly support rows, rather than the rolling query history, define the geometry scaler and support alignment.

| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |
|---|---|---:|---:|---:|---|
| zero vs baseline | W1 | 0 / 0 | 0 | +0.0000 | [+0.0000; +0.0000] |
| loo vs zero | W1 | 14 / 27 | 1027 | -0.8382 | [-1.6119; -0.1273] |
| zero vs baseline | W2 | 0 / 0 | 0 | +0.0000 | [+0.0000; +0.0000] |
| loo vs zero | W2 | 15 / 24 | 1278 | -0.5803 | [-1.3540; +0.1934] |

## Annual joint coverage on all eligible sessions

| Cap | Year | Method | Sessions | Joint % |
|---|---|---|---:|---:|
| W1 | 2019 | baseline | 258 | 50.7752 |
| W1 | 2019 | zero | 258 | 50.7752 |
| W1 | 2019 | loo | 258 | 50.0000 |
| W1 | 2020 | baseline | 259 | 19.6911 |
| W1 | 2020 | zero | 259 | 19.6911 |
| W1 | 2020 | loo | 259 | 19.6911 |
| W1 | 2021 | baseline | 259 | 15.8301 |
| W1 | 2021 | zero | 259 | 15.8301 |
| W1 | 2021 | loo | 259 | 14.2857 |
| W1 | 2022 | baseline | 258 | 4.6512 |
| W1 | 2022 | zero | 258 | 4.6512 |
| W1 | 2022 | loo | 258 | 5.0388 |
| W1 | 2023 | baseline | 258 | 15.1163 |
| W1 | 2023 | zero | 258 | 15.1163 |
| W1 | 2023 | loo | 258 | 13.5659 |
| W1 | 2024 | baseline | 259 | 6.5637 |
| W1 | 2024 | zero | 259 | 6.5637 |
| W1 | 2024 | loo | 259 | 5.0193 |
| W2 | 2019 | baseline | 258 | 9.6899 |
| W2 | 2019 | zero | 258 | 9.6899 |
| W2 | 2019 | loo | 258 | 8.9147 |
| W2 | 2020 | baseline | 259 | 5.0193 |
| W2 | 2020 | zero | 259 | 5.0193 |
| W2 | 2020 | loo | 259 | 3.4749 |
| W2 | 2021 | baseline | 259 | 3.0888 |
| W2 | 2021 | zero | 259 | 3.0888 |
| W2 | 2021 | loo | 259 | 2.3166 |
| W2 | 2022 | baseline | 258 | 1.1628 |
| W2 | 2022 | zero | 258 | 1.1628 |
| W2 | 2022 | loo | 258 | 1.5504 |
| W2 | 2023 | baseline | 258 | 6.9767 |
| W2 | 2023 | zero | 258 | 6.9767 |
| W2 | 2023 | loo | 258 | 6.5891 |
| W2 | 2024 | baseline | 259 | 3.4749 |
| W2 | 2024 | zero | 259 | 3.4749 |
| W2 | 2024 | loo | 259 | 3.0888 |

## Transport diagnostics — distinct from primary coverage

Published queries: 1545; the same transport serves both caps.
| Diagnostic per publication | Min | Median | P95 | Max |
|---|---:|---:|---:|---:|
| Maximum absolute log shift | 0.27739 | 1.04277 | 2.44644 | 3.7903 |
| Maximum support displacement / ATR | 0.184084 | 1.05752 | 9.33059 | 78.1406 |
| Adjusted support rows | 95 | 388 | 475 | 496 |

Queries outside the support coordinate range: 47.
Whole-state numerical fallback publications: {"1": 0, "2": 0, "3": 0}.
Repeated support rows and LOO solves across publications are not independent new observations.

## Interpretation and limits

This belongs to the residual-transport family already explored in021; novelty is restricted to local weighted state-specific LOO correction preserving022state masses.
Adjusted pairs are model scenarios, not new observed historical pairs. Scott bandwidth, weighted candidate grid and severity dependence may change.
Positivity preserves the observed prefix and H>=L, but does not guarantee all physical constraints or prevent extrapolation.
Insufficient remaining LOO support leaves that point unchanged; numerical or state-changing transformations revert at the whole-state level without clipping.
All1551eligible sessions remain in the primary denominator. Missing forecasts and unknown targets fail.
Validation repeatedly reused; intervals do not adjust selection. Calendar, ATR, vintage and receipt limits remain.
FinalNQ2025+closed, W1/W2 unchanged, no production activation.
