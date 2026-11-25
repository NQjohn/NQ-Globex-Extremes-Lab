# Ordered hourly prefix — v13

25 novembre 2026. 2 méthodes figées avant scores, 8 évaluations, gel 6fc95e4f8ed7eca1aeea76c59bc106e3f36fd51b.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| leaf_forest__hourly_compact | W1 | 1545/1551 | 33.40 | 44.75 | 17.28 | [14.25; 20.37] | -0.71 [-2.06; +0.64] |
| leaf_forest__hourly_compact | W2 | 1545/1551 | 17.15 | 29.66 | 3.74 | [2.77; 4.84] | -1.42 [-2.64; -0.13] |
| leaf_forest__hourly_deviations | W1 | 1545/1551 | 33.78 | 42.94 | 17.02 | [13.80; 20.25] | -0.97 [-1.93; -0.06] |
| leaf_forest__hourly_deviations | W2 | 1545/1551 | 17.92 | 28.95 | 4.00 | [2.90; 5.16] | -1.16 [-2.39; +0.13] |
| smooth_scott__hourly_compact | W1 | 1545/1551 | 36.62 | 46.49 | 17.79 | [14.70; 21.08] | -0.19 [-1.68; +1.35] |
| smooth_scott__hourly_compact | W2 | 1545/1551 | 21.41 | 33.27 | 5.09 | [4.00; 6.19] | -0.06 [-1.42; +1.29] |
| smooth_scott__hourly_deviations | W1 | 1545/1551 | 36.94 | 45.65 | 17.34 | [14.12; 20.50] | -0.64 [-2.00; +0.77] |
| smooth_scott__hourly_deviations | W2 | 1545/1551 | 21.47 | 32.24 | 5.03 | [3.93; 6.13] | -0.13 [-1.42; +1.29] |

## Comparaison aux meilleurs précédents 022

| Méthode | Cap | Δ joint pp | IC95 pp |
|---|---|---:|---|
| leaf_forest__hourly_compact | W1 | -1.48 | [-3.03; +0.06] |
| leaf_forest__hourly_compact | W2 | -1.74 | [-2.84; -0.64] |
| leaf_forest__hourly_deviations | W1 | -1.74 | [-3.16; -0.45] |
| leaf_forest__hourly_deviations | W2 | -1.48 | [-2.71; -0.26] |
| smooth_scott__hourly_compact | W1 | -0.97 | [-2.26; +0.26] |
| smooth_scott__hourly_compact | W2 | -0.39 | [-1.61; +0.78] |
| smooth_scott__hourly_deviations | W1 | -1.42 | [-2.39; -0.39] |
| smooth_scott__hourly_deviations | W2 | -0.45 | [-1.68; +0.77] |

## W1 — smooth_scott__hourly_compact (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 49.22 |
| 2020 | 259 | 16.99 |
| 2021 | 259 | 14.67 |
| 2022 | 258 | 6.20 |
| 2023 | 258 | 13.57 |
| 2024 | 259 | 6.18 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 66.67 %.
- État 1 : 353 séances, joint 25.21 %.
- État 2 : 240 séances, joint 18.33 %.
- État 3 : 929 séances, joint 14.96 %.

Extrêmes futurs seuls : 9.03 % (diagnostic distinct).

## W2 — smooth_scott__hourly_compact (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 8.53 |
| 2020 | 259 | 3.47 |
| 2021 | 259 | 6.18 |
| 2022 | 258 | 2.33 |
| 2023 | 258 | 5.81 |
| 2024 | 259 | 4.25 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 9.92 %.
- État 2 : 240 séances, joint 5.42 %.
- État 3 : 929 séances, joint 3.01 %.

Extrêmes futurs seuls : 1.81 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 12408 lignes et 12360 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.
