# Placement à minuit sur le support possible — expérience009

**34 variantes**, 1 551 séances 2019–2024, mêmes caps W1/W2, aucune lecture de prix >=2025.
À18h, résultats007/008 inchangés : il n’existe pas encore de préfixe de séance.

## Règle décidée avant le score

À minuit, le HOD final ne peut être inférieur au haut observé, et le LOD final ne peut
être supérieur au bas observé. Une zone qui chevauche un côté déjà impossible est
translatée avant sa nouvelle publication simulée pour utiliser toute sa largeur du
côté possible. **Largeur exactement conservée**, pas d’élargissement.
La transformation prend uniquement les deux zones sources et les extrema déjà connus.
Tous les journaux006/007/008 restent inchangés ;009 est une nouvelle politique,
pas une réécriture des anciennes prévisions après lecture du vrai HOD/LOD.

Le modèle observed_only est encore plus simple : HOD du haut déjà vu jusqu’à haut+cap,
LOD de bas−cap au bas déjà vu, arrondis aux ticks sans dépasser le cap. Aucun indicateur
ou apprentissage n’est nécessaire. Il teste directement une autre source d’information :
les six heures de séance déjà réalisées.

## Tous les résultats

| Source/modèle | Cap | Prévisions | HOD | LOD | Joint | IC95 joint |
|---|---|---:|---:|---:|---:|---|
| 006_joint_clipped_mass | W1 | 1545 | 35.85 % | 42.49 % | 15.86 % | [13.02 % ; 18.89 %] |
| 006_joint_clipped_mass | W2 | 1545 | 20.95 % | 28.88 % | 4.64 % | [3.55 % ; 5.93 %] |
| 007_base | W1 | 1545 | 35.98 % | 39.39 % | 15.54 % | [12.64 % ; 18.44 %] |
| 007_base | W2 | 1545 | 20.05 % | 26.43 % | 5.16 % | [3.87 % ; 6.45 %] |
| 007_quant | W1 | 1545 | 35.20 % | 39.14 % | 14.76 % | [11.80 % ; 17.79 %] |
| 007_quant | W2 | 1545 | 20.12 % | 27.21 % | 4.19 % | [3.03 % ; 5.42 %] |
| 007_kestrel | W1 | 1545 | 39.01 % | 39.52 % | 15.99 % | [12.96 % ; 19.15 %] |
| 007_kestrel | W2 | 1545 | 22.63 % | 24.63 % | 4.77 % | [3.61 % ; 6.00 %] |
| 007_josh | W1 | 1545 | 37.07 % | 41.26 % | 15.09 % | [12.19 % ; 18.05 %] |
| 007_josh | W2 | 1545 | 21.21 % | 26.76 % | 3.87 % | [2.97 % ; 4.84 %] |
| 007_lit_auto | W1 | 1545 | 35.91 % | 39.97 % | 14.96 % | [11.99 % ; 17.86 %] |
| 007_lit_auto | W2 | 1545 | 21.02 % | 25.60 % | 3.80 % | [2.77 % ; 4.84 %] |
| 007_all | W1 | 1545 | 38.04 % | 40.23 % | 15.09 % | [11.99 % ; 18.18 %] |
| 007_all | W2 | 1545 | 23.53 % | 25.08 % | 4.90 % | [3.80 % ; 6.06 %] |
| 007_minus_quant | W1 | 1545 | 37.40 % | 39.91 % | 14.89 % | [11.93 % ; 18.12 %] |
| 007_minus_quant | W2 | 1545 | 23.28 % | 25.60 % | 4.58 % | [3.42 % ; 5.87 %] |
| 007_minus_kestrel | W1 | 1545 | 38.04 % | 40.43 % | 15.34 % | [12.31 % ; 18.38 %] |
| 007_minus_kestrel | W2 | 1545 | 21.53 % | 25.73 % | 3.35 % | [2.51 % ; 4.32 %] |
| 007_minus_josh | W1 | 1545 | 38.23 % | 39.59 % | 16.05 % | [12.96 % ; 19.28 %] |
| 007_minus_josh | W2 | 1545 | 22.18 % | 25.27 % | 4.26 % | [3.16 % ; 5.42 %] |
| 007_minus_lit_auto | W1 | 1545 | 37.72 % | 39.59 % | 15.22 % | [12.25 % ; 18.25 %] |
| 007_minus_lit_auto | W2 | 1545 | 23.53 % | 25.15 % | 4.58 % | [3.42 % ; 5.80 %] |
| 007_market | W1 | 1545 | 35.91 % | 40.81 % | 15.47 % | [12.31 % ; 18.70 %] |
| 007_market | W2 | 1545 | 21.34 % | 26.76 % | 4.32 % | [3.29 % ; 5.42 %] |
| 007_all_market | W1 | 1545 | 37.72 % | 39.59 % | 14.83 % | [11.80 % ; 17.93 %] |
| 007_all_market | W2 | 1545 | 22.89 % | 24.69 % | 4.45 % | [3.35 % ; 5.68 %] |
| 008_base | W1 | 1545 | 37.07 % | 38.75 % | 15.99 % | [13.09 % ; 19.02 %] |
| 008_base | W2 | 1545 | 21.08 % | 26.37 % | 5.03 % | [3.93 % ; 6.19 %] |
| 008_market | W1 | 1545 | 36.11 % | 39.20 % | 15.99 % | [12.89 % ; 19.08 %] |
| 008_market | W2 | 1545 | 19.73 % | 26.69 % | 4.19 % | [3.16 % ; 5.16 %] |
| 008_all_market | W1 | 1545 | 35.27 % | 39.14 % | 15.99 % | [13.09 % ; 18.96 %] |
| 008_all_market | W2 | 1545 | 20.44 % | 25.60 % | 4.45 % | [3.48 % ; 5.48 %] |
| observed_only | W1 | 1545 | 45.00 % | 49.32 % | 15.47 % | [12.19 % ; 18.83 %] |
| observed_only | W2 | 1545 | 29.98 % | 36.30 % | 3.16 % | [2.32 % ; 4.00 %] |

