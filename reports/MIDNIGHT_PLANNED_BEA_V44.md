# Initial planned GDP and Personal Income/Outlays dates — v44

26 novembre 2026. 4 méthodes figées avant scores, 8 évaluations, gel fe4a697d21683d49cd693946e148e7ba19dd9a37.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| bea_baseline__planned_context | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| bea_baseline__planned_context | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| bea_blank__planned_context | W1 | 1545/1551 | 37.91 | 45.39 | 18.31 | [15.09; 21.73] | +0.32 [-1.10; +1.81] |
| bea_blank__planned_context | W2 | 1545/1551 | 21.86 | 31.91 | 4.84 | [3.74; 5.93] | -0.32 [-1.55; +0.97] |
| bea_availability__planned_context | W1 | 1545/1551 | 37.78 | 46.16 | 18.25 | [15.02; 21.54] | +0.26 [-1.16; +1.74] |
| bea_availability__planned_context | W2 | 1545/1551 | 21.60 | 31.72 | 4.26 | [3.29; 5.29] | -0.90 [-2.19; +0.52] |
| bea_calendar__planned_context | W1 | 1545/1551 | 37.46 | 46.62 | 18.50 | [15.21; 21.92] | +0.52 [-0.90; +1.94] |
| bea_calendar__planned_context | W2 | 1545/1551 | 21.08 | 32.56 | 4.64 | [3.61; 5.74] | -0.52 [-1.87; +0.90] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| bea_baseline__planned_context | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| bea_baseline__planned_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| bea_blank__planned_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.45 | [-1.16; +0.26] |
| bea_blank__planned_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.10 | [-2.39; +0.19] |
| bea_availability__planned_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.52 | [-1.35; +0.32] |
| bea_availability__planned_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.68 | [-2.97; -0.32] |
| bea_calendar__planned_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.26 | [-1.10; +0.58] |
| bea_calendar__planned_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.29 | [-2.58; +0.00] |

## W1 — bea_baseline__planned_context (choix exploratoire global)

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

## W2 — bea_baseline__planned_context (choix exploratoire global)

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

## Matched planned-calendar comparisons

The main contrast calendar minus availability retains all seven columns and their complete missingness pattern.
Availability minus blank adds source-year and boundary-direction missingness information, not just a single availability flag.
Unknown editions remain missing; a known edition can also have no prior or next event within its own year.
An initial plan is usable on 775 of 1551 validation sessions. Missing calendar context does not omit forecasts.
PIO is the exact source family Personal Income and Outlays, not an invented PCE price series.
No GDP/PIO values, surprises, actual reschedules or intraday release times enter the model.

| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |
|---|---|---:|---:|---:|---|
| blank vs baseline | W1 | 13 / 20 | 1007 | -0.4513 | [-1.1605; +0.2579] |
| availability vs blank | W1 | 23 / 24 | 1006 | -0.0645 | [-0.8382; +0.7092] |
| calendar vs availability | W1 | 27 / 23 | 998 | +0.2579 | [-0.5803; +1.0961] |
| calendar vs baseline | W1 | 20 / 24 | 1009 | -0.2579 | [-1.0961; +0.5803] |
| blank vs baseline | W2 | 17 / 18 | 1259 | -0.0645 | [-0.7737; +0.6447] |
| availability vs blank | W2 | 21 / 30 | 1261 | -0.5803 | [-1.4829; +0.3224] |
| calendar vs availability | W2 | 20 / 14 | 1250 | +0.3868 | [-0.3224; +1.0961] |
| calendar vs baseline | W2 | 17 / 21 | 1262 | -0.2579 | [-1.0316; +0.4513] |

## Annual joint coverage on all eligible sessions

