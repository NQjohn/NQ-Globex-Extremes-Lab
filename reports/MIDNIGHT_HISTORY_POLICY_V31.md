# Expanding closed history versus fixed504window — v31

25 novembre 2026. 2 méthodes figées avant scores, 4 évaluations, gel afbce5e683d5c7d7976640faea3def046a194d6d.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| history_rolling__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| history_rolling__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| history_expanding__deviations | W1 | 1545/1551 | 38.43 | 48.10 | 17.09 | [13.86; 20.50] | -0.90 [-2.51; +0.77] |
| history_expanding__deviations | W2 | 1545/1551 | 21.41 | 33.72 | 4.71 | [3.61; 5.80] | -0.45 [-1.81; +0.90] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| history_rolling__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| history_rolling__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| history_expanding__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -1.68 | [-2.97; -0.39] |
| history_expanding__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.23 | [-2.39; +0.00] |

## W1 — history_rolling__deviations (choix exploratoire global)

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

## W2 — history_rolling__deviations (choix exploratoire global)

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

## Historique complet face au contrôle apparié

Le contrôle rolling reproduit022, y compris la climatologie des états sur504séances.
Expanding ajoute uniquement les antécédents déjà clos présents dans la même archive, sans prix après2024.
Ni données nouvelles, ni duplication d’observations, ni recalcul de l’ATR historique à partir du futur.

| Cap | Zones changées | Succès gagnés / perdus | Δ joint pp | IC95 pp |
|---|---:|---|---:|---|
| W1 | 1092 | 46 / 72 | -1.68 | [-2.97; -0.39] |
| W2 | 1366 | 35 / 38 | -0.19 | [-1.23; +0.90] |

## Taille réellement disponible et utilisée

Les comptes de fit sont figés au mois ; le compte disponible peut augmenter entre deux fits.
La borne de livraison100000n’ajoute aucune observation : l’archive entière ne compte que4130lignes, deux modes compris.

| Politique | Cap | Lignes au fit min / médiane / max | Support effectif min / médiane / max |
|---|---|---|---|
| rolling | W1 | 491 / 504 / 504 | 50.99 / 190.09 / 327.84 |
| rolling | W2 | 491 / 504 / 504 | 50.99 / 190.09 / 327.84 |
| expanding | W1 | 491 / 1246 / 2000 | 85.40 / 339.95 / 964.38 |
| expanding | W2 | 491 / 1246 / 2000 | 85.40 / 339.95 / 964.38 |

L’audit reconstruit les antécédents accessibles à chaque publication et à chaque cutoff de fit,
puis vérifie les comptes, bornes temporelles et climatologies sans faire confiance aux seules métadonnées.
Les mêmes hyperparamètres de forêt sur davantage de données peuvent changer partitions et résolution conditionnelle.
Les régimes anciens peuvent être non stationnaires ; davantage de données n’implique aucune meilleure couverture.
Toutes1551séances au dénominateur, absences et23cibles non certifiables en échecs.
Validation répétée et IC sans correction de sélection ; limites calendrier/ATR/vintages héritées.
Aucun autre choix de fenêtre après scores sous039, final2025+ fermé, caps inchangés, aucune activation.
