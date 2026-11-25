# Native five-second OHLCV texture — v18

25 novembre 2026. 2 méthodes figées avant scores, 8 évaluations, gel 29a0d7f644e2abe7602011da54f74d15f69fced9.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| leaf_forest__native_deviations | W1 | 1545/1551 | 34.75 | 42.23 | 17.15 | [13.99; 20.31] | -0.84 [-1.74; +0.00] |
| leaf_forest__native_deviations | W2 | 1545/1551 | 17.86 | 28.11 | 3.48 | [2.45; 4.64] | -1.68 [-2.90; -0.39] |
| leaf_forest__native_compact | W1 | 1545/1551 | 34.04 | 42.94 | 16.38 | [13.28; 19.41] | -1.61 [-2.90; -0.26] |
| leaf_forest__native_compact | W2 | 1545/1551 | 16.89 | 28.63 | 3.22 | [2.32; 4.19] | -1.93 [-3.16; -0.71] |
| smooth_scott__native_deviations | W1 | 1545/1551 | 38.10 | 45.39 | 17.79 | [14.64; 21.02] | -0.19 [-1.48; +1.16] |
| smooth_scott__native_deviations | W2 | 1545/1551 | 21.99 | 31.33 | 4.84 | [3.68; 6.06] | -0.32 [-1.61; +1.03] |
| smooth_scott__native_compact | W1 | 1545/1551 | 37.07 | 45.39 | 16.89 | [13.73; 20.25] | -1.10 [-2.71; +0.58] |
| smooth_scott__native_compact | W2 | 1545/1551 | 21.92 | 32.88 | 5.54 | [4.32; 6.77] | +0.39 [-1.03; +1.87] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| leaf_forest__native_deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -1.61 | [-3.09; -0.19] |
| leaf_forest__native_deviations | W2 | EXP-20261125-022/smooth_half_scott__deviations | -2.00 | [-3.16; -0.97] |
| leaf_forest__native_compact | W1 | EXP-20261125-022/smooth_scott__deviations | -2.39 | [-3.93; -0.90] |
| leaf_forest__native_compact | W2 | EXP-20261125-022/smooth_half_scott__deviations | -2.26 | [-3.42; -1.03] |
| smooth_scott__native_deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -0.97 | [-1.87; -0.06] |
| smooth_scott__native_deviations | W2 | EXP-20261125-022/smooth_half_scott__deviations | -0.64 | [-1.74; +0.52] |
| smooth_scott__native_compact | W1 | EXP-20261125-022/smooth_scott__deviations | -1.87 | [-3.16; -0.58] |
| smooth_scott__native_compact | W2 | EXP-20261125-022/smooth_half_scott__deviations | +0.06 | [-1.29; +1.35] |

## W1 — smooth_scott__native_deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 50.00 |
| 2020 | 259 | 20.08 |
| 2021 | 259 | 13.90 |
| 2022 | 258 | 5.43 |
| 2023 | 258 | 11.63 |
| 2024 | 259 | 5.79 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 24.08 %.
- État 2 : 240 séances, joint 15.00 %.
- État 3 : 929 séances, joint 16.36 %.

Extrêmes futurs seuls : 9.86 % (diagnostic distinct).

## W2 — smooth_scott__native_compact (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 10.47 |
| 2020 | 259 | 6.18 |
| 2021 | 259 | 3.86 |
| 2022 | 258 | 2.33 |
| 2023 | 258 | 5.81 |
| 2024 | 259 | 4.63 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 10.48 %.
- État 2 : 240 séances, joint 6.25 %.
- État 3 : 929 séances, joint 3.34 %.

Extrêmes futurs seuls : 2.00 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 12408 lignes et 12360 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Disponibilité native et limites

Ces variables décrivent des bougies OHLCV5s ; ce ne sont ni delta agressif, ni CVD, ni profondeur de carnet.
Les volumes concentrés sont des volumes de bougies, pas des tailles de transactions individuelles.
La disponibilité utilise la clôture5s plus un délai supposé de60secondes.
**Les timestamps de réception historiques ne sont pas certifiés.** Cette hypothèse interdit une affirmation de disponibilité live prouvée.
Les valeurs manquantes ne retirent aucune séance du score. Les23cibles inconnues restent des échecs.

Le contexte compact retire aussi des groupes anciens : son gain ponctuel ne peut pas être attribué aux seules variables natives.
Le contrôle028 sans natives est figé séparément après027 pour isoler cette contribution.

| Année | Séances | 32variables complètes | Au moins une variable manquante |
|---|---:|---:|---:|
| 2019 | 258 | 256 | 2 |
| 2020 | 259 | 256 | 3 |
| 2021 | 259 | 259 | 0 |
| 2022 | 258 | 258 | 0 |
| 2023 | 258 | 258 | 0 |
| 2024 | 259 | 258 | 1 |

Source locale : 28,284,993barres du cache natif2017–2024, hash vérifié avant décodage.
Aucun prix2025+ décodé. Toutes les4130features ont été reconstruites et les champs historiques conservés.
Incidents pré-score : résolution temporelle normalisée et compteur Python explicite pour le manifeste.
La reprise vérifie le cache déjà créé à l’octet près ; aucun journal de prévision n’existait alors.