| Cap | Year | Method | Sessions | Joint % |
|---|---|---|---:|---:|
| W1 | 2019 | baseline | 258 | 50.7752 |
| W1 | 2019 | blank | 258 | 50.7752 |
| W1 | 2019 | availability | 258 | 50.0000 |
| W1 | 2019 | calendar | 258 | 50.7752 |
| W1 | 2020 | baseline | 259 | 19.6911 |
| W1 | 2020 | blank | 259 | 18.9189 |
| W1 | 2020 | availability | 259 | 20.4633 |
| W1 | 2020 | calendar | 259 | 20.8494 |
| W1 | 2021 | baseline | 259 | 15.8301 |
| W1 | 2021 | blank | 259 | 15.4440 |
| W1 | 2021 | availability | 259 | 15.4440 |
| W1 | 2021 | calendar | 259 | 15.4440 |
| W1 | 2022 | baseline | 258 | 4.6512 |
| W1 | 2022 | blank | 258 | 5.4264 |
| W1 | 2022 | availability | 258 | 4.6512 |
| W1 | 2022 | calendar | 258 | 5.0388 |
| W1 | 2023 | baseline | 258 | 15.1163 |
| W1 | 2023 | blank | 258 | 12.4031 |
| W1 | 2023 | availability | 258 | 12.4031 |
| W1 | 2023 | calendar | 258 | 12.4031 |
| W1 | 2024 | baseline | 259 | 6.5637 |
| W1 | 2024 | blank | 259 | 6.9498 |
| W1 | 2024 | availability | 259 | 6.5637 |
| W1 | 2024 | calendar | 259 | 6.5637 |
| W2 | 2019 | baseline | 258 | 9.6899 |
| W2 | 2019 | blank | 258 | 9.6899 |
| W2 | 2019 | availability | 258 | 7.3643 |
| W2 | 2019 | calendar | 258 | 8.9147 |
| W2 | 2020 | baseline | 259 | 5.0193 |
| W2 | 2020 | blank | 259 | 4.6332 |
| W2 | 2020 | availability | 259 | 4.2471 |
| W2 | 2020 | calendar | 259 | 5.0193 |
| W2 | 2021 | baseline | 259 | 3.0888 |
| W2 | 2021 | blank | 259 | 3.8610 |
| W2 | 2021 | availability | 259 | 4.6332 |
| W2 | 2021 | calendar | 259 | 3.4749 |
| W2 | 2022 | baseline | 258 | 1.1628 |
| W2 | 2022 | blank | 258 | 1.5504 |
| W2 | 2022 | availability | 258 | 0.3876 |
| W2 | 2022 | calendar | 258 | 0.3876 |
| W2 | 2023 | baseline | 258 | 6.9767 |
| W2 | 2023 | blank | 258 | 5.0388 |
| W2 | 2023 | availability | 258 | 5.0388 |
| W2 | 2023 | calendar | 258 | 5.4264 |
| W2 | 2024 | baseline | 259 | 3.4749 |
| W2 | 2024 | blank | 259 | 4.2471 |
| W2 | 2024 | availability | 259 | 3.8610 |
| W2 | 2024 | calendar | 259 | 4.6332 |

## Source identity and limits

- Initial [2019 OMB plan](https://trumpwhitehouse.archives.gov/wp-content/uploads/2018/09/pfei_schedule_releasedates_2019.pdf), page3; local SHA 53cf62915b240ab4daee731ee0bebf48587124709e0c514b2e1bcf49ddd5c42e.
- Initial [2021 OMB plan](https://trumpwhitehouse.archives.gov/wp-content/uploads/2020/09/pfei_schedule_release_dates_2021.pdf), page3; local SHA f26ef237fc9ce0ab0e6d72f5ceabe6fc3dbd3a11707e177d2771104acb7a1d72.
- Initial [2022 OMB plan](https://bidenwhitehouse.archives.gov/wp-content/uploads/2021/09/pfei_schedule_release_dates_2022.pdf), page3; local SHA 9eee0f10aeb3c2727ace0d090755b9f5261f3c86d18e3ce4a1e01f5b6e68e0c2.

All72dates independently checked against complete rendered page3 tables. Empty months and two-date months are preserved.
The conservative knowledge date is January1 New York under the existing publication evidence; exact historical PDF bytes remain uncertified.
These initial plans can differ from actual releases, especially during the2019shutdown. No claim of a fully revised as-of calendar is made.
All1551eligible sessions remain in the primary denominator. Missing forecasts and unknown targets fail.
Validation repeatedly reused; intervals do not correct selection. Calendar/ATR/vintage/receipt limits remain.
FinalNQ2025+closed, widths unchanged, no production activation.
