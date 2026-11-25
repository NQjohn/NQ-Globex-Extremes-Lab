# Learned Powell-port geometry — v20

25 novembre 2026. 1 méthodes figées avant scores, 4 évaluations, gel aaef1464ad609826e4b4ce0ec265bf1d156609fb.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| smooth_scott__powell_deviations | W1 | 1545/1551 | 37.20 | 45.45 | 17.73 | [14.51; 20.96] | -0.26 [-1.68; +1.16] |
| smooth_scott__powell_deviations | W2 | 1545/1551 | 22.11 | 32.11 | 5.03 | [3.87; 6.19] | -0.13 [-1.48; +1.35] |
| smooth_scott__powell_compact | W1 | 1545/1551 | 37.07 | 46.29 | 17.60 | [14.38; 20.89] | -0.39 [-1.93; +1.23] |
| smooth_scott__powell_compact | W2 | 1545/1551 | 21.41 | 32.62 | 4.84 | [3.68; 5.93] | -0.32 [-1.55; +1.03] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| smooth_scott__powell_deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -1.03 | [-2.06; -0.06] |
| smooth_scott__powell_deviations | W2 | EXP-20261125-027/smooth_scott__native_compact | -0.52 | [-1.61; +0.64] |
| smooth_scott__powell_compact | W1 | EXP-20261125-022/smooth_scott__deviations | -1.16 | [-2.39; +0.00] |
| smooth_scott__powell_compact | W2 | EXP-20261125-027/smooth_scott__native_compact | -0.71 | [-1.74; +0.45] |

## W1 — smooth_scott__powell_deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 49.22 |
| 2020 | 259 | 18.15 |
| 2021 | 259 | 16.22 |
| 2022 | 258 | 4.65 |
| 2023 | 258 | 10.85 |
| 2024 | 259 | 7.34 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 23.23 %.
- État 2 : 240 séances, joint 15.83 %.
- État 3 : 929 séances, joint 16.36 %.

Extrêmes futurs seuls : 9.86 % (diagnostic distinct).

## W2 — smooth_scott__powell_deviations (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 10.08 |
| 2020 | 259 | 5.02 |
| 2021 | 259 | 4.63 |
| 2022 | 258 | 0.39 |
| 2023 | 258 | 5.43 |
| 2024 | 259 | 4.63 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 16.67 %.
- État 1 : 353 séances, joint 9.63 %.
- État 2 : 240 séances, joint 4.58 %.
- État 3 : 929 séances, joint 3.44 %.

Extrêmes futurs seuls : 2.06 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 6204 lignes et 6180 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Apport incrémental face au même contexte sans Powell

| Contexte | Cap | Contrôle | Δ joint pp | IC95 Δ pp |
|---|---|---|---:|---|
| powell_deviations | W1 | EXP-20261125-022/smooth_scott__deviations | -1.03 | [-2.06; -0.06] |
| powell_deviations | W2 | EXP-20261125-022/smooth_scott__deviations | +0.13 | [-0.71; +0.90] |
| powell_compact | W1 | EXP-20261125-028/smooth_scott__compact_control | +0.39 | [-0.84; +1.55] |
| powell_compact | W2 | EXP-20261125-028/smooth_scott__compact_control | -0.06 | [-0.90; +0.77] |

## Source et disponibilité

Port de la reconstruction personnelle PowellV11, pas certification de l’original historique.
Blob Pine de référence : `1cd665dc79dde1de72b48ef0347339e095d3081a` ; SHA du port : `799b210c8c010ea45d00a8516a4faba6e785240fc16caf6fc7ad7386f7711f08`.
Géométrie OB définie ici par le range de la bougie précédente ; signaux FVG connus à clôture de la troisième.
Le statut actif signifie absence de franchissement de la borne éloignée dans les seules barres déjà closes.
Il ne décrit ni des ordres réels ni une profondeur de carnet ; ATP courant reste exclu à minuit.
Une distance manquante peut simplement signifier absence de candidat actif, pas absence de barres.

| Année | Séances | Comptages observables | Comptages indisponibles |
|---|---:|---:|---:|
| 2019 | 258 | 258 | 0 |
| 2020 | 259 | 259 | 0 |
| 2021 | 259 | 259 | 0 |
| 2022 | 258 | 258 | 0 |
| 2023 | 258 | 258 | 0 |
| 2024 | 259 | 258 | 1 |

Les séances sans comptages et les23cibles inconnues restent au dénominateur principal.
Toutes les4130features sont recalculées depuis le cache fermé2017–2024 ; champs historiques conservés.
Continuité2/3barres et barrières de disponibilité vérifiées ; filtrage selon le calendrier v2 partiellement certifié.
La réception fournisseur réelle reste une limite héritée.
Le choix du meilleur sur cette validation réutilisée reste exploratoire. Aucun modèle en production.
