# Ordered prefix analogues with bounded time warping — v32

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel a7cef73649b176aba2d5561e0214e308b35cc331.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| sequence_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| sequence_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| sequence_aligned__deviations | W1 | 1545/1551 | 35.20 | 44.29 | 15.60 | [12.51; 18.89] | -2.39 [-4.06; -0.77] |
| sequence_aligned__deviations | W2 | 1545/1551 | 18.63 | 32.30 | 4.13 | [3.03; 5.29] | -1.03 [-2.39; +0.39] |
| sequence_warped__deviations | W1 | 1545/1551 | 35.78 | 44.23 | 15.73 | [12.57; 18.76] | -2.26 [-3.80; -0.64] |
| sequence_warped__deviations | W2 | 1545/1551 | 19.34 | 31.91 | 4.38 | [3.35; 5.48] | -0.77 [-1.93; +0.45] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| sequence_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| sequence_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| sequence_aligned__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -3.16 | [-4.77; -1.68] |
| sequence_aligned__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.81 | [-3.16; -0.39] |
| sequence_warped__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -3.03 | [-4.71; -1.55] |
| sequence_warped__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.55 | [-2.97; -0.19] |

## W1 — sequence_baseline__deviations (choix exploratoire global)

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

## W2 — sequence_baseline__deviations (choix exploratoire global)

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

## Alignement strict et élastique

Les deux méthodes analogues utilisent les mêmes séquences horaires, canaux, candidats, cadence quotidienne, scaling et K.
La comparaison warped/aligné isole la géométrie ; face à la forêt baseline, inputs, famille et cadence diffèrent aussi.
Le baseline possède le contexte complet022 ; les distances utilisent seulement les24valeurs horaires choisies.
Le DTW répète des indices de distance, jamais des observations. Les cibles restent les paires originales des dates choisies.

| Comparaison | Cap | Succès gagnés / perdus | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| warped vs aligned | W1 | 35 / 33 | +0.13 | [-0.90; +1.16] |
| aligned vs baseline | W1 | 49 / 98 | -3.16 | [-4.77; -1.68] |
| warped vs baseline | W1 | 54 / 101 | -3.03 | [-4.71; -1.55] |
| warped vs aligned | W2 | 29 / 25 | +0.26 | [-0.64; +1.29] |
| aligned vs baseline | W2 | 46 / 58 | -0.77 | [-2.06; +0.58] |
| warped vs baseline | W2 | 48 / 56 | -0.52 | [-1.81; +0.77] |

## Complétude et voisins

| Méthode | Cap | Candidats complets min / médiane / max | Voisins min / médiane / max | Replis publiés |
|---|---|---|---|---:|
| aligned | W1 | 491 / 504 / 504 | 123 / 126 / 126 | 0 |
| aligned | W2 | 491 / 504 / 504 | 123 / 126 / 126 | 0 |
| warped | W1 | 491 / 504 / 504 | 123 / 126 / 126 | 0 |
| warped | W2 | 491 / 504 / 504 | 123 / 126 / 126 | 0 |

Audit des sélections : 6180 prévisions analogues avec dates choisies,
complétude, ranking, distances et scaling reconstruits depuis les entrées sources ; masses des états et CDF de zone recalculées.
Le calcul de distance est partagé avec production et testé séparément sur alignement/décalage connus ; ce n’est pas une validation externe.
Le baseline et chaque repli sont comparés aux prévisions022 ; source horaire reconstruite et labels/legacy inchangés.
Toutes1551séances restent au dénominateur, absences et23cibles inconnues en échecs.
Aucun band/K/canal sélectionné après scores. Validation répétée et IC sans correction de sélection.
Disponibilité/réceptions, calendrier/ATR/vintages hérités ; volume observé, pas de flux agressif ou carnet.
Final2025+ fermé, caps inchangés, aucune activation.
