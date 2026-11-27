# N10 — analogues en temps d'événements, gel avant scores

Hypothèse distincte : l'ordre des déplacements de taille fixe déjà observés
conditionne la loi jointe des erreurs de prix, au-delà du contexte HGB. Le verrou
Q01 montre sur2017–2023 deux erreurs importantes : en validation centre MAE
90.77/85.13 points à18h/minuit et amplitude MAE93.02/89.52. Corriger seulement
l'amplitude ne suffirait pas au contrôle : oracle14.32/14.97% des775 séances.
Ces diagnostics utilisent le futur et ne sont pas des modèles ou bornes générales.
2024 n'est pas utilisé pour choisir cette hypothèse.

Antécédents lus : N03/path et N04 agrègent retours/RV/efficacité ; N07 apprend
des poids de forêt sur excursions appariées. EXP023 utilise48 champs horaires ;
EXP040 analogues alignés/DTW6heures×4 canaux ; EXP057 transitions OHLC de blocs
à heures fixes, branche close. N10 ne rouvre aucun de leurs paramètres : il
remplace l'index horaire par des événements causaux sur CLOSES disponibles et
teste l'ordre des signes contre un placebo. Aucun high/low intrabougie ordonné
ni sommet rétroactivement confirmé. Pas de nouveauté universelle revendiquée.

Minuit seulement. Préfixe exact72 barres18h–00h, même contrat/session,
available_at=bar_start+300<=publication. Tout trou/duplicata invalide ce contexte,
sans supprimer la séance. Premier close comme référence. À chaque close suivant,
si |close−référence|>=D20/20, émettre UN événement signé et remplacer la référence
par ce close effectivement observé. Pas d'interpolation ni plusieurs faux ticks
dans une bougie. Overshoot laissé dans le close réel, événement disponible à
sa clôture. D20 médiane des20 séances connues clôturées sous Q01, pas ATR.
Séquence des12 derniers signes ; minimum4 événements pour contexte actif.

Reprendre EXACTEMENT toutes les prévisions centrales brutes et les résidus
préquentiels du contrôle Q01 résiduel. Aucune régression supplémentaire. Banque
252/min60, mêmes labels, jours et projections physiques. Chaque résidu conserve
le contexte qui était disponible à SA publication ; son label clôture avant
publication courante. Reproduire exactement les sorties Q01 uniformes.

Deux nouvelles règles àminuit, cumul34 après32 ; replay de qualité distinct.
event : distance Levenshtein entre séquences, coût insertion/suppression/
substitution1, sans DTW horaire ; poids de similarité exp(−distance/2).
placebo : même formule après permutation déterministe indépendante de chaque
séquence, seed SHA256('271828|'+date) ; conserve longueur et compte des signes,
barres/heure/volatilité/contexte HGB/scénarios inchangés, détruit l'ordre fin.
Ce placebo ne détruit pas toute information de trajet, limite à expliciter.
Pour chaque règle : donneurs avec contexte disponible/min4 parmi le même support
résiduel ; si moins60 ou contexte courant absent, sortie Q01 exacte. Sinon
w=.5/n pour tous +.5*kernel_normalisé sur donneurs admissibles seulement.
Mélange régularisé fixé, pas de K/seuil/échelle/longueur/seed/grid après scores.
Même support apparié H/L et mêmes candidats rectangulaires pour les méthodes.

Placement exact maximum de masse pondérée, zones±20 points, ticks.25,H>=L,
même clamp du préfixe connu que Q01. Les masses ne sont pas des probabilités
calibrées. Deux niveaux fixes une fois par séance, pas d'activation ni trading.
Inconnues/abstentions échouent sur toutes les dates prévues.

Contraste principal event−placebo, puis event−Q01. Sélection2021–2023 sur joint
des prix COMPLETS ; priorité contrôle puis placebo puis event si égalité. Geler
ce choix avant agrégation2024 réutilisé. Rapporter toutes variantes, strict,
marges, contacts, passé/futur, fréquence/replis, C/R et IC appariés blocs4semaines.
Ne pas choisir un horaire par jour. Aucun prix2025+.

Tests avant scores : événements exacts/overshoot sans interpolation ; instant
de disponibilité ; poison futur et labels courants ; permutation conserve signes
et longueur ; distance connue ; poids identités/normalisation/support commun ;
replay Q01 exact et seuils de repli. Archivage contextes, résidus, donneurs, poids
et horodatages ; audit indépendant des sorties. N09 âge/semi/volume reste rejeté
avec son propre filtre.10, qui ne s'applique pas à cette hypothèse non linéaire.
