# Robust forest split impurity with unchanged paired support — v30

25 novembre 2026. 2 méthodes figées avant scores, 4 évaluations, gel f9ba0b3a5426f6dd5ffd344806b711d12d1f7bc3.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| split_squared_error__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| split_squared_error__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| split_absolute_error__deviations | W1 | 1545/1551 | 38.49 | 45.26 | 18.57 | [15.47; 21.92] | +0.58 [-0.84; +2.13] |
| split_absolute_error__deviations | W2 | 1545/1551 | 22.05 | 31.53 | 5.03 | [3.80; 6.32] | -0.13 [-1.48; +1.29] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| split_squared_error__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| split_squared_error__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| split_absolute_error__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -0.19 | [-1.10; +0.77] |
| split_absolute_error__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.90 | [-2.19; +0.52] |

## W1 — split_squared_error__deviations (choix exploratoire global)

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

## W2 — split_absolute_error__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 11.24 |
| 2020 | 259 | 3.47 |
| 2021 | 259 | 3.09 |
| 2022 | 258 | 2.33 |
| 2023 | 258 | 5.81 |
| 2024 | 259 | 4.25 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 8.50 %.
- État 2 : 240 séances, joint 6.25 %.
- État 3 : 929 séances, joint 3.23 %.

Extrêmes futurs seuls : 1.93 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 6204 lignes et 6180 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Critère absolu face au contrôle quadratique

Même contexte complet022, mêmes log-extensions, mêmes paires historiques ; seul le critère de découpe change.
Aucun poids explicite de difficulté, aucune suppression de label ni de séance à évaluer.
La perte L1 n’est pas une fonction de couverture conjointe ; son effet doit être mesuré sur les résultats.

| Cap | Zones changées | Succès gagnés / perdus | Δ joint pp | IC95 pp | Support effectif médian L2 / L1 |
|---|---:|---|---:|---|---|
| W1 | 1061 | 26 / 29 | -0.19 | [-1.10; +0.77] | 190.09 / 190.56 |
| W2 | 1312 | 29 / 27 | +0.13 | [-0.84; +1.03] | 190.09 / 190.56 |

Audit indépendant des journaux : 6204 lignes, 6180 prévisions,
métriques globales/années/états/futur recalculées, dates/sources/caps/ticks et nombre de paires vérifiés.
Les gardes de support et le test de poison portent directement sur le sampler, sans cache du sélecteur.
Le contrôle reproduit022 exactement. Les labels de grande amplitude sont conservés, mais leur masse conditionnelle
peut différer parce que les feuilles ont changé. Aucun courant/futur HOD/LOD ne sélectionne ces feuilles.
Toutes1551séances au dénominateur, absences et23cibles non certifiables pénalisées.
Validation réutilisée et IC sans correction de sélection ; calendrier/ATR/vintages hérités.
Final2025+ fermé, caps inchangés, aucune activation.
