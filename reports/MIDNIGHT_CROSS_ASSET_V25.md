# Partial cross-asset context and availability controls — v25

25 novembre 2026. 4 méthodes figées avant scores, 8 évaluations, gel 3d69addcb8c0025fef17d48a35357a749f855e00.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| cross_baseline__fixed_context | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| cross_baseline__fixed_context | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| cross_blank__fixed_context | W1 | 1545/1551 | 37.46 | 45.52 | 18.38 | [15.15; 21.73] | +0.39 [-1.10; +1.87] |
| cross_blank__fixed_context | W2 | 1545/1551 | 21.92 | 31.33 | 4.90 | [3.80; 6.06] | -0.26 [-1.55; +1.10] |
| cross_availability__fixed_context | W1 | 1545/1551 | 37.46 | 44.94 | 17.67 | [14.51; 21.15] | -0.32 [-1.74; +1.23] |
| cross_availability__fixed_context | W2 | 1545/1551 | 21.99 | 31.46 | 4.90 | [3.80; 6.06] | -0.26 [-1.55; +1.16] |
| cross_prices__fixed_context | W1 | 1545/1551 | 37.40 | 45.45 | 17.79 | [14.64; 21.21] | -0.19 [-1.61; +1.29] |
| cross_prices__fixed_context | W2 | 1545/1551 | 21.41 | 31.40 | 4.64 | [3.55; 5.80] | -0.52 [-1.81; +0.84] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| cross_baseline__fixed_context | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| cross_baseline__fixed_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| cross_blank__fixed_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.39 | [-1.23; +0.45] |
| cross_blank__fixed_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.39; +0.26] |
| cross_availability__fixed_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.10 | [-1.93; -0.32] |
| cross_availability__fixed_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.39; +0.26] |
| cross_prices__fixed_context | W1 | EXP-20261125-022/smooth_scott__deviations | -0.97 | [-1.74; -0.26] |
| cross_prices__fixed_context | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.29 | [-2.58; +0.06] |

## W1 — cross_baseline__fixed_context (choix exploratoire global)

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

## W2 — cross_baseline__fixed_context (choix exploratoire global)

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

## Prix face aux contrôles appariés

Les CFD EURUSD et or sont disponibles sur une partie de2023–2024 seulement.
GER40 reste dans les sources archivées mais a été exclu du modèle avant scores, faute de disponibilité.
Le contrôle blank garde les14colonnes inconnues ; availability ne conserve que couverture/staleness.
Un changement de colonnes non constantes peut modifier les partitions de forêt : aucun effet économique causal affirmé.

| Comparaison | Cap | Δ joint pp | IC95 pp |
|---|---|---:|---|
| prices vs blank | W1 | -0.58 | [-1.10; -0.06] |
| prices vs availability | W1 | +0.13 | [-0.19; +0.45] |
| prices vs baseline | W1 | -0.97 | [-1.74; -0.26] |
| blank vs baseline | W1 | -0.39 | [-1.23; +0.45] |
| availability vs blank | W1 | -0.71 | [-1.23; -0.26] |
| prices vs blank | W2 | -0.26 | [-0.64; +0.06] |
| prices vs availability | W2 | -0.26 | [-0.64; +0.06] |
| prices vs baseline | W2 | -0.26 | [-1.03; +0.58] |
| blank vs baseline | W2 | +0.00 | [-0.71; +0.71] |
| availability vs blank | W2 | +0.00 | [-0.39; +0.39] |

## Cohortes définies sans cible

La disponibilité courante détermine les cohortes ; les échecs, absences et cibles inconnues restent dans leurs dénominateurs.
Ces diagnostics ne remplacent jamais le score principal sur1551séances.

| Méthode | Cap | Cohorte | Séances | Succès conjoints | Joint % |
|---|---|---|---:|---:|---:|
| baseline | W1 | no_prefix | 1193 | 259 | 21.71 |
| baseline | W1 | prefix_stale_or_short | 0 | 0 | — |
| baseline | W1 | price_context | 358 | 32 | 8.94 |
| baseline | W2 | no_prefix | 1193 | 61 | 5.11 |
| baseline | W2 | prefix_stale_or_short | 0 | 0 | — |
| baseline | W2 | price_context | 358 | 15 | 4.19 |
| blank | W1 | no_prefix | 1193 | 248 | 20.79 |
| blank | W1 | prefix_stale_or_short | 0 | 0 | — |
| blank | W1 | price_context | 358 | 37 | 10.34 |
| blank | W2 | no_prefix | 1193 | 60 | 5.03 |
| blank | W2 | prefix_stale_or_short | 0 | 0 | — |
| blank | W2 | price_context | 358 | 16 | 4.47 |
| availability | W1 | no_prefix | 1193 | 248 | 20.79 |
| availability | W1 | prefix_stale_or_short | 0 | 0 | — |
| availability | W1 | price_context | 358 | 26 | 7.26 |
| availability | W2 | no_prefix | 1193 | 60 | 5.03 |
| availability | W2 | prefix_stale_or_short | 0 | 0 | — |
| availability | W2 | price_context | 358 | 16 | 4.47 |
| prices | W1 | no_prefix | 1193 | 248 | 20.79 |
| prices | W1 | prefix_stale_or_short | 0 | 0 | — |
| prices | W1 | price_context | 358 | 28 | 7.82 |
| prices | W2 | no_prefix | 1193 | 60 | 5.03 |
| prices | W2 | prefix_stale_or_short | 0 | 0 | — |
| prices | W2 | price_context | 358 | 12 | 3.35 |

Baseline reproduit022 : zones, caps, masses et probabilités. Les trois designs augmentés
reproduisent la même prévision avant la première source observée ; aucune donnée imputée rétroactivement.
Une source absente aujourd’hui peut laisser des observations closes dans le réservoir : no_prefix n’est pas une ère homogène.
M1 durée60s et délai60s supposé, sans reçus historiques certifiés. Aucun spread,volume ou prix après minuit.
Sources CFD bid, couverture partielle, calendriers/ATR/vintages historiques hérités.
Validation réutilisée et IC sans correction de sélection ; aucune confirmation indépendante ou activation.
Final2025+ fermé, caps inchangés, aucun choix de méthode par année.
