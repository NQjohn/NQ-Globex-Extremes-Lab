# Bounded temporal optimizer-budget follow-up — v37

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel e8bd3cd0be98e0b43e07328b3f02f703cc015ccd.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| budget_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| budget_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| budget_chronological__deviations | W1 | 1545/1551 | 37.72 | 43.58 | 15.28 | [12.19; 18.51] | -2.71 [-4.51; -0.84] |
| budget_chronological__deviations | W2 | 1545/1551 | 14.83 | 31.66 | 4.26 | [3.16; 5.35] | -0.90 [-2.19; +0.52] |
| budget_permuted__deviations | W1 | 1545/1551 | 36.56 | 44.17 | 15.09 | [11.86; 18.38] | -2.90 [-4.51; -1.22] |
| budget_permuted__deviations | W2 | 1545/1551 | 14.25 | 30.69 | 3.80 | [2.77; 4.90] | -1.35 [-2.58; +0.00] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| budget_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| budget_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| budget_chronological__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -3.48 | [-5.22; -1.87] |
| budget_chronological__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.68 | [-3.09; -0.26] |
| budget_permuted__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -3.68 | [-5.22; -2.32] |
| budget_permuted__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -2.13 | [-3.48; -0.77] |

## W1 — budget_baseline__deviations (choix exploratoire global)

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

## W2 — budget_baseline__deviations (choix exploratoire global)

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

## Paired comparison with immutable 200-iteration controls

Only maxiter changes from 200 to 2000; no warm start, multistart or validation-selected extension.
The original 200-iteration models are not refitted. Training-risk changes do not replace joint coverage.
Active scores remain uncalibrated, not density masses.

| Method | Cap | Gained / lost successes | Joint delta pp | CI95 pp |
|---|---|---|---:|---|
| chronological | W1 | 0 / 0 | +0.0000 | [+0.0000; +0.0000] |
| chronological | W2 | 0 / 0 | +0.0000 | [+0.0000; +0.0000] |
| permuted | W1 | 0 / 1 | -0.0645 | [-0.1934; +0.0000] |
| permuted | W2 | 0 / 0 | +0.0000 | [+0.0000; +0.0000] |

## Training objective diagnostics

| Method | Cap | Compared fits | Lower / equal / higher objective | Median objective delta | Reported success 200 / 2000 | Function evaluations 200 / 2000 |
|---|---|---:|---|---:|---|---|
| chronological | W1 | 72 | 64 / 8 / 0 | -4.2493326e-06 | 7 / 72 | 15132 / 23182 |
| chronological | W2 | 72 | 13 / 59 / 0 | +0 | 58 / 72 | 12804 / 13174 |
| permuted | W1 | 72 | 65 / 7 / 0 | -3.5379594e-06 | 7 / 72 | 14958 / 21508 |
| permuted | W2 | 72 | 20 / 52 / 0 | +0 | 49 / 72 | 13101 / 13733 |

Roundoff tolerance: 1e-9*(1+abs(objective200)); descriptive only, not a model-selection rule.
Reported optimizer success is not a global-optimum certificate. Other unchanged limits can stop fits.
Audit: EXP-20261125-045_BUDGET_VERIFICATION.json. Natural controls are the original already-successful fits.
All 1551 sessions retained; missing forecasts and unknown targets fail. No further budget extension under 045.
Validation repeatedly reused; intervals do not correct selection. Final 2025+ closed, caps unchanged, no production.

Results finalized after the 2026-11-26 interruption: the missing process handle and incomplete journal pair were recorded.
Same frozen config resumed; five pre-existing journals retained identical hashes. Only the incomplete method was reproduced.
The reporting script gained this interruption note after scores; models and configuration were unchanged.
