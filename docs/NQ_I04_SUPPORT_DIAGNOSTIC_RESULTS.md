# I04 : support observable à une minute, aucun modèle

155 mêmes dates 2026, cinq cibles 5 minutes inconnues en échec ; année réutilisée. Ces existences utilisent le futur pour choisir les candidats : ni signaux ni taux réalisables.

| Catalogue minute | Proximité | H | L | Joint complet | Union complète | H futur | L futur | Joint futur | Union future |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|records|≤20|121/155|112/155|94/155|139/155|86/155|63/155|34/155|115/155|
|records|sans filtre|134/155|135/155|123/155|146/155|91/155|76/155|48/155|119/155|
|all_closes|≤20|127/155|115/155|102/155|140/155|89/155|74/155|45/155|118/155|
|all_closes|sans filtre|134/155|135/155|123/155|146/155|91/155|76/155|48/155|119/155|

Table principale : première occurrence finale conservatrice au début de barre 5 minutes, mêmes labels que I03. Séances avec grille minute entière complète : 146/155 ; premières occurrences minute certifiables et cohérentes : 146/155. Préfixe rompu avant cutoff : 9, aucun préfixe complet : 0. Pas de remplissage des minutes absentes.

| Catalogue, proximité ≤20 | Joint oracle 5m | Joint oracle 1m | Union future 5m | Union future 1m (même horloge de cible 5m) |
|---|---:|---:|---:|---:|
|records|58/155|94/155|84/155|115/155|
|all_closes|67/155|102/155|89/155|118/155|

La résolution temporelle minute, uniquement sur séances certifiables, les catégories passée/frontière et les délais sont archivés en JSON. Les non-certifiables restent des échecs dans ce diagnostic supplémentaire sur 155 dates ; comparer ce sous-ensemble aux résultats complets exige de regarder ses effectifs. Une reconnaissance rapide reste distincte d’une projection d’un nouveau record futur. Aucun fit, réglage de délai, achat, live ou production.
