# I07 retenu : projection restante09:25, premier test avant2026

**Avant tout fit, version initiale à coder/tester/geler.** Choix issu de la comparaison ouverte de trois mécanismes, pas du vocabulaire de confluence de John. Une seule famille, aucune nouvelle source ou recherche d'heure.

## Publication et cibles

Chaque séance : snapshot unique09:25 America/New_York, seulement minutes available_at≤09:25 (dernière attendue09:24–09:25), contrat/calendrier I05. Deux niveaux simultanés maximum, un H/un L, fixes jusqu'à clôture et zones±20, ticks0,25. Pas de limite de distance au cours, pas de filtre sweep. Publication admise seulement si09:25≤fin−30minutes et préfixe actif entier disponible ; sinon absence, date conservée en échec. Ce nouveau buffer30 est une règle déclarée de ce test, pas une modification des résultats I05/I06. Horaires/dates inéligibles connus à l'avance rapportés, aucune exclusion opportuniste.

Noter H_p,L_p,open_p,close_p et D20 connus au snapshot. Cibles de régression de chaque séance CLOSE à label Q01 connu : zH=log1p((H_final−H_p)/D20), zL=log1p((L_p−L_final)/D20), extensions nonnégatives, zéros conservés. Incohérence H_final<H_p ou L_final>L_p bloque l'audit ; pas de correction silencieuse. Aucun fit conditionné au fait que l'extension future existe.

Prévisions : Hhat=H_p+D20×max(0,expm1(zhatH)), Lhat=L_p−D20×max(0,expm1(zhatL)), puis tick le plus proche, Hhat≥H_p et Lhat≤L_p. Cible reste les extrema Globex COMPLETS, pas seulement le segment après09:25. Les gains strictement futurs exigent first>09:25, horloge5m et minute certifiable séparées. Un zéro ou un extrême déjà formé n'est pas appelé anticipation.

## Trois politiques, deux régressions contrôlées

- **R** : publier les deux records connus H_p/L_p au même instant, témoin autonome sans fit.
- **U** : cinq colonnes constantes0, mêmes cibles/poids/fits ; déplacement historique sans contexte, remis à l'échelle par D20. C'est un contrôle horaire+échelle, pas purement temps si D20 varie.
- **P** : cinq colonnes connues : log(D20/close_p), rangepréfixe/D20, déplacement(close_p−open_p)/D20, efficacité nette/chemin absolu des closes, RVpréfixe/D20. Zéro d'efficacité si chemin nul, pas prix inventé. Toutes variations dans le même contrat ; aucun TR de rollover. Seules différences de closes réellement observés, calendrier/pauses documentés.

Formule précise avant code/fit : δ0=close0−open0 de la première minute ; δi=close_i−close_(i−1) seulement si timestamps adjacents60s et available_at du précédent≤début_i. Les transitions à travers une pause prévue sont EXCLUES du chemin et de RV, sans interpolation. Chemin=sum(abs(δ)), RVpoints=sqrt(sum(δ²)), cinquièmefeature=RVpoints/D20 (dimension sans unité). Efficacité=abs(sum(δ))/chemin si chemin>0, sinon0 ; le déplacement close_p−open_p est une différence réelle séparée, qui peut inclure un gap observé. Ainsi on ne prétend pas une minute fictive de rendement à travers une pause. Transitions exclues/n utilisées archivées. Tick nearest=round-half-even sur0,25, puis projection aux contraintes Hhat≥H_p/Lhat≤L_p.

Deux HistGradientBoostingRegressor par politiqueU/P, paramètres N04 locaux réutilisés : squared_error,learning_rate.05,max_iter80,max_leaf_nodes7,min_samples_leaf25,l2_regularization10,max_bins64,early_stoppingFalse,random_state26026,threads1. API vérifiée avant gel. Pool252séances connues closes avant cutoff, minimum120 ; refit au premier open de séance du mois. Chaque jour = un snapshot, poids1. Aucun choix de quantile, zéro atomique, hyperparamètre ou offset après scores.

Si modèle/feature/D20 indisponible pour l'un des deux U/P, ou si l'une des quatre projections est nonfinie/nonpositive/nonphysique, **repli commun sur R** avec statut distinct. Si le préfixe lui-même est incomplet, aucune méthode ne publie. Les prix invalides sont gardés dans les traces privées avant garde/tick, pas transformés en succès. Le contrôleR et les fréquences de repli révèlent si les méthodes apprennent réellement autre chose.

La perte sur logextensions est une baseline de projection, **pas la maximisation exacte d'un rectangle de capture±20** : cette limite est assumée, et seul le vrai score de prix jugera le test. Pas de banque de scénarios N14/N15, aucune déclaration de probabilité calibrée.

## Budget et réfutation avant2026

2020warmup puis préquentiel2021–23, toutes775dates. Trois politiques seulement, P candidat choisi AVANT scores ; U etR témoins. Apprentissage full-price, **porte intermédiaire sur unionstrict1m vérifiée/toutesdates**, noncertifiables en échec. Continuer la famille seulement si P−U≥3points ET borne basse IC95apparié de `contrast`N03gelé>0, et P bat aussi R en unionfuture sur les mêmes775dates. Sinon abandon sans déplacer l'heure, régler le modèle ou scorer2026. Le critère ne remplace pas50 %joint : joint complet primaire de mission et H/L séparés restent rapportés intégralement, avec tous les compromis.

Pas de choix du meilleur témoin comme candidat après coup. Si gate passé : code/hyperparamètres déjà gelés, rapport2024réutilisé sans sélection,2025pourétatfinal, puis éventuellement2026autorisé réutilisé. Pas de prétention confirmatoire indépendante. Résultats mêmesdates, joint/union/H/L, anticipation vs reconnaissance, fréquence/précisionconditionnelle, distances à émission, délais, erreurs et IC ; gains de quelques jours non proclamés stables.

Avant premier calcul : tests de snapshot/poisoncourantetfutur, cibles nonnégatives, repli commun, nonfiniteavanttick, ordre/largeur/immutabilité/cap2, pool strictementclos, classement des dates, sourcehash et gel. Cache I05 uniquement, aucune grille de mécanismes ou de publication. Aucun trade, livecertifié, achat ou activation, aucune largeur de production modifiée.
