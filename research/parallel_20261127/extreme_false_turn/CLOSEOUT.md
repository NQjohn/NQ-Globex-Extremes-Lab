# Banque d'excursions restantes : aucun signal exploitable

Expérience préenregistrée et gelée avant score ; deux politiques uniquement, seuil0,80 inchangé. 2025 initialise les donneurs, puis les155séances du2janvier au6août2026 sont parcourues séquentiellement. Cette année est du développement déjà réutilisé, pas une validation indépendante.

## Résultat de publication

| Politique | Signaux | Corrects ±10 | Corrects/semaine | Semaines sans signal | Joint toutes séances |
|---|---:|---:|---:|---:|---:|
|T, excursion brute au même horaire restant|0|0|0|32/32|0/155|
|V, excursion redimensionnée par dispersion minute causale|0|0|0|32/32|0/155|

Précision conditionnelle indéfinie, pas0% ni100%. Aucune émission à±20 non plus : la zone n'est pas une autre politique. Aucun seuil abaissé et aucune recherche d'heure après lecture. La porte exploratoire échoue.

| Côté | Occasions scorables | Dont vérité connue | ScoreT maximum | ScoreV maximum |
|---|---:|---:|---:|---:|
|H|15695|15370|0,50|0,70|
|L|6561|6394|0,45|0,48333|

Ces scores sont des fréquences empiriques de donneurs historiques, pas des probabilités live validées. La faiblesse n'est pas une absence de requêtes :154séances ont au moins une occasion scorable. Source155dates,150ciblesconnues,146grillesminute certifiables ;492occasions sur22256 ont une cible inconnue et restent sans label de diagnostic, mais aucune date n'est retirée des politiques. Les265groupesjour/côté utilisés aux scores pondérés ne remplacent pas ces dénominateurs.

## Ce qui distingue réellement les vrais prix extrêmes des faux candidats

Sur21764occasions connues, le taux de prix courant situé à±10du vrai extrême final varie selon l'heure :

| Phase NY préfixée | Occasions connues | Prix corrects | Faux candidats | Prévalence |
|---|---:|---:|---:|---:|
|18–00|8815|241|8574|2,73 %|
|00–08|7676|258|7418|3,36 %|
|08–12|2695|98|2597|3,64 %|
|12–17|2578|287|2291|11,13 %|

Ce sont des occasions minute corrélées, parfois répétées autour du même HOD/LOD, **pas884extrêmes indépendants**. Ce catalogue mesure la proximité des records à chaque close, pas une définition universelle de retournement local confirmé ; les échecs sont des faux candidats d'extrême. Aucune phase gagnante n'est sélectionnée en politique. La fréquence plus haute l'après-midi ne suffit pas à produire un signal fiable.

Aux mêmes minutes NY et mêmes côtés,693groupes contiennent au moins un vrai et un faux candidat. La différence moyenne score(vrai)−score(faux) est **−0,00227pourT et−0,00253pourV**. Les1851groupes constants sont exclus de CE contraste uniquement ; toutes les séances restent dans les scores opérationnels. Cette comparaison descriptive n'établit aucun pouvoir discriminant ajouté de la mise à l'échelle au-delà de l'horloge. Elle est plus informative que le seul non-franchissement de0,80 ; elle ne prouve pas que toutes les représentations du risque restant sont inutiles.

Scores hors temps à poids total1parjour/côté sur les mêmes21764occasions connues : Brier T0,10313083 contreV0,10284310, gain minuscule ; logloss T0,48790759 contreV0,50075053, V est moins bon. Une petite différence de Brier sans émissions ni discrimination n'est pas un gain exploitable.

## Causalité et audit

L'identité utilisée est exacte : lorsque le record H observé est déjà≤close+10, capturer le HOD au close±10 équivaut à ce que les high STRICTEMENT futurs restent≤close+10. Symétrie L. Le suffixe exclut la bougie d'émission ; la volatilité est RMS des60variations minute déjà disponibles, en points par incrément, sans transition à travers un trou/pause. Chaque donneur conserve son propre sigma à sa publication et ne peut entrer qu'après clôture. Aucun agresseur/delta inventé, aucune mèche ancienne publiée comme prix courant.

Quatre tests synthétiques PASS (dont poisonfutur, donneuràcutoffexclu, fluxmetadataJSONstreaming, résuméabstentiontotale), puis auditcompact PASS : causalité et support40–60donneurs sur toutes les22256requêtes ;163requêtes choisies mécaniquement tousles137enregistrements enordre, reconstruites indépendamment depuis les minutes/donneurs bruts pour prix, RMS, suffixes et fréquences ; zéroémission reconfirmée. Le résumé partage son code, la génération COMPLÈTE de tous les candidats n'a pas été réénumérée indépendamment. Pas de certification fournisseur/réceptionenligne. Disponibilité fin de minute supposée comme dans les sources. Aucun fichier source Kestrel modifié et aucun prix brut/journal individuel proposé au Git.

Conclusion bornée : cette banque mêmehoraire, avec ou sans simple échelle minute, ne fournit pas les quelques signaux fiables souhaités. Aucun réglage de seuil/fenêtre/temps de clôture dans ce lot ; aucun test novembre supplémentaire lancé. Une information distincte peut encore aider, mais il ne suffit pas de présenter un score comprimé comme un problème de seuil. Parent coordonne la suite, les commits et la publication.
