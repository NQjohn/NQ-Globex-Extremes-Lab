# Closed-history regime mass weighting — v28

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel 83a73b4c0387d89364b359e85da65f6c03c8f4b6.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| regime_control__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| regime_control__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| regime_recency__deviations | W1 | 1545/1551 | 36.23 | 44.10 | 16.70 | [13.48; 20.05] | -1.29 [-2.71; +0.19] |
| regime_recency__deviations | W2 | 1545/1551 | 20.63 | 31.79 | 4.58 | [3.55; 5.74] | -0.58 [-1.93; +0.84] |
| regime_ratio__deviations | W1 | 1545/1551 | 36.43 | 45.78 | 17.02 | [13.93; 20.31] | -0.97 [-2.58; +0.64] |
| regime_ratio__deviations | W2 | 1545/1551 | 20.63 | 33.27 | 4.84 | [3.74; 5.93] | -0.32 [-1.68; +1.10] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| regime_control__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| regime_control__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| regime_recency__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -2.06 | [-3.22; -0.84] |
| regime_recency__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.35 | [-2.64; -0.06] |
| regime_ratio__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -1.74 | [-3.03; -0.52] |
| regime_ratio__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.10 | [-2.39; +0.20] |

## W1 — regime_control__deviations (choix exploratoire global)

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

## W2 — regime_control__deviations (choix exploratoire global)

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

## Âge et changement de distribution des entrées

Les poids sont appris/figés sur le passé clos au fit mensuel, jamais sur les résultats de la séance courante.
La forêt et ses paires restent identiques ; seule leur masse est réallouée puis le bandwidth Scott recalculé.
Le ratio vise la distribution récente des variables observables, pas une probabilité de réussite calibrée.

| Comparaison | Cap | Succès gagnés / perdus | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| recency vs control | W1 | 39 / 71 | -2.06 | [-3.22; -0.84] |
| ratio vs control | W1 | 43 / 70 | -1.74 | [-3.03; -0.52] |
| ratio vs recency | W1 | 42 / 37 | +0.32 | [-0.77; +1.42] |
| recency vs control | W2 | 38 / 43 | -0.32 | [-1.48; +0.84] |
| ratio vs control | W2 | 38 / 39 | -0.06 | [-1.16; +1.03] |
| ratio vs recency | W2 | 27 / 23 | +0.26 | [-0.71; +1.23] |

## Support et facteurs

| Méthode | Cap | Support effectif min / médiane / max | Facteur min / max | Fits de pondération |
|---|---|---|---|---:|
| control | W1 | 50.99 / 190.09 / 327.84 | 1.000000 / 1.000000 | 0 |
| control | W2 | 50.99 / 190.09 / 327.84 | 1.000000 / 1.000000 | 0 |
| recency | W1 | 16.19 / 68.21 / 129.94 | 0.003949 / 1.000000 | 72 |
| recency | W2 | 16.19 / 68.21 / 129.94 | 0.003949 / 1.000000 | 72 |
| ratio | W1 | 14.37 / 68.67 / 181.94 | 0.250000 / 4.000000 | 72 |
| ratio | W2 | 14.37 / 68.67 / 181.94 | 0.250000 / 4.000000 | 72 |

Recalcul séparé : 9270 masses de zones et vecteurs des quatre états,72fits de pondération.
Formule CDF indépendante de la sélection ; erreur de masse maximale 3.33e-16.
Le calcul des facteurs réutilise les règles de production figées ; il ne constitue pas une validation externe du ratio.
Un petit support effectif peut augmenter la variance des estimations ; les probabilités de modèle restent non calibrées.
63séances, clips et régularisation ont été fixés avant scores. Pas de recherche de demi-vie après résultat.
Un changement de variables ne prouve pas la stabilité conditionnelle des extrêmes ; ratio ajusté sur ses propres entrées passées.
Toutes1551séances restent au dénominateur, absences et23cibles non certifiables en échecs.
Le contrôle reproduit022 exactement, sans nouvelles données, ni raffinement034 ou transformation035.
Validation réutilisée et IC sans correction de sélection ; limites calendrier/ATR/vintages héritées.
Final2025+ fermé, caps inchangés, aucune activation.
