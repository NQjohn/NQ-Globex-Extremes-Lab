# Matched compact control without native features — v19

25 novembre 2026. 1 méthodes figées avant scores, 2 évaluations, gel 9ddef7b7965d8d70623d1d684ca78052185bfd6a.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| smooth_scott__compact_control | W1 | 1545/1551 | 36.81 | 45.65 | 17.21 | [13.99; 20.44] | -0.77 [-2.26; +0.77] |
| smooth_scott__compact_control | W2 | 1545/1551 | 21.34 | 32.56 | 4.90 | [3.80; 6.06] | -0.26 [-1.68; +1.16] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| smooth_scott__compact_control | W1 | EXP-20261125-022/smooth_scott__deviations | -1.55 | [-2.84; -0.32] |
| smooth_scott__compact_control | W2 | EXP-20261125-027/smooth_scott__native_compact | -0.64 | [-1.68; +0.45] |

## W1 — smooth_scott__compact_control (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 48.84 |
| 2020 | 259 | 16.60 |
| 2021 | 259 | 14.67 |
| 2022 | 258 | 5.04 |
| 2023 | 258 | 11.24 |
| 2024 | 259 | 6.95 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 23.80 %.
- État 2 : 240 séances, joint 15.42 %.
- État 3 : 929 séances, joint 15.39 %.

Extrêmes futurs seuls : 9.28 % (diagnostic distinct).

## W2 — smooth_scott__compact_control (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 11.63 |
| 2020 | 259 | 1.93 |
| 2021 | 259 | 4.63 |
| 2022 | 258 | 1.55 |
| 2023 | 258 | 6.20 |
| 2024 | 259 | 3.47 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 9.63 %.
- État 2 : 240 séances, joint 4.58 %.
- État 3 : 929 séances, joint 3.01 %.

Extrêmes futurs seuls : 1.81 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 3102 lignes et 3090 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Effet des seules variables natives dans le contexte compact

La différence ci-dessous est **natif027 moins contrôle028** ; positive signifie avantage natif.
Même contexte compact, estimateur, graines, paramètres, séances, cibles et caps.

| Cap | Joint natif % | Joint contrôle % | Δ natif pp | IC95 Δ pp |
|---|---:|---:|---:|---|
| W1 | 16.89 | 17.21 | -0.32 | [-1.35; +0.71] |
| W2 | 5.54 | 4.90 | +0.64 | [-0.45; +1.68] |

Le contrôle a été spécifié après consultation027 ; ce résultat reste exploratoire.
La différence appariée isole les colonnes natives dans cette configuration, pas une causalité économique.
Le côté natif conserve le délai supposé60s sans réception historique certifiée.
Aucune sélection du meilleur modèle par année ou séance ; aucune activation en production.
