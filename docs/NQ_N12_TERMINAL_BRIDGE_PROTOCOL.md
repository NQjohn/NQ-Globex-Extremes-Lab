# N12 — prix terminal latent et pont conditionnel, avant scores

Mécanisme distinct : les prix des extrêmes sont engendrés par de NOUVEAUX trajets
conditionnés sur un prix terminal latent. Aucun résidu C/logR N03–N10 et aucun
support d'anciens H/L N11. Le déplacement du préfixe actualise le poids des prix
terminaux, sans changer les trajectoires/scénarios communs du contraste.
Hypothèse falsifiable : cette actualisation améliore les deux extrêmes complets
àlargeur40, relativement au même générateur gardant son prior terminal.

Déduplication lue : H-v8-law/market_math.py engendre des marches browniennes à
drift nul, éventuellement mélange t4, en temps de variance ; pas de prior sur le
prix terminal ni posterior de pont. EXP057 utilise donneurs OHLC de blocs et
transitions, EXP040 analogues horaires/DTW ; pas ces ponts conditionnels. N07
pondère des excursions réalisées et N10 les résidus existants. N12 partage la
famille mathématique brownienne, ne prétend pas l'inventer ; le nouveau mécanisme
est l'inférence d'un état terminal latent et les prix de trajets ainsi engendrés.
Pas de retour aux réflexions de jambes, GARCH/grille ou Markov de blocs.

Source existante5m2017–2024 Q01, contrat sélectionné par séance. Minuit seulement.
P0=close de la première barre18h déjà clôturée ; P=dernier close connu àminuit.
Préfixe72 slots exacts, available_at<=publication ; pas de prix d'ouverture
supposé connu à18h, ni ordre OHLC intrabougie. Àchaque ancienne publication
connue : D20 historique, P0 historique ; après clôture seulement enregistrer
Y=(close final−P0)/D20 et Q=sum des variations de closes adjacentes au carré/D20².
Un close-open intracontrat n'est pas un rendement raccordé ; aucune soustraction
entre contrats. Labels/Q des séances Q01 inconnues exclus.

Prior =252 derniers couples Y,Q disponibles, minimum60. Variance totale sigma²
=médiane Q des20derniers couples connus, minimum20 ; plancher numérique d'un
tick courant au carré/D20². Pas de nouvelle fenêtre/lag/grid. f=(nombre de
pas5m du préfixe après P0)/(ce nombre+nombre de barres futures du calendrier).
Horloge uniforme en slots actifs, choix fixé imparfait ; pas de grille d'horloge.
Au temps f, d=(P−P0)/D20. Modèle : X_f|Y ~ N(fY,sigma²*f*(1−f)).
Prior unitaire ; posterior proportionnel exp(−(d−fY)²/[2*sigma²*f*(1−f)]).
Soustraire maxlog, tronquer seulement les différences log à−700 pour éviter
underflow ; c'est une garde numérique figée, pas un seuil de sélection.

Pour chaque Y donneur, engendrer UN pont futur gaussien indépendant à grille5m
entre P et P0+D20*Y, variance sigma²*(1−f), Brownian bridge B_u=W_u−uW_1.
Seed journalier SHA256('58012|'+date), ordre chronologique des donneurs, mêmes
innovations pour les deux règles. Ce sont des trajectoires PRÉDICTIVES simulées,
pas un trajet intrabougie imputé aux données. Un seul tirage par donneur est une
approximation MonteCarlo limitée ; ne pas augmenter le budget après scores.
H/L scénario=max/min du pont avec H/L du préfixe connu. Extrêmes futurs sur grille
de closes, pas extrêmes continus exacts ; cette limite peut pénaliser le modèle.
Deux nouvelles règles : bridge_prior et bridge_posterior, même support/candidats/
projection/ticks/solveur, seuls poids diffèrent. Cumul36 après34, contrôle Q01
minuit rejoué tel quel. Contexte/pool insuffisant => sortie Q01 exacte, aucune
séance supprimée. Aucun seuil d'abstention/confidence live.

Contraste principal posterior−prior ; puis posterior−Q01. Sélection sur prix
conjoints complets de toutes775 séances2021–2023, priorité contrôle/prior/posterior
si égalité ; gel avant2024 déjà réutilisé. Toutes variantes, fréquence/replis,
erreurs C/R, marges, anticipation/contacts/past, IC appariés blocs4semaines.
18h conserve Q01 séparé. Deux niveaux fixes±20, pas de déplacement intraday.

Tests avant scores : prior/posterior sur exemple calculable, posterior aux poids
uniformes si tous Y identiques ; pont début/fin et variance mathématique ; source
préfixe poison futur/labels courants/contrats étrangers ; seuls labels clôturés
dans prior/Q ; repli Q01 exact ; candidat/poids/ticks/largeur. Audit indépendant
des sources/paramètres/innovations/poids et reproduction des niveaux après scores.
Les états latents et Gaussianité sont des hypothèses, pas une information
observée ni une garantie d'identification. Rechercher le biais du seul HGB n'est
pas la motivation : le diagnostic C/R porte sur son placement final. Aucun50%
présumé, test désigné2025+fermé, pas de source payante/activation/R2/cap modifié.
