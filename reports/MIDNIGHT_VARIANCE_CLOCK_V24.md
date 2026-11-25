# Publication-time variance-clock normalization — v24

25 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel 0ea407d95a385888c456714e3eeb89b6336ddb52.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| clock_atr__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| clock_atr__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| clock_prior__deviations | W1 | 1545/1551 | 37.78 | 46.55 | 17.73 | [14.57; 21.15] | -0.26 [-1.87; +1.42] |
| clock_prior__deviations | W2 | 1545/1551 | 21.08 | 32.95 | 4.19 | [3.22; 5.16] | -0.97 [-2.32; +0.52] |
| clock_updated__deviations | W1 | 1545/1551 | 38.04 | 45.13 | 17.79 | [14.64; 21.15] | -0.19 [-1.81; +1.48] |
| clock_updated__deviations | W2 | 1545/1551 | 22.50 | 31.91 | 5.29 | [4.06; 6.58] | +0.13 [-1.23; +1.61] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| clock_atr__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| clock_atr__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.03 | [-2.45; +0.32] |
| clock_prior__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -1.03 | [-2.19; +0.06] |
| clock_prior__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -1.74 | [-3.03; -0.39] |
| clock_updated__deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -0.97 | [-2.19; +0.19] |
| clock_updated__deviations | W2 | EXP-20261125-031/residual_conditional__fixed_residual_context | -0.64 | [-2.13; +0.84] |

## W1 — clock_atr__deviations (choix exploratoire global)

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

## W2 — clock_updated__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 8.91 |
| 2020 | 259 | 4.25 |
| 2021 | 259 | 6.56 |
| 2022 | 258 | 2.33 |
| 2023 | 258 | 5.04 |
| 2024 | 259 | 4.63 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 9.63 %.
- État 2 : 240 séances, joint 6.25 %.
- État 3 : 929 séances, joint 3.23 %.

Extrêmes futurs seuls : 1.93 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 9306 lignes et 9270 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Contrôle apparié et facteurs disponibles à publication

Le contrôle ATR reproduit les zones, masses et probabilités Scott022 sur chaque séance.
Les variantes changent uniquement la normalisation des cibles, puis reviennent en unités ATR originales.
Les caps et le contexte restent identiques ; la variance restante est estimée, jamais fournie après réalisation.

| Méthode | Cap | Δ joint vs contrôle pp | IC95 pp | Facteur min / médiane / max | Facteurs courants manquants |
|---|---|---:|---|---|---:|
| clock_atr__deviations | W1 | +0.00 | [+0.00; +0.00] | 1.0000 / 1.0000 / 1.0000 | 0 |
| clock_atr__deviations | W2 | +0.00 | [+0.00; +0.00] | 1.0000 / 1.0000 / 1.0000 | 0 |
| clock_prior__deviations | W1 | -1.03 | [-2.19; +0.06] | 0.3237 / 0.6507 / 1.0997 | 0 |
| clock_prior__deviations | W2 | -0.71 | [-2.00; +0.45] | 0.3237 / 0.6507 / 1.0997 | 0 |
| clock_updated__deviations | W1 | -0.97 | [-2.19; +0.19] | 0.2559 / 0.6066 / 1.2466 | 0 |
| clock_updated__deviations | W2 | +0.39 | [-0.84; +1.61] | 0.2559 / 0.6066 / 1.2466 | 0 |

Les facteurs combinent une horloge apprise sur séances closes et, pour updated, la surprise préfixe.
Lissage variance50/50 et clips fixés avant scores ; aucun coefficient appris sur cette validation.
Les variables de contexte restent en unités ATR originales pour isoler la normalisation des cibles.
Comparaison014 distincte : celle-ci utilisait des échelles quotidiennes et un autre placement.
Calendrier partiellement certifié, proxy ATR et vintages/réceptions historiques hérités.
Validation répétée : maxima exploratoires sans confirmation indépendante. Test2025+ fermé, aucune activation.
