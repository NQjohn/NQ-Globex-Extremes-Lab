# I05 proposé : sélection séquentielle de niveaux encore proches

Proposition unique après le diagnostic I04 ; aucun fit ni score effectué. Antécédent direct : I02 modèle logistique de persistance avec calibration préquentielle, défait par midi et publiant des records déjà éloignés d'environ 200 points. I04 montre seulement un catalogue minute plus couvrant. Ni nouveauté universelle ni performance présumée.

## Politique et information

À chaque clôture minute valide de préfixe complet : candidat H et/ou L sur l'extrême observé courant, seulement si distance absolue close-centre ≤20. Aucun rejet H1/H4 obligatoire, pas de nouveau record strict exigé. La proximité devient une contrainte EXPLICITE DE CE NOUVEL ESSAI, sans changement rétroactif de la mission ni des métriques I01/I02. Cutoff fin de séance moins 60 minutes ; premier franchissement de seuil par côté, un H/un L maximum, deux signaux TOTAL irrévocables, ticks 0,25, tolérance ±20. Absences et inconnues en échec global.

Réutiliser le modèle, pools 252/min120, poids total un par journée/côté, pénalités et calibration monotone hors temps I02. Cible apprise : prix du record courant restant à ±20 de l'extrême final, pas étiquette future inconnue fournie aux entrées. Prévisions et calibration mensuelles fondées uniquement sur labels clos avant cutoff, puis coefficients/calibration gelés avant 2026. Les totaux quotidiens ne servent qu'aux poids d'apprentissage après clôture.

Neuf colonnes, mêmes échelles qu'I02 lorsque applicables : fraction de séance écoulée ; âge de dernière occurrence OBSERVÉE du record à fin de barre minute / durée de séance ; distance cours-record / D20 ; extension signée du record depuis l'open de première minute de la séance / D20 ; log1p(volume de la minute / normalisateur horaire de minutes closes historiques) ; disponibilité du volume ; sin et cos minute NY ; constante zéro à la place de l'horizon. L'extension depuis l'open remplace explicitement l'extension depuis référence H1/H4 : ce n'est pas un test du seul timeframe. D20 reste la médiane historique de ranges des séances closes, pas ATR. Le normalisateur de volume est la médiane des médianes de minutes par heure NY de vingt séances connues closes, minimum dix ; aucun volume signé assimilé à un delta.

## Source bornée et sélection

Audit puis cache privé minute 2020–2025 seulement pour warmup/entraînement/validation, contrat et calendrier historiques déjà choisis et qualité Q01, source 1 seconde existante et rowgroups filtrés. I04 fournit 2026 sans nouvelle extraction. Pas d'autres instruments ou résolutions. Les dates historiques dont le préfixe est incomplet restent sans candidat ultérieur et au dénominateur ; les labels inconnus n'entraînent pas le modèle. La première année sert au warmup ; les éventuelles indisponibilités de modèle/calibration restent abstentions, sans retirer de dates. Auditer d'abord si le nombre de jours et de classes permet les pools figés, sans assouplir après constat.

Trois seuils seulement, déjà utilisés I02 : 0,50 / 0,65 / 0,80 ; sélection 2021–2023 sur joint complet global, égalité au plus petit. 2024/2025 utilisés chronologiquement pour fits et état, sans nouveau réglage. 2026 autorisé réutilisé évalué avec choix figé, pas confirmation indépendante. Un seul modèle/politique choisi, tous les seuils de développement rapportés. Pas d'autre architecture ou seuil 2026.

Témoins autonomes : (1) premier candidat proche admissible de chaque côté, même cap et cutoff ; (2) à midi NY exactement, publier chaque côté seulement si son candidat proche existe à cet instant, sinon abstention pour ce côté, sans chercher une autre heure. Le témoin midi historique I02 sans proximité peut être rappelé comme repère distinct, jamais témoin de mêmes contraintes.

## Livrable et garde-fous

Avant fits : test poison des barres futures et résultats finaux courants sur driver réel ; chronologie des fits/normalisations/calibrations ; copie immuable des émissions ; cap de deux et premier franchissement ; parité contrats/calendriers et volume minute→5m ; départage et absence de probabilité clairement définis dans clarifications d'exécution. Geler code/manifestes après ces tests.

Rapporter sur toutes dates H/L/joint/union, précision conditionnelle, fréquence d'émission/abstention, distance cours-centre, retard de reconnaissance et temps restant ; anticipation stricte séparée avec horloge 5m comparable et horloge minute seulement certifiable. IC appariés aux témoins, pas gain proclamé sur deux jours. Aucun autre plafond oracle avant ce test sélectionnable ; aucune activation, trade, achat, ni push des résultats privés sans autorisation directe.
