# Range and balance forest partitions — v27

25 novembre 2026. 2 méthodes figées avant scores, 4 évaluations, gel 512cb656ee1fb249795caab01c7c178f5f474e4d.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| partition_sides__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| partition_sides__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| partition_range_balance__deviations | W1 | 1545/1551 | 37.07 | 44.42 | 16.96 | [13.80; 20.18] | -1.03 [-2.39; +0.45] |
| partition_range_balance__deviations | W2 | 1545/1551 | 21.86 | 31.46 | 4.64 | [3.55; 5.74] | -0.52 [-1.81; +0.84] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| partition_sides__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| partition_sides__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| partition_range_balance__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -1.81 | [-2.90; -0.71] |
| partition_range_balance__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.29 | [-2.64; +0.06] |

## W1 — partition_sides__deviations (choix exploratoire global)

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

## W2 — partition_sides__deviations (choix exploratoire global)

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
Audit : 6204 lignes et 6180 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Représentation face au contrôle exact

Les nouvelles coordonnées changent la géométrie et le poids relatif des erreurs de partitionnement.
Elles ne fournissent aucune information supplémentaire ; seules des cibles de séances closes servent à apprendre.
Le support retourné reste constitué des paires H/L originales, avec leurs zéros et dépendance.
Aucune inversion des prédictions centrales en pseudo-observations. Scott022 et les caps restent inchangés.

| Cap | Zones changées | Succès gagnés / perdus | Δ joint pp | IC95 pp | TV moyenne des masses des quatre états |
|---|---:|---|---:|---|---:|
| W1 | 1073 | 24 / 52 | -1.81 | [-2.90; -0.71] | 0.031325 |
| W2 | 1323 | 29 / 33 | -0.26 | [-1.23; +0.71] | 0.031325 |

TV=demi-somme des écarts absolus entre masses conditionnelles des quatre états ; diagnostic de distribution,
pas une mesure d’amélioration ou une calibration de probabilité. Le contrôle reproduit022 exactement.
L’inversibilité des coordonnées ne rend pas la forêt invariante au changement de représentation.
Aucun poids relatif, normalisation cible ou hyperparamètre sélectionné après scores.
Toutes1551séances restent au dénominateur, absences et23cibles inconnues en échecs.
Validation répétée, IC non corrigés de sélection et limites sources/calendrier/ATR/vintages héritées.
Final2025+ fermé, aucune activation, aucun choix par année.
