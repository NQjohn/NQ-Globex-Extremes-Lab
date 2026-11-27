# Cible complète et diagnostic d’anticipation

La cible principale demandée est le **conjoint des prix HOD/LOD de la séance
Globex complète**, à±20points chacun, sur toutes les séances éligibles.
Absence/abstention/cible non certifiable=non-succès vérifié au taux global.
18h et00h restent deux protocoles indépendants, jamais choisis chaque jour
après observation. Les heures, tolérances, zones fixes et labels ne changent pas.

Les choix N01–N04 ont été gelés sur `strict_joint`, qui exige en plus que
la première occurrence des deux extrêmes soit strictement après publication.
Cette sélection imposait une contrainte temporelle supplémentaire à la cible
de John. Les taux de prix complets ont bien été calculés, mais les choix
historiques ne seront ni effacés ni refaits après lecture de leurs résultats.
Leurs rapports doivent être lus avec cette différence de critère.

N05 a explicitement gelé sa sélection sur `joint` des prix complets dans
`NQ_N05_PROTOCOL.md`, commit332f487, avant toute sélection ou agrégation de
scores N05. Cette décision était déjà inscrite avant le rappel du pilote.
Le rappel est documenté ici sans changer le modèle en cours ni ses paramètres.

Un succès de prix dont un extrême est déjà réalisé reste une capture du prix
complet, **pas une anticipation de cet extrême**. Rapporter séparément :
première occurrence future/past/bougie frontière, compatibilité de contact
avant publication, retouche future d’un niveau/zone déjà visité, absence de
retouche observée. Les contacts sont ceux compatibles avec les OHLC5min,
sans preuve du parcours exact des transactions. La bougie frontière est
isolée : son ordre par rapport au calcul effectif du niveau n’est pas certifié.

Ce diagnostic évite l’illusion d’un taux de reconnaissance assimilé à une
probabilité de retour. Il ne transforme pas silencieusement la cible principale
en extrêmes du seul segment futur. Aucun réglage de confiance ou de prix
n’est choisi selon ces catégories réalisées après coup. Test final2025+ fermé.
