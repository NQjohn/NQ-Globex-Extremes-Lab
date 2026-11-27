# I03 : diagnostic du support observable, aucun modèle

Déclaré avant exécution de ce diagnostic, après I02 et son oracle de rejets connus. Période autorisée réutilisée : 155 séances du 2 janvier au 6 août 2026, cinq cibles inconnues maintenues en échec. Même calendrier, contrat sélectionné et données que I02. Aucun apprentissage, recherche de seuil ou changement des signaux historiques.

À chaque clôture 5 minutes disponible au plus tard à la clôture de séance moins 60 minutes :

- A : candidat H ou L seulement si la barre crée un record strict de séance de ce côté ; la première barre complète initialise les deux records. Un égalage seul ne crée pas A.
- B : candidat H et L à chaque clôture, centres sur les extrêmes courants du préfixe.

Le préfixe doit être complet sur les slots actifs attendus, unique par timestamp/contrat, OHLC physique et disponible à bar_end. Une barre attendue absente ou invalide rend le préfixe incomplet à partir de cet instant : aucune interpolation ni retour à un préfixe ancien. Les dates restent au dénominateur. Les pauses prévues ne sont pas des trous.

Deux lectures diagnostiques fixées : sans limite de distance et avec distance absolue entre close d'émission et centre ≤20 points. La proximité n'est pas une nouvelle contrainte de prévision. Capture finale ±20 points ; strictement futur si première occurrence finale (début de barre) > émission, passé si <, frontière si égalité. Aucun ordre des ticks intrabougie inventé.

Compter existence rétrospective H/L/joint/union sur toutes dates, puis versions future/passée/frontière. Pour les délais, prendre le premier candidat oracle qui satisfait capture et filtre, pas le meilleur prix. Les existences des catégories peuvent se chevaucher par séance via des candidats différents. Donner couverture des préfixes, trous et effectifs des délais. Un oracle ne publie rien : ces existences ne respectent pas une politique de choix réalisable et ne sont jamais un winrate. Toute politique future conservera un HOD/un LOD maximum, deux signaux au total, niveaux immuables ±20.

But : mesurer ce que les rejets excluent. Ni sélection d'un délai de confirmation, ni fit ni conclusion universelle d'imprévisibilité.
