# Transformed kernel densities — v14

25 novembre 2026. 2 méthodes figées avant scores, 4 évaluations, gel a4f8f8f71c2ce784281fb7633bb1159a1a7f325e.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| kernel_log__deviations | W1 | 1545/1551 | 37.78 | 46.23 | 17.60 | [14.38; 20.89] | -0.39 [-1.87; +1.03] |
| kernel_log__deviations | W2 | 1545/1551 | 22.44 | 33.14 | 5.35 | [4.19; 6.58] | +0.19 [-1.10; +1.55] |
| kernel_sqrt__deviations | W1 | 1545/1551 | 38.88 | 47.71 | 17.15 | [13.99; 20.37] | -0.84 [-2.51; +0.84] |
| kernel_sqrt__deviations | W2 | 1545/1551 | 24.76 | 34.36 | 4.71 | [3.55; 5.87] | -0.45 [-1.81; +0.84] |

## Comparaison aux meilleurs précédents 022

| Méthode | Cap | Δ joint pp | IC95 pp |
|---|---|---:|---|
| kernel_log__deviations | W1 | -1.16 | [-2.06; -0.32] |
| kernel_log__deviations | W2 | -0.13 | [-1.29; +1.03] |
| kernel_sqrt__deviations | W1 | -1.61 | [-2.97; -0.32] |
| kernel_sqrt__deviations | W2 | -0.77 | [-2.26; +0.58] |

## W1 — kernel_log__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 48.84 |
| 2020 | 259 | 18.15 |
| 2021 | 259 | 14.67 |
| 2022 | 258 | 5.04 |
| 2023 | 258 | 12.79 |
| 2024 | 259 | 6.18 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 22.66 %.
- État 2 : 240 séances, joint 15.00 %.
- État 3 : 929 séances, joint 16.58 %.

Extrêmes futurs seuls : 9.99 % (diagnostic distinct).

## W2 — kernel_log__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 10.47 |
| 2020 | 259 | 4.63 |
| 2021 | 259 | 4.63 |
| 2022 | 258 | 1.55 |
| 2023 | 258 | 6.98 |
| 2024 | 259 | 3.86 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 33.33 %.
- État 1 : 353 séances, joint 9.07 %.
- État 2 : 240 séances, joint 5.83 %.
- État 3 : 929 séances, joint 3.77 %.

Extrêmes futurs seuls : 2.26 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 6204 lignes et 6180 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.
