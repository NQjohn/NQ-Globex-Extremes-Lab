# I04 clos : support minute plus couvrant, pas de modèle

155 mêmes séances 2026, cinq cibles inconnues en échec. L'oracle choisit les bons événements grâce au futur ; les nombres ci-dessous ne sont jamais des performances réalisables à deux signaux.

| Support, proximité ≤20 | Joint complet | Union complète | Joint futur, horloge cible 5m commune | Union future, même horloge 5m |
|---|---:|---:|---:|---:|
| Records à 5m (I03) | 58/155 | 133/155 | 18/155 | 84/155 |
| Records à 1m | 94/155 | 139/155 | 34/155 | 115/155 |
| Tous closes à 5m (I03) | 67/155 | 138/155 | 24/155 | 89/155 |
| Tous closes à 1m | 102/155 | 140/155 | 45/155 | 118/155 |

Sans proximité, records et tous closes minute donnent joint 123/155, union 146/155, joint futur 48/155, union future 119/155 avec l'horloge commune 5m. Le recul du joint complet par rapport à 127/155 à 5m provient notamment de l'observabilité plus exigeante : neuf préfixes minute rompus contre cinq à 5m. Une minute sans imprimé n'est pas automatiquement une perte fournisseur ; elle n'a pas été inventée ou interpolée.

146 séances disposent d'une grille minute entière complète, d'extrema identiques aux cibles 5m et de premières occurrences compatibles après floor5min. Sur ces seules journées certifiables, en gardant le dénominateur 155 et les autres en échec : records proches joint strict minute 46/155, union stricte 123/155 ; tous closes proches joint strict 59/155, union stricte 124/155. Ces scores utilisent une précision temporelle différente : ils ne constituent pas le contraste principal à I03.

Source : 102 rowgroups sur 1 541, 8 652 792 lignes lues, 8 108 278 secondes sélectionnées, 212 223 minutes privées. Contrat et blocs actifs existants inchangés. Parité OHLC et volume exacte sur 42 447 barres 5m. Ordre global vérifié ; quatre frontières de rowgroups partagent un timestamp mais zéro clé seconde/contrat/symbole dupliquée. Disponibilité supposée à fin de minute, pas réception certifiée.

Deux tests synthétiques PASS. Audit vectorisé séparé du générateur/compteur : toutes les captures des deux horloges, 11 240 candidats de record et 396 368 candidats tous closes reproduits ; proximité : 10 528 et 51 777. Source et labels 5m restent communs, pas certification indépendante du fournisseur. Aucun fit, aucune politique nouvelle, aucun réglage d'heure ou timeframe.

L'étape suivante proposée est I05 : un véritable premier franchissement séquentiel sur ces candidats encore proches, entraîné/calibré avant 2026, témoins premier admissible et midi. Le catalogue plus couvrant justifie cet essai borné, sans garantir qu'un modèle saura sélectionner les bons moments. I02 reste négatif et ses seuils inchangés. Aucun worker actif à la clôture, aucune production, R2 inchangé, aucun push des résultats Kestrel.
