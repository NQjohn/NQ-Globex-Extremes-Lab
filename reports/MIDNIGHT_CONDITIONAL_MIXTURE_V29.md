# Conditional hurdle Gaussian-mixture scenarios — v29

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel 813160e1300c67b5c46ad0055e2f2071391fb92d.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| conditional_baseline__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| conditional_baseline__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| conditional_compact__deviations | W1 | 1545/1551 | 36.17 | 44.62 | 16.18 | [13.09; 19.28] | -1.81 [-3.35; -0.19] |
| conditional_compact__deviations | W2 | 1545/1551 | 21.08 | 32.37 | 4.38 | [3.35; 5.42] | -0.77 [-1.93; +0.45] |
| conditional_mixture__deviations | W1 | 1545/1551 | 38.04 | 48.23 | 15.60 | [12.38; 19.02] | -2.39 [-4.19; -0.58] |
| conditional_mixture__deviations | W2 | 1545/1551 | 22.44 | 35.59 | 3.68 | [2.84; 4.58] | -1.48 [-2.84; -0.13] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| conditional_baseline__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| conditional_baseline__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| conditional_compact__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -2.58 | [-3.93; -1.29] |
| conditional_compact__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.55 | [-2.84; -0.26] |
| conditional_mixture__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -3.16 | [-4.64; -1.80] |
| conditional_mixture__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -2.26 | [-3.48; -0.97] |

## W1 — conditional_baseline__deviations (choix exploratoire global)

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

## W2 — conditional_baseline__deviations (choix exploratoire global)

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

## Densité paramétrique face aux contrôles

Le contrôle compact et le mélange utilisent les mêmes six variables ; le baseline reproduit022.
Comparer le mélange au compact pour distinguer la famille de densité du choix de contexte.
Les points Sobol transformés sont des scénarios prédictifs du modèle, jamais des observations de marché.
Les états rares/non convergés gardent leurs paires historiques closes, sans retirer de date.

| Comparaison | Cap | Succès gagnés / perdus | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| mixture vs compact | W1 | 43 / 52 | -0.58 | [-1.87; +0.64] |
| mixture vs baseline | W1 | 49 / 98 | -3.16 | [-4.64; -1.80] |
| compact vs baseline | W1 | 36 / 76 | -2.58 | [-3.93; -1.29] |
| mixture vs compact | W2 | 41 / 52 | -0.71 | [-1.87; +0.52] |
| mixture vs baseline | W2 | 40 / 59 | -1.23 | [-2.51; +0.00] |
| compact vs baseline | W2 | 34 / 42 | -0.52 | [-1.61; +0.52] |

## Scénarios et replis

Les comptes ci-dessous portent sur les prévisions publiées ; ils ne filtrent aucun score.

| Cap | Nombre de points min / médiane / max | Dates avec repli empirique | Dates GMM non convergée | Valeurs log saturées |
|---|---|---:|---:|---:|
| W1 | 384 / 385 / 385 | 0 | 0 | 0 |
| W2 | 384 / 385 / 385 | 0 | 0 | 0 |

Reconstruction séparée des scénarios et du contrôle compact : 6180 masses et vecteurs d’états.
CDF indépendante de la sélection ; erreur maximale 2.22e-16. Les générateurs de production sont réutilisés.
Cette reconstruction vérifie les calculs, pas la pertinence statistique externe des hypothèses.
Hypothèses gaussiennes/lognormales et probabilités de classes non calibrées ; Sobol64points par composante,
régularisation et seuils fixés avant scores. Le noyau Scott ajoute une approximation de lissage.
Aucun coefficient, seuil ou nombre de composantes choisi après scores, aucune donnée supplémentaire.
Toutes1551séances au dénominateur, absences et23cibles inconnues en échecs.
Validation réutilisée et IC sans correction de sélection ; limites calendrier/ATR/vintages héritées.
Final2025+ fermé, caps inchangés, aucune activation.
