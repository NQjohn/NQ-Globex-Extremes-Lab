# Closed archived-forecast state calibration for Scott — v40

26 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel 6c89298aa9e27495dd9dea85092bf691e44cd612.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| state_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| state_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| state_bias__deviations | W1 | 1545/1551 | 37.59 | 45.78 | 18.50 | [15.34; 21.86] | +0.52 [-0.90; +1.93] |
| state_bias__deviations | W2 | 1545/1551 | 21.73 | 31.59 | 4.84 | [3.74; 6.06] | -0.32 [-1.61; +1.03] |
| state_matrix__deviations | W1 | 1545/1551 | 37.78 | 45.39 | 18.12 | [14.89; 21.47] | +0.13 [-1.35; +1.61] |
| state_matrix__deviations | W2 | 1545/1551 | 21.99 | 31.72 | 4.71 | [3.55; 5.87] | -0.45 [-1.74; +0.84] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| state_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| state_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| state_bias__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -0.26 | [-0.84; +0.32] |
| state_bias__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.10 | [-2.45; +0.19] |
| state_matrix__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -0.64 | [-1.68; +0.39] |
| state_matrix__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.23 | [-2.58; +0.13] |

## W1 — state_baseline__deviations (choix exploratoire global)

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

## W2 — state_baseline__deviations (choix exploratoire global)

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

## Matched archived-state corrections

Baseline retains original Scott. Bias-only and log-probability matrix corrections use the same 252 closed source forecasts.
The three-parameter and fifteen-parameter corrections are frozen before scores, with ridge toward identity.
One calibrator serves both caps. No current or unclosed realized state is an input.
Original pairs, dates and empirical intra-state weight ratios remain; bandwidth, effective support and weighted grid change.
States with zero original weighted mass receive no invented support. Projection can undo part of the learned correction.

| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |
|---|---|---|---:|---:|---|
| matrix vs bias | W1 | 20 / 26 | 983 | -0.3868 | [-1.2250; +0.4513] |
| bias vs baseline | W1 | 10 / 14 | 959 | -0.2579 | [-0.8382; +0.3240] |
| matrix vs baseline | W1 | 24 / 34 | 1041 | -0.6447 | [-1.6763; +0.3868] |
| matrix vs bias | W2 | 17 / 19 | 1219 | -0.1289 | [-0.8382; +0.5803] |
| bias vs baseline | W2 | 12 / 13 | 1169 | -0.0645 | [-0.7092; +0.5158] |
| matrix vs baseline | W2 | 22 / 25 | 1296 | -0.1934 | [-1.0316; +0.6447] |

## Annual coverage on all eligible sessions

| Cap | Year | Sessions | Baseline joint % | Bias joint % | Matrix joint % |
|---|---|---:|---:|---:|---:|
| W1 | 2019 | 258 | 50.7752 | 50.0000 | 49.6124 |
| W1 | 2020 | 259 | 19.6911 | 21.2355 | 19.3050 |
| W1 | 2021 | 259 | 15.8301 | 15.0579 | 15.4440 |
| W1 | 2022 | 258 | 4.6512 | 5.0388 | 6.2016 |
| W1 | 2023 | 258 | 15.1163 | 13.5659 | 12.0155 |
| W1 | 2024 | 259 | 6.5637 | 6.1776 | 6.1776 |
| W2 | 2019 | 258 | 9.6899 | 9.3023 | 10.0775 |
| W2 | 2020 | 259 | 5.0193 | 4.2471 | 4.2471 |
| W2 | 2021 | 259 | 3.0888 | 4.6332 | 3.8610 |
| W2 | 2022 | 258 | 1.1628 | 1.5504 | 2.3256 |
| W2 | 2023 | 258 | 6.9767 | 6.2016 | 5.0388 |
| W2 | 2024 | 259 | 3.4749 | 3.0888 | 2.7027 |

## State diagnostics — 1528 known targets, distinct from primary 1551

| Correction | Stage | Known sessions | Brier multiclass | Log-loss |
|---|---|---:|---:|---:|
| bias | raw | 1528 | 0.51516226 | 0.88995439 |
| bias | unprojected | 1528 | 0.51484405 | 0.89063244 |
| bias | projected | 1528 | 0.51484405 | 0.89063244 |
| matrix | raw | 1528 | 0.51516226 | 0.88995439 |
| matrix | unprojected | 1528 | 0.51807731 | 0.90510748 |
| matrix | projected | 1528 | 0.51807731 | 0.90510747 |

The state-score table is a diagnostic on known labels, not a replacement coverage denominator.
An unsupported realized state does not necessarily imply a zone miss: a finite interval can include its boundary.
See audit counts for unsupported realized states, covered cases and removed probability mass.

## Numerical diagnostics

| Correction | Monthly fits | Reported success | Finite nonconverged | Iterations min / median / max | Fallback publications |
|---|---:|---:|---:|---|---:|
| bias | 72 | 72 | 0 | 5 / 7 / 8 | 0 |
| matrix | 72 | 72 | 0 | 31 / 45 / 99 | 0 |

## Source archive and interpretation

Archive: 2065 rows; 434 generated pre-2019 probabilities, then immutable 022 validation probabilities.
Missing forecasts remain absent. Labels and features/ATR availability are separate; no raw prices or zones are exported in the private source archive.
Forecast and label timing are nominal assumptions, not certified historical receipts.
Audit: EXP-20261126-048_STATE_VERIFICATION.json. Shared calibration fitting and Scott selection are disclosed; source selection, probability transforms and CDF checked separately.
Baseline state scores were already useful; this is not evidence that they were grossly miscalibrated.
All 1551 eligible sessions retained; missing forecasts and 23 unknown targets fail. No correction chosen or retuned after scores.
Validation repeatedly reused; intervals do not correct selection. Calendar/ATR/vintage/receipt limits remain.
Final 2025+ closed; caps unchanged; no production activation.
