# Boundary-aware smooth rectangle mass — v12

25 novembre 2026. 2 méthodes figées avant scores, 4 évaluations, gel 0806399ff065a3000aca66bdce4927931abfd9c0.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| smooth_scott__deviations | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| smooth_scott__deviations | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| smooth_half_scott__deviations | W1 | 1545/1551 | 36.62 | 44.81 | 18.38 | [15.02; 21.66] | +0.39 [-0.77; +1.55] |
| smooth_half_scott__deviations | W2 | 1545/1551 | 21.47 | 31.66 | 5.48 | [4.26; 6.71] | +0.32 [-1.10; +1.81] |

## W1 — smooth_scott__deviations (choix exploratoire global)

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

## W2 — smooth_half_scott__deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 11.63 |
| 2020 | 259 | 5.02 |
| 2021 | 259 | 4.63 |
| 2022 | 258 | 0.78 |
| 2023 | 258 | 5.81 |
| 2024 | 259 | 5.02 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 16.67 %.
- État 1 : 353 séances, joint 11.05 %.
- État 2 : 240 séances, joint 5.42 %.
- État 3 : 929 séances, joint 3.44 %.

Extrêmes futurs seuls : 2.06 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 6204 lignes et 6180 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.
