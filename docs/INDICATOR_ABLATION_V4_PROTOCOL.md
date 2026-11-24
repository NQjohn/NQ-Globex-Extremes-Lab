# Références et ablations — protocole avant scores, 24 novembre 2026

## Périmètre verrouillé

Développement 2017–2018, validation 2019–2024 ; mêmes 1 551 séances,
23 cibles en quarantaine, mêmes ancres, proxy de volatilité explicite de 004/006,
W1=50 points totaux par zone et W2=50×ancre/27000. Tick 0,25 sans dépassement.
Aucun prix >=2025 décodé ; groupe frontière Parquet 1317 toujours non lu.
Aucune sélection de séances selon succès ou disponibilité des nouveaux facteurs.

## Identités réellement vérifiées

GitHub : NQjohn/indicators_TV arbre 54061ceac601ad950177f69d89c7aa8d430be1cc,
NQjohn/Kestrel arbre 1b89b3e2f87dbd4fc6dbc473d69b94d2bf9df11e,
NQjohn/josh_hod_lod arbre 572a77661607656c35a2ae4d84368f4001ccd019.
Blobs et copies privées : research/indicators/reference_sources_v4.json.
Sources brutes exclues de Git, pas de redistribution de code propriétaire.

Le navigateur intégré a ouvert le layout https://www.tradingview.com/chart/XnoIZcf0/
et appliqué le modèle 🧊. Alias présents : quant vwap, Separator, PD/PW H/L,
IMP, Refiner!, 15s, 5s. Refiner! affiche une erreur d'exécution. Aucun indicateur
n'a été ajouté, corrigé ou republié. Les paramètres ont été lus puis annulés.

- Quant : Session Levels + VWAP Sweeps. VWAP et ±2SD actifs, sweeps actifs,
  10 bougies d'attente ; zones de volume et références désactivées dans l'UI.
  Port des moments HLC3×volume sur barres 1m et sweeps confirmés, aux cutoffs.
  À 18h, seul l'état terminé antérieur est connu, pas le VWAP de la séance qui commence.
- Kestrel : les alias 15s/5s correspondent à la famille C8/C9 de rejet.
  Paramètres UI : lookback 240/720, ATR 28/84, attente 4/12, rejet 0,4ATR,
  réarmement 2ATR et 4/12 clôtures, nouvelle région 4ATR. Les seuls états natifs
  clôturés sont utilisés. Les volatilités GK/YZ/HAR du rebuild principal sont
  décalées de deux séances ; pas de VXN historique certifié, donc pas d'ajustement VXN.
- Josh : absent sous son nom dans le modèle actif. Deux copies personnelles
  sont listées dans My scripts : Direct et Universel reclaim v0.8 corrigé.
  Le blob Josh_actif V36 est une reconstruction de recherche, pas un original
  certifié. On porte EX/EQ et confirmation retardée sur cœur 5m clôturé ; le prix
  d'une ancienne bougie peut être conservé, mais la disponibilité reste celle
  de la confirmation. Aucune apparition provisoire en temps réel n'est reconstruite.
- LIT : Refiner! / OB refiner, version UI 8, ancre active 23 novembre 2026 15h55,
  deux bougies OB, extension 60, profil 20 tranches. Source accessible lue en entier.
  Aucun historique d'ancres manuelles horodatées 2017–2024 : **apport de cette
  référence manuelle non mesurable**. On ne fabriquera pas cet historique.

## Challenger LIT séparé et limites de fidélité

Le facteur `lit_auto` applique le profil de 20 tranches à une ancre automatique :
dernière bougie opposée dans les cinq barres 1m précédant une impulsion >1,5ATR14.
Deux bougies définissent le range OB ; les cinq barres à partir de l'ancre doivent
être clôturées avant disponibilité du profil. C'est un challenger, jamais la preuve
de performance du LIT manuel. Aucun ordre, stop ou exécution n'est implémenté.

Prix de vrais contrats non ajustés, sélection causale déjà gelée. Les états natifs
sont remis à zéro au changement de contrat, ce qui diffère du continu B-ADJ TradingView.
Les paramètres 2026 sont rétrocalculés comme hypothèses ; ils n'étaient pas
nécessairement publiés historiquement. Les recherches héritées ne rendent pas
la réserve finale vierge au niveau de tous les projets du propriétaire.
Les ports ne sont pas certifiés numériquement identiques au moteur Pine.
Les ADR et volatilités journalières deviennent inconnus après un label quotidien
non fiable, au lieu d'inventer un high/low. Imputation et indicateurs de manque sont
appris dans le train seulement ; les séances ne sont pas supprimées.

## EXP-20261124-007 — ablations de voisinage conjoint

Groupes : base (volatilité/prix, extrema déjà observés), Quant, Kestrel,
Josh confirmé, LIT auto challenger, marché (retours 1h/4h/6h, range, position,
volume, contexte de la séance précédente, jour de semaine).

Douze configurations fixées : base ; base+chacun des quatre groupes indicateurs ;
base+tous les quatre ; base+tous moins chacun des quatre ; base+marché ;
base+tous+marché. Le mot indicateurs inclut ici trois familles de référence
reproductibles avec limites, plus le challenger LIT clairement distinct.
Deux horaires × deux largeurs = **48 variantes**.

Même fenêtre passée de 504 exemples, minimum 60, quart des voisins (minimum 60),
IQR du train par variable, médiane du train pour valeurs manquantes et drapeaux
de manque ajoutés. Aucun calcul d'échelle global utilisant la validation future.
Les voisins portent les paires HOD/LOD ; choix du rectangle conjoint au tick,
avec censure prédictive par les extrema déjà observés à minuit. Les labels ne bougent pas.

## EXP-20261124-008 — autre piste, boosting conditionnel

Trois configurations : base ; base+marché ; base+tous+marché. Douze variantes.
HistGradientBoostingRegressor scikit-learn 1.9.0, loss absolute_error,
100 itérations, learning_rate 0,05, 7 feuilles maximum, min_samples_leaf 30,
l2_regularization 10, early_stopping false, graine 271828. Un modèle par extrême.
Réentraînement au premier cutoff admissible de chaque mois, uniquement avec
les exemples terminés avant ce cutoff, fenêtre 504.

Le dernier quart (minimum 30) du passé disponible sert de calibration séparée
des résidus appariés, le reste au fit. Minimum 180 exemples pour cette division ;
avant, repli documenté sur le voisinage avec les mêmes variables. Résidus de
calibration ajoutés aux deux prédictions centrales, puis optimisation du même
rectangle à largeur figée. Ces résidus ne sont ni des prix synthétiques de marché
ni des observations ajoutées au dénominateur ; ce sont des échantillons prédictifs.
Médianes de remplacement calculées sur fit seul, jamais sur calibration/futur.

## Analyse enregistrée

Tous les résultats sont conservés, y compris négatifs. Comparaisons appariées
avec le contrôle de la même famille ; ablations par retrait d'un groupe du tout.
IC bootstrap circulaire blocs 10, 2 000 répétitions, graine 271828 ; pas de correction
pour essais multiples, donc pas de conclusion confirmatoire sur le meilleur essai.
Publication, cibles inconnues, métriques marginales/conjointes, années et cohortes
sont séparées. Les modèles ne sont pas promus en production, même si 80 % apparaît.

Références techniques primaires :
https://www.tradingview.com/pine-script-docs/concepts/repainting/
https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html
