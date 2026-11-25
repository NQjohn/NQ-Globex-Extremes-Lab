# Honest density and residual transport — v11

25 novembre 2026. 6 méthodes figées avant scores, 12 évaluations, gel 116d9b6f82aaa9b277cf0b6ce3c7667b9048405b.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| honest_atr__deviations | W1 | 1545/1551 | 33.46 | 45.71 | 15.73 | [12.57; 19.02] | -2.26 [-3.80; -0.64] |
| honest_atr__deviations | W2 | 1545/1551 | 17.79 | 31.66 | 3.93 | [2.90; 5.09] | -1.23 [-2.58; +0.19] |
| honest_points__deviations | W1 | 1545/1551 | 42.49 | 48.87 | 15.41 | [12.25; 18.70] | -2.58 [-4.26; -0.84] |
| honest_points__deviations | W2 | 1545/1551 | 21.92 | 33.98 | 3.74 | [2.71; 4.90] | -1.42 [-2.84; -0.06] |
| honest_sqrt_points__deviations | W1 | 1545/1551 | 42.81 | 48.16 | 15.28 | [12.12; 18.57] | -2.71 [-4.39; -1.03] |
| honest_sqrt_points__deviations | W2 | 1545/1551 | 21.28 | 33.27 | 3.48 | [2.58; 4.45] | -1.68 [-2.97; -0.39] |
| transport_atr__deviations | W1 | 1545/1551 | 35.46 | 40.75 | 15.93 | [13.02; 18.96] | -2.06 [-3.80; -0.26] |
| transport_atr__deviations | W2 | 1545/1551 | 18.57 | 25.34 | 3.48 | [2.64; 4.38] | -1.68 [-2.90; -0.39] |
| transport_points__deviations | W1 | 1545/1551 | 38.43 | 44.04 | 15.60 | [12.51; 18.70] | -2.39 [-3.93; -0.77] |
| transport_points__deviations | W2 | 1545/1551 | 16.57 | 25.47 | 2.77 | [1.93; 3.61] | -2.39 [-3.55; -1.22] |
| transport_sqrt_points__deviations | W1 | 1545/1551 | 36.75 | 44.55 | 16.57 | [13.28; 19.80] | -1.42 [-3.16; +0.32] |
| transport_sqrt_points__deviations | W2 | 1545/1551 | 16.70 | 31.14 | 4.32 | [3.22; 5.42] | -0.84 [-2.13; +0.39] |

## W1 — transport_sqrt_points__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 44.96 |
| 2020 | 259 | 17.76 |
| 2021 | 259 | 17.37 |
| 2022 | 258 | 5.43 |
| 2023 | 258 | 5.43 |
| 2024 | 259 | 8.49 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 33.33 %.
- État 1 : 353 séances, joint 21.53 %.
- État 2 : 240 séances, joint 11.67 %.
- État 3 : 929 séances, joint 16.25 %.

Extrêmes futurs seuls : 9.80 % (diagnostic distinct).

## W2 — transport_sqrt_points__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 8.91 |
| 2020 | 259 | 3.47 |
| 2021 | 259 | 5.02 |
| 2022 | 258 | 1.94 |
| 2023 | 258 | 2.33 |
| 2024 | 259 | 4.25 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 16.67 %.
- État 1 : 353 séances, joint 8.78 %.
- État 2 : 240 séances, joint 2.08 %.
- État 3 : 929 séances, joint 3.23 %.

Extrêmes futurs seuls : 1.93 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 18612 lignes et 18540 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.
