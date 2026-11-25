# Advance macro calendar dates — v16

25 novembre 2026. 2 méthodes figées avant scores, 4 évaluations, gel 3e61b713d4dccacc8a1bd40edbae57c4f4824b6a.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| leaf_forest__advance_deviations | W1 | 1545/1551 | 33.59 | 41.91 | 16.63 | [13.47; 19.79] | -1.35 [-2.26; -0.52] |
| leaf_forest__advance_deviations | W2 | 1545/1551 | 18.31 | 28.30 | 3.80 | [2.77; 4.96] | -1.35 [-2.58; -0.06] |
| smooth_scott__advance_deviations | W1 | 1545/1551 | 37.85 | 45.33 | 18.12 | [14.96; 21.53] | +0.13 [-1.35; +1.61] |
| smooth_scott__advance_deviations | W2 | 1545/1551 | 21.79 | 31.85 | 4.45 | [3.35; 5.55] | -0.71 [-2.06; +0.71] |

## Comparaison aux meilleurs précédents 022

| Méthode | Cap | Δ joint pp | IC95 pp |
|---|---|---:|---|
| leaf_forest__advance_deviations | W1 | -2.13 | [-3.68; -0.71] |
| leaf_forest__advance_deviations | W2 | -1.68 | [-2.77; -0.64] |
| smooth_scott__advance_deviations | W1 | -0.64 | [-1.48; +0.19] |
| smooth_scott__advance_deviations | W2 | -1.03 | [-2.19; +0.13] |

## W1 — smooth_scott__advance_deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 50.39 |
| 2020 | 259 | 20.08 |
| 2021 | 259 | 13.90 |
| 2022 | 258 | 5.81 |
| 2023 | 258 | 12.02 |
| 2024 | 259 | 6.56 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 23.23 %.
- État 2 : 240 séances, joint 15.42 %.
- État 3 : 929 séances, joint 17.12 %.

Extrêmes futurs seuls : 10.32 % (diagnostic distinct).

## W2 — smooth_scott__advance_deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 9.30 |
| 2020 | 259 | 3.86 |
| 2021 | 259 | 2.32 |
| 2022 | 258 | 1.55 |
| 2023 | 258 | 5.43 |
| 2024 | 259 | 4.25 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 33.33 %.
- État 1 : 353 séances, joint 7.37 %.
- État 2 : 240 séances, joint 4.17 %.
- État 3 : 929 séances, joint 3.34 %.

Extrêmes futurs seuls : 2.00 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 6204 lignes et 6180 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Cohortes de calendrier connu à minuit

Ces cohortes utilisent les dates annoncées, pas les résultats des annonces.
Toutes les séances restent dans la métrique principale ; aucun retrait des jours macro.

| Modèle | Cap | Cohorte | Séances | Publications | HOD % | LOD % | Joint % | Δ vs022 pp | IC95 Δ pp |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| leaf_forest__advance_deviations | W1 | scheduled_BLS_today | 215 | 215 | 35.81 | 40.00 | 17.21 | +0.47 | [-2.33; +2.79] |
| leaf_forest__advance_deviations | W1 | other_known_day | 1336 | 1330 | 33.23 | 42.22 | 16.54 | -2.54 | [-4.27; -0.82] |
| leaf_forest__advance_deviations | W2 | scheduled_BLS_today | 215 | 215 | 19.53 | 24.19 | 4.65 | +0.00 | [-1.40; +1.40] |
| leaf_forest__advance_deviations | W2 | other_known_day | 1336 | 1330 | 18.11 | 28.97 | 3.67 | -1.95 | [-3.15; -0.82] |
| smooth_scott__advance_deviations | W1 | scheduled_BLS_today | 215 | 215 | 32.09 | 43.26 | 15.35 | -1.40 | [-3.72; +0.47] |
| smooth_scott__advance_deviations | W1 | other_known_day | 1336 | 1330 | 38.77 | 45.66 | 18.56 | -0.52 | [-1.50; +0.45] |
| smooth_scott__advance_deviations | W2 | scheduled_BLS_today | 215 | 215 | 22.33 | 29.30 | 3.72 | -0.93 | [-4.19; +2.33] |
| smooth_scott__advance_deviations | W2 | other_known_day | 1336 | 1330 | 21.71 | 32.26 | 4.57 | -1.05 | [-2.32; +0.22] |

Les blocs temporels des sous-cohortes suivent leur ordre de séance ; ils ne représentent
pas des blocs calendaires de jours consécutifs. Analyses secondaires exploratoires.
Disponibilité des éditions étayée par citations Census antérieures ; octets historiques exacts non certifiés.
Les features macro historiques v8 restent inchangées ; seules les dix nouvelles variables sont ajoutées.
