# Audit des erreurs à minuit et complémentarité des experts

25 novembre2026. Diagnostic **après réalisation**, distinct de l’évaluation017.
1551 séances éligibles2019–2024, absences et23 cibles inconnues restent des échecs.
Réserve finale fermée. Aucun nouveau sélecteur n’est évalué dans ce document.
La bibliothèque de17experts était fixée avant ce calcul descriptif.

| Cap | Meilleur expert fixe de la bibliothèque | Joint | Union oracle après coup | Désaccord de couverture |
|---|---|---:|---:|---:|
| W1 | EXP-20261125-013/leaf_forest__deviations | 17.99% | 40.75% | 34.88% |
| W2 | EXP-20261124-009/007_base | 5.16% | 23.28% | 23.28% |

## Détail annuel W1

| Année | Séances | Expert fixe global W1 | Oracle après coup |
|---|---:|---:|---:|
| 2019 | 258 | 48.45% | 58.14% |
| 2020 | 259 | 19.31% | 48.65% |
| 2021 | 259 | 15.44% | 40.93% |
| 2022 | 258 | 5.43% | 25.58% |
| 2023 | 258 | 11.63% | 40.31% |
| 2024 | 259 | 7.72% | 30.89% |

## Lecture et limites

Placer systématiquement HOD dans[Hconnu,Hconnu+50] et LOD dans[Lconnu−50,Lconnu] couvrirait15.47%des1551séances, après pénalisation des cibles inconnues.
Parmi les1528cibles connues, médiane des extensions restantes H=59.88points, L=50.00points.
Ce calcul décrit la difficulté ; il ne sélectionne pas un état réel courant pour prédire.
L’union oracle indique seulement qu’au moins un expert a couvert les deux extrêmes.
Elle nécessite de connaître les extrêmes réalisés pour choisir le bon expert :
**ce n’est pas une performance de prévision réalisable, ni une borne universelle.**
Le sélecteur causal n’utilise jamais cette union sur la séance courante.
Une union supérieure à30% montre une complémentarité de la bibliothèque,
sans démontrer qu’un routage disponible àminuit saurait l’exploiter.
Le choix des sources sur une validation déjà consultée conserve un biais de sélection.
Contrôle exhaustif des52530prévisions sources valides : aucune violation
de cap, largeur totale, tick0,25 ou support du préfixe, y compris009/007_baseW2.
Tous les journaux sources sont locaux privés ; seules statistiques et empreintes sont publiées.
