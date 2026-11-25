# Closed forecast residual calibration — v23

25 novembre 2026. 2 méthodes figées avant scores, 4 évaluations, gel 5322358121d677c7841b8087e03b2efebe89778a.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| residual_uniform__fixed_residual_context | W1 | 1545/1551 | 35.98 | 44.94 | 16.96 | [13.86; 20.25] | -1.03 [-2.64; +0.52] |
| residual_uniform__fixed_residual_context | W2 | 1545/1551 | 20.95 | 32.24 | 5.54 | [4.38; 6.77] | +0.39 [-0.90; +1.87] |
| residual_conditional__fixed_residual_context | W1 | 1545/1551 | 36.88 | 43.97 | 17.28 | [14.05; 20.70] | -0.71 [-2.32; +0.90] |
| residual_conditional__fixed_residual_context | W2 | 1545/1551 | 22.05 | 31.79 | 5.93 | [4.64; 7.22] | +0.77 [-0.71; +2.32] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| residual_uniform__fixed_residual_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.81 | [-3.03; -0.64] |
| residual_uniform__fixed_residual_context | W2 | EXP-20261125-027/smooth_scott__native_compact | +0.00 | [-1.23; +1.29] |
| residual_conditional__fixed_residual_context | W1 | EXP-20261125-022/smooth_scott__deviations | -1.48 | [-2.77; -0.26] |
| residual_conditional__fixed_residual_context | W2 | EXP-20261125-027/smooth_scott__native_compact | +0.39 | [-0.90; +1.74] |

## W1 — residual_conditional__fixed_residual_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 49.61 |
| 2020 | 259 | 18.53 |
| 2021 | 259 | 14.29 |
| 2022 | 258 | 3.88 |
| 2023 | 258 | 11.63 |
| 2024 | 259 | 5.79 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 22.95 %.
- État 2 : 240 séances, joint 17.08 %.
- État 3 : 929 séances, joint 15.39 %.

Extrêmes futurs seuls : 9.28 % (diagnostic distinct).

## W2 — residual_conditional__fixed_residual_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 10.85 |
| 2020 | 259 | 4.25 |
| 2021 | 259 | 6.95 |
| 2022 | 258 | 4.65 |
| 2023 | 258 | 4.65 |
| 2024 | 259 | 4.25 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 10.76 %.
- État 2 : 240 séances, joint 7.08 %.
- État 3 : 929 séances, joint 3.66 %.

Extrêmes futurs seuls : 2.19 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 6204 lignes et 6180 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Calibration et provenance

Les sources sont des simulations historiques as-of, pas des publications prospectives de2019–2024.
Leurs erreurs ne deviennent accessibles qu’après clôture. Les références ont été choisies sur validation consultée.
Les sources originales et leurs manifests sont vérifiés par hash ; les zones originales restent inchangées.
W2 hérite du délai natif supposé60s, sans horodatages de réception certifiés.

| Modèle | Cap | Cohorte déterminée à publication | Séances | Succès conjoints | Joint % |
|---|---|---|---:|---:|---:|
| residual_uniform__fixed_residual_context | W1 | source_absente | 6 | 0 | 0.00 |
| residual_uniform__fixed_residual_context | W1 | warmup_copie | 67 | 37 | 55.22 |
| residual_uniform__fixed_residual_context | W1 | calibration | 1478 | 226 | 15.29 |
| residual_uniform__fixed_residual_context | W2 | source_absente | 6 | 0 | 0.00 |
| residual_uniform__fixed_residual_context | W2 | warmup_copie | 67 | 8 | 11.94 |
| residual_uniform__fixed_residual_context | W2 | calibration | 1478 | 78 | 5.28 |
| residual_conditional__fixed_residual_context | W1 | source_absente | 6 | 0 | 0.00 |
| residual_conditional__fixed_residual_context | W1 | warmup_copie | 67 | 37 | 55.22 |
| residual_conditional__fixed_residual_context | W1 | calibration | 1478 | 231 | 15.63 |
| residual_conditional__fixed_residual_context | W2 | source_absente | 6 | 0 | 0.00 |
| residual_conditional__fixed_residual_context | W2 | warmup_copie | 67 | 8 | 11.94 |
| residual_conditional__fixed_residual_context | W2 | calibration | 1478 | 84 | 5.68 |

Les cohortes dépendent de la disponibilité et du nombre d’erreurs closes, jamais de la cible courante.
Chaque score principal conserve1551séances, dont23cibles noncertifiables comptées en échecs.
La copie de warmup ne constitue pas un gain nouveau. Les scénarios résiduels sont des distributions de modèle.
Aucune nouvelle observation de marché fabriquée, aucun ajustement rétrospectif des zones sources.
Aucun choix de méthode par année ou après observation de la séance. Test final fermé, aucune activation.
