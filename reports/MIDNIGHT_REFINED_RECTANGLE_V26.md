# Numerical refinement of unchanged Scott mass — v26

25 novembre 2026. 2 méthodes figées avant scores, 4 évaluations, gel 4ab0659491c718788fd380c70fe431229aab97c4.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| selector_control__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| selector_control__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| selector_refined__deviations | W1 | 1545/1551 | 37.98 | 45.84 | 18.63 | [15.41; 22.05] | +0.64 [-0.64; +2.13] |
| selector_refined__deviations | W2 | 1545/1551 | 21.92 | 32.17 | 4.96 | [3.87; 6.13] | -0.19 [-1.48; +1.23] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| selector_control__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| selector_control__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| selector_refined__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -0.13 | [-0.45; +0.19] |
| selector_refined__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.97 | [-2.32; +0.39] |

## W1 — selector_control__deviations (choix exploratoire global)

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

## W2 — selector_refined__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 9.30 |
| 2020 | 259 | 4.63 |
| 2021 | 259 | 3.86 |
| 2022 | 258 | 1.16 |
| 2023 | 258 | 6.98 |
| 2024 | 259 | 3.86 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 16.67 %.
- État 1 : 353 séances, joint 7.65 %.
- État 2 : 240 séances, joint 6.25 %.
- État 3 : 929 séances, joint 3.66 %.

Extrêmes futurs seuls : 2.19 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 6204 lignes et 6180 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Couverture réelle et objectif prédit

Même distribution Scott022, mêmes probabilités et même largeur. Le raffinement ne consulte jamais les cibles courantes.
L’objectif reste une masse de modèle non calibrée ; une hausse ne garantit aucun gain de couverture.
Incumbent préservé et faces zéro explicites, sans garantie de maximum global.

| Cap | Zones changées | Masse gagnée médiane / max | Succès gagnés / perdus | Δ joint pp | IC95 pp |
|---|---:|---|---|---:|---|
| W1 | 988 | 0.000003 / 0.000367 | 2 / 4 | -0.13 | [-0.45; +0.19] |
| W2 | 1211 | 0.000005 / 0.000209 | 4 / 3 | +0.06 | [-0.26; +0.39] |

Déplacement maximal des deux côtés, sur zones changées W1 : médiane 2.00, p90 5.50, maximum 26.25 points.

Déplacement maximal des deux côtés, sur zones changées W2 : médiane 1.75, p90 5.00, maximum 15.75 points.

Audit numérique séparé : 6180 masses recalculées depuis les échantillons conditionnels figés,
sans optimiseur de raffinement ; erreur maximale 2.22e-16.
La masse du contrôle et les probabilités correspondent à022, les caps et ticks sont vérifiés sur chaque journal.
Une convergence manquante conserve les candidats/incumbent disponibles, jamais une suppression de séance.
Tous1551dénominateurs restent inchangés,23cibles non certifiables pénalisées. Final2025+ fermé.
Validation répétée, IC non corrigés de sélection, limites calendrier/ATR/vintages héritées ; aucune activation.
