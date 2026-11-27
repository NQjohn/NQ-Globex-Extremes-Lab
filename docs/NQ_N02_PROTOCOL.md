# N02 — lissage de la distribution jointe, après N01 négatif

Gel26novembre2026 avant calcul N02. N01 est conservé : le maximum empirique
exact et les voisins pondérés ne dépassent pas la baseline de manière stable ;
le choix N01 de validation tombe à2/259anticipations18h et3/259à00h en2024.
Hypothèse nouvelle précise : un rectangle maximisant la masse de quelques
points historiques surestime des amas accidentels. Une distribution jointe
lissée pourrait stabiliser son placement. Aucun élargissement des zones.

Deux variantes, deux horaires indépendants, soit4comparaisons primaires de
plus (12au total N01+N02) : `kde_global` sur252cas et `kde_context` sur les
mêmes75voisins de contexte7variables que N01. Même source2017–2024 isolée,
calendrier, sélection de contrat, ancre antérieure, disponibilité exacte,
séparation2017–2020/2021–2023/2024réutilisé et métriques N01.
NQ seulement, aucun Kestrel, GC arrêté, pas de test2025+ ni de production.

## Distribution jointe et optimisation

Mélange à poids égaux de noyaux gaussiens diagonaux centrés sur les couples
historiques (Hfutur,Lfutur). Les couples restent appariés : somme des produits
des probabilités par composant, **pas produit des deux marginales mélangées**.
La dépendance entre haut et bas est donc conservée par le mélange.

Bandwidth par axe : max(0,25point, écart-type d’entraînement *n^(-1/6)), règle
Scott2D fixée, sans grille ni réglage. Les paramètres et le choix des voisins
sont estimés sur les seules séances terminées. Le bruit conditionnel gaussien
est une hypothèse, pas une propriété établie des prix ; il peut attribuer une
masse à des couples impossibles Hfutur<Lfutur. La masse totale de ces couples
doit être calculée et rapportée ; aucune probabilité de réussite live calibrée
n’est affirmée.

Àminuit, intégrer analytiquement la transformation max(Hconnu,Hfutur) et
min(Lconnu,Lfutur), y compris les masses ponctuelles sur les extrêmes passés.
Ne pas lisser ces masses en prétendant qu’elles sont des extrêmes futurs.
La capture strictement anticipée reste filtrée par les vraies occurrences
postpublication dans les scores, indépendamment de ce que maximise le modèle.

Optimisation SLSQP de la masse jointe dans un rectangle de demi-largeur20,
avec gradient analytique, contrainte centreH>=centreL et bornes aux supports
d’entraînement±20. À00h, centreH>=Hconnu et centreL<=Lconnu. Trois départs
fixes : médianes, moyennes, scénario de plus forte densité ; quatrième départ
à00h sur(Hconnu+20,Lconnu-20), frontière des masses ponctuelles.
maxiter100,ftol1e-9. Conserver les points initiaux et finaux admissibles,
arrondir les centres au tick0,25, choisir la meilleure masse estimée ; départage
lexicographique. Ce sont des maxima numériques, pas un optimum global garanti.

## Registre et vérifications

Même pipeline N01 dans un worker CLI isolé, avec substitution explicite du
prédicteur et des dossiers N02. Aucun fichier/métrique N01 réécrit ; jamais
de substitutions concurrentes dans des threads du même processus. Manifeste
avec SHA du noyau N01, wrapper N02 et protocoles avant sélection/évaluation.
Le choix de variante par horaire est gelé sur2021–2023 avant métriques2024.

Tests : intégrale comprise[0,1], gradient versus différences finies hors
frontières, différence entre mélange joint et produit marginal, masses
ponctuelles de minuit, niveaux cohérents et tick. Quantifier masse gaussienne
impossible et incidents de convergence dans un diagnostic distinct.

Le test2024a déjà été vu dans N01, donc les nouveaux scores sont du développement
réutilisé, pas une validation indépendante. Si le lissage échoue, le conserver
comme échec et ne pas chercher une largeur/bandwidth qui fabrique50%.

Commandes `python -X utf8 -B -m research.kestrel.nq_n02 --prepare`, puis
`--select`, gel/commit, puis `--evaluate`. Sorties nq_n02_20261126, journaux
de prix privés sous data/databento. Aucun niveau chiffré sous licence au push.
