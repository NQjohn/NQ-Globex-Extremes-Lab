# Distribution-sensitive forest partitions — v15

25 novembre 2026. 2 méthodes figées avant scores, 4 évaluations, gel 33999de6719bd6c792800936f502fa5fe3eaea27.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| distribution_fourier__deviations | W1 | 1545/1551 | 38.04 | 44.94 | 18.70 | [15.54; 21.99] | +0.71 [-0.77; +2.26] |
| distribution_fourier__deviations | W2 | 1545/1551 | 21.66 | 31.40 | 4.71 | [3.67; 5.80] | -0.45 [-1.81; +0.97] |
| distribution_coverage__deviations | W1 | 1545/1551 | 35.46 | 46.81 | 17.15 | [13.99; 20.44] | -0.84 [-2.32; +0.77] |
| distribution_coverage__deviations | W2 | 1545/1551 | 17.73 | 33.14 | 4.45 | [3.35; 5.54] | -0.71 [-2.13; +0.71] |

## Comparaison aux meilleurs précédents 022

| Méthode | Cap | Δ joint pp | IC95 pp |
|---|---|---:|---|
| distribution_fourier__deviations | W1 | -0.06 | [-1.10; +0.90] |
| distribution_fourier__deviations | W2 | -0.77 | [-1.87; +0.32] |
| distribution_coverage__deviations | W1 | -1.61 | [-2.84; -0.39] |
| distribution_coverage__deviations | W2 | -1.03 | [-2.26; +0.19] |

## W1 — distribution_fourier__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 49.22 |
| 2020 | 259 | 19.69 |
| 2021 | 259 | 15.06 |
| 2022 | 258 | 6.98 |
| 2023 | 258 | 13.95 |
| 2024 | 259 | 7.34 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 24.65 %.
- État 2 : 240 séances, joint 17.50 %.
- État 3 : 929 séances, joint 17.01 %.

Extrêmes futurs seuls : 10.25 % (diagnostic distinct).

## W2 — distribution_fourier__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 7.75 |
| 2020 | 259 | 3.09 |
| 2021 | 259 | 3.47 |
| 2022 | 258 | 1.55 |
| 2023 | 258 | 6.20 |
| 2024 | 259 | 6.18 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 33.33 %.
- État 1 : 353 séances, joint 8.78 %.
- État 2 : 240 séances, joint 5.00 %.
- État 3 : 929 séances, joint 3.01 %.

Extrêmes futurs seuls : 1.81 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 6204 lignes et 6180 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.
