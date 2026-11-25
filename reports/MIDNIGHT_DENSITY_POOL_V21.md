# Pooled conditional mass before zone placement — v21

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel fc0898403d5ab7a91b594655deab94e153585297.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| pool_reference__fixed_context_pool | W1 | 1545/1551 | 37.65 | 46.42 | 18.70 | [15.47; 22.11] | +0.71 [-0.71; +2.19] |
| pool_reference__fixed_context_pool | W2 | 1545/1551 | 21.73 | 32.43 | 4.90 | [3.80; 6.00] | -0.26 [-1.61; +1.16] |
| pool_linear__fixed_context_pool | W1 | 1545/1551 | 37.33 | 46.49 | 17.92 | [14.83; 21.21] | -0.06 [-1.42; +1.29] |
| pool_linear__fixed_context_pool | W2 | 1545/1551 | 21.53 | 32.50 | 4.71 | [3.61; 5.80] | -0.45 [-1.81; +0.90] |
| pool_logarithmic__fixed_context_pool | W1 | 1545/1551 | 37.07 | 46.49 | 17.60 | [14.44; 20.89] | -0.39 [-1.74; +0.97] |
| pool_logarithmic__fixed_context_pool | W2 | 1545/1551 | 21.53 | 32.43 | 4.58 | [3.55; 5.67] | -0.58 [-1.87; +0.71] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| pool_reference__fixed_context_pool | W1 | EXP-20261125-022/smooth_scott__deviations | -0.06 | [-0.58; +0.39] |
| pool_reference__fixed_context_pool | W2 | EXP-20261125-027/smooth_scott__native_compact | -0.64 | [-1.81; +0.45] |
| pool_linear__fixed_context_pool | W1 | EXP-20261125-022/smooth_scott__deviations | -0.84 | [-1.61; -0.06] |
| pool_linear__fixed_context_pool | W2 | EXP-20261125-027/smooth_scott__native_compact | -0.84 | [-1.81; +0.19] |
| pool_logarithmic__fixed_context_pool | W1 | EXP-20261125-022/smooth_scott__deviations | -1.16 | [-2.06; -0.32] |
| pool_logarithmic__fixed_context_pool | W2 | EXP-20261125-027/smooth_scott__native_compact | -0.97 | [-1.93; +0.00] |

## W1 — pool_reference__fixed_context_pool (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 50.00 |
| 2020 | 259 | 20.08 |
| 2021 | 259 | 15.83 |
| 2022 | 258 | 5.43 |
| 2023 | 258 | 14.73 |
| 2024 | 259 | 6.18 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 23.51 %.
- État 2 : 240 séances, joint 16.67 %.
- État 3 : 929 séances, joint 17.65 %.

Extrêmes futurs seuls : 10.64 % (diagnostic distinct).

## W2 — pool_reference__fixed_context_pool (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 8.91 |
| 2020 | 259 | 5.02 |
| 2021 | 259 | 3.47 |
| 2022 | 258 | 1.16 |
| 2023 | 258 | 6.98 |
| 2024 | 259 | 3.86 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 16.67 %.
- État 1 : 353 séances, joint 7.93 %.
- État 2 : 240 séances, joint 5.42 %.
- État 3 : 929 séances, joint 3.66 %.

Extrêmes futurs seuls : 2.19 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 9306 lignes et 9270 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Combinaison face au contrôle de régularisation identique

La masse discrète est combinée sur les mêmes paires historiques, puis lissée une seule fois par Scott.
Ce calcul ne moyenne pas les zones et ne choisit pas un expert après réalisation.

| Modèle | Cap | Δ joint vs contrôle pp | IC95 Δ pp |
|---|---|---:|---|
| pool_linear__fixed_context_pool | W1 | -0.77 | [-1.68; +0.06] |
| pool_linear__fixed_context_pool | W2 | -0.19 | [-0.97; +0.52] |
| pool_logarithmic__fixed_context_pool | W1 | -1.10 | [-2.00; -0.26] |
| pool_logarithmic__fixed_context_pool | W2 | -0.32 | [-1.10; +0.39] |

La référence est elle-même modifiée par le5 %de masse uniforme : comparer aussi au modèle022 non régularisé.
Toutes les règles de pool et les trois contextes ont été figés avant030 ; aucun poids ajusté sur ces scores.
Les supports et dates de fit sont identiques entre membres. Le contrôle utilise uniquement le contexte de référence.
La concentration du pool logarithmique ne constitue pas une calibration de la probabilité de réussite.
Sources v8 et leurs limites inchangées ; aucun nouvel achat, aucune donnée native ni géométrie Powell ajoutée.
Validation réutilisée : résultats exploratoires, sans activation en production.