## Effet apparié par rapport aux mêmes prévisions avant placement — W1

| Source | Δ conjoint (pp) | IC95 (pp) | Succès perdus |
|---|---:|---|---:|
| 006_joint_clipped_mass | 0.06 | [0.00 ; 0.19] | 0 |
| 007_base | 0.13 | [0.00 ; 0.32] | 0 |
| 007_quant | 0.26 | [0.06 ; 0.52] | 0 |
| 007_kestrel | 0.00 | [0.00 ; 0.00] | 0 |
| 007_josh | 0.19 | [0.00 ; 0.45] | 0 |
| 007_lit_auto | 0.26 | [0.00 ; 0.58] | 0 |
| 007_all | 0.26 | [0.06 ; 0.52] | 0 |
| 007_minus_quant | 0.32 | [0.06 ; 0.64] | 0 |
| 007_minus_kestrel | 0.26 | [0.06 ; 0.52] | 0 |
| 007_minus_josh | 0.00 | [0.00 ; 0.00] | 0 |
| 007_minus_lit_auto | 0.26 | [0.06 ; 0.52] | 0 |
| 007_market | 0.13 | [0.00 ; 0.32] | 0 |
| 007_all_market | 0.26 | [0.06 ; 0.52] | 0 |
| 008_base | 0.19 | [0.00 ; 0.45] | 0 |
| 008_market | 0.00 | [0.00 ; 0.00] | 0 |
| 008_all_market | 0.13 | [0.00 ; 0.32] | 0 |

## Meilleur résultat observé

007_minus_josh, W1 : **16.05 %** sur toutes les séances.
La sélection se fait sur une validation déjà consultée ; elle ne constitue pas un test indépendant.

| Année | Séances | Publications | Joint |
|---|---:|---:|---:|
| 2019 | 258 | 257 | 46.12 % |
| 2020 | 259 | 255 | 17.37 % |
| 2021 | 259 | 259 | 11.97 % |
| 2022 | 258 | 258 | 1.94 % |
| 2023 | 258 | 258 | 13.18 % |
| 2024 | 259 | 258 | 5.79 % |

## Interprétation

**L’objectif de 80 % n’est pas atteint.**
L’inclusion du support possible explique pourquoi aucun ancien succès compatible avec le
préfixe ne doit être perdu ; cette propriété est vérifiée séance par séance.
Elle ne permet pas de savoir où se produiront les extrêmes encore à former.
Les 23 cibles inconnues restent pénalisées, ainsi que les six absences à minuit.
Les IC sont des bootstrap par blocs de10, non corrigés des essais multiples.
Le test final reste fermé, les zones demeurent fixes après leur publication et
les contraintes de largeur sont inchangées. Aucun modèle de production n’est activé.

Protocole : docs/FEASIBLE_SUPPORT_V5_PROTOCOL.md. Anciennes ablations : reports/INDICATOR_ABLATIONS_V4.md.
