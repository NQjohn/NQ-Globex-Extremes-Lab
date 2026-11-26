# Model card — modèles de recherche

[Classement complet avec sources et commits](../reports/EXPLORATORY_MIDNIGHT_RANKING.md).

Dernier lot060 DD/DU termine sous gel7fc7871f5413e259b6dbc468e4806c754d6287f3 : baseline022 exacte291/76 succes W1/W2, blank et qualite285/74 avec zones exactement identiques, valeurs286/74 (18,4397 %/4,7711 %), ALL1551. Contraste principal valeurs moins qualite : +0,0644745pp IC95[-0,709220;+0,838169] W1,0pp[-0,838169;+0,838169] W2. Aucun gain robuste ni nouveau maximum ; references022W1=291/1551 et054W2=96/1551 inchangees,30 % nonatteints.

La source060 utilise uniquement les72closes5m completes du contrat courant, premierclose18:05 et dernier00:00, sans prix d ouverture ajoute ni ordre high/low suppose. DD/DU sont normalises par l ATR original de seances closes ; max(DD,DU) est le range des closes, pas deux informations independantes.2041/2065contextes minuit sont disponibles, dont1545/1551validation ; six grilles incompletes dans la validation ne retirent aucun jour. Audit independant4130snapshots/5363748paires ordonnees, source4colonnes et873000lignes apres fencefooter ; generique12408lignes/12360previsions,3102baselines022exactes et9270nouvelles sorties/216matrices mensuelles rejouees, erreurs poids/CDF0. Foret/coreScott partages explicitement ; source nominale, ATR/calendrier/vintages/receipts et selection repetitive restent limites.

Branche060 close negative sans nouvelles fenetres, lags, conventions ex aequo, resolutions, seuils, stages ou noyaux. Six absences de prevision et23cibles inconnues restent echecs dans1551 ; caps figes, final2025+ferme, aucune production. Suite1093tests au checkpoint060+adaptateur avec un avertissement joblib, apres101tests cibles ; aucune couverture de futurs ajoutsv55 n est presumee. [Rapport060](../reports/MIDNIGHT_CLOSE_DRAWDOWN_V53.md). Aucun runner predictif actif a cette consolidation ; Fedv54 metadata/PIT en attente, v55 prototype numerique seulement.

Dernier resultat source058/CPI finalise : baseline022exacte291/76, blank et qualite285/74 avec zones exactement identiques, valeurs286/77 (18,4397 %/4,9645 %) sur ALL1551. Contraste principal valeurs moins qualite : +0,0644745pp IC95[-0,709220;+0,838169] W1 et+0,1934236pp[-0,515796;+0,902643] W2. Aucun gain robuste ni nouveau maximum ; le contraste evalue age initial et niveau annuel conjointement, pas un effet du taux seul. Branche058 close sans variante age-seul/taux-seul/core/tendance/surprise/stage.

Source058 approuvee separement au niveau documentaire conditionnel R1 :108captures,97initiales requises,99versions append-only et2065minuits, tous disponibles ; ALL1551validation conserve. Disponibilite au prochain minuit civil NY pour chaque evenement, age ancre a la publication initiale, resolution dans chaque mois puis choix du mois le plus recent. Ni octets historiques immuables, ni receipts, ni instantane08:30 certifies. Le candidat registre/proof reste false immuable ; approbation externe distincte. Audit independant2065features/99identites ; generique12408lignes/12360previsions et3102baselines022exactes,9270nouvelles sorties/216controles mensuels rejoues, erreurs poids/CDF0. Foret/Scott partages, pas validation externe ; six absences et23cibles inconnues restent echecs.

Gel predictif058 8023b40ec0a4f6479a7b2668c2e6465c434d73c1 ; incident Windows du dispatch audit conserve avec journaux inchanges. Suite997tests au checkpoint058/059, puis23tests cibles du correctif ;101tests060 sont un checkpoint distinct. Rapport [CPI058](../reports/MIDNIGHT_CPI_CONTEXT_V51.md). Les branches058/059 sont negatives ; meilleurs022W1=291/1551 et054W2=96/1551 inchanges,30 % nonatteints, caps inchanges, final2025+ferme, aucuneproduction.

Dernier resultat audite059 : horloges des premiers bars extremes de la seance close precedente, branche negative close. Baseline022 exacte291/76 succes W1/W2 ; blank285/74 ; qualite288/75 ; valeurs282/75 (18,1818 %/4,8356 %), sur ALL1551. Valeurs moins qualite : -0,386847pp IC95[-1,225016;+0,451322] W1 et0pp[-0,773694;+0,838169] W2. Les deux intervalles incluent zero ; aucun nouveau maximum ni preuve de gain.

Source059 :1989/2065contextes par mode, dont1506/1551validation ;45absences (24contrats differents,21priors invalides) ne retirent aucune publication. Les phases sont les rangs des premiers bars5m ex aequo exacts, (indice+0,5)/N actif, pas des heures de ticks. Selection du vrai prior calendrier avant qualite, grille/OHLC meme contrat et pauses controles independamment sur4130snapshots ;107profils avec ex aequo H et91 L. Audit generique12408lignes/12360previsions ;3102lignes de baseline022 exactement reproduites,9270sorties nouvelles et216controles mensuels rejoues, erreurs poids/CDF0. Six absences de prevision et23cibles inconnues restent echecs dans1551. Foret/Scott et calendrier partages, pas validation externe.

Meilleurs inchanges W1=291/1551 (18,7621 %,022 Scott deviations), W2=96/1551 (6,1896 %,054 residual_curve_values).30 % nonatteints. Branche059 close sans grille de convention temporelle/lag/fenetre/cote/sous-groupe/stage ; calendrier/ATR/vintages/receipts et validation reutilisee restent limites. Caps inchanges, final2025+ferme, aucuneproduction. [Rapport059](../reports/MIDNIGHT_PRIOR_EXTREMA_CLOCK_V52.md).

Consolidation auditee jusqu au lot060 :430evaluations de58fichiers sauvegardes, controles/repetitions compris, pas430experiences independantes. Le lot060 audite est inclus ; validation repetee exploratoire, aucune confirmation independante.

057 / transitions sequentielles : controle exact022291/76 succes W1/W2 ; independant236/69 ; Markov259/69 (16,6989 %/4,4487 %), ALL1551. Main Markov moins independant : +1,4829pp IC95[+0,1289;+2,9658] W1, 0pp[-1,0961;+1,0961] W2. Markov reste sous Scott W1 de-2,0632pp[-3,9974;-0,1934], et sous meilleur054W2 de-1,7408pp[-3,2882;-0,2579]. Intervalles exploratoires apparies sans correction de selection, bootstrap circulaire blocs10,2000repetitions,seed271828.

Chaque methode/cap publie1545fois :1464sorties actives et81replis pour support insuffisant, sans repli numerique ; six absences et23cibles inconnues restent des echecs dans1551. Ces replis identiques font partie du traitement, aucune selection des seuls jours actifs. Audit generique9306lignes/9270previsions,3102controles022exacts et6180nouvelles sorties integralement reconstruites (5856actives/324replis),72bibliotheques mensuelles,51912704choix donneurs, erreur de masse0. Calendrier/foret/Scott partages explicites ; reconstruction independante ne vaut pas validation externe. Branche057close negative sans grille etat/K/seed/budget/signature/noyau/cap. Caps immuables, testfinal2025+ferme,30 % nonatteints, aucuneproduction.
[Rapport057](../reports/MIDNIGHT_PATH_TRANSITION_V49.md).

Historique054 : meilleurs exploratoires W1=291/1551 (18,7621 %,022 Scott deviations), W2=96/1551 (6,1896 %,054 residual_curve_values).
W2 HOD22,6306 %,LOD31,5280 %,jointIC95[4,8985;7,4790] ;6absences/23ciblesinconnues restent echecs. Vs031 +0,2579pp IC95[-0,3224;+0,9026].
Source/foret partagees,142024vecteurs et12360outputs reconstruits, poids/CDF0. Pas de gain robuste ou confirmation independante, validation repetee. Branche courbe/stage close. Caps immuables,testfinal2025+ferme,30 % nonatteints,aucuneproduction.
[Rapport054](../reports/MIDNIGHT_RESIDUAL_CURVE_V46.md).

Dernier lot040 : analogues des six heures observées, alignés ou DTW band1.
Aligné242/1551W1 (15,6028 %),64/1551W2 (4,1264 %) ; DTW244/68
(15,7318 %/4,3843 %), sous contrôle291/76 et meilleurs291/92.
DTW vsaligné +0,1289pp[-0,9026;+1,1605] /+0,2579pp[-0,6447;+1,2895],
aucun gain robuste.123–126voisins par prévision sur491–504candidats complets,
aucun repli activé.225tests,9306lignes/9270prévisions auditées ;6180sélections,
probabilités et masses reconstruites depuis inputs/paires choisies.
Baseline exact022 incluant climatologie. Les analogues utilisent24valeurs
horaires seulement, pas tout le contexte de la forêt, et une cadence différente.
Références18,7621 %W1 /5,9317 %W2 conservées,30 %non atteints,
final fermé, caps inchangés, aucune activation. Rapportv32.

Historique039 : expanding depuis2017 vs rolling504, même modèle/contexte.
Expanding265/1551W1 (17,0858 %),73/1551W2 (4,7066 %), sous contrôle291/76.
Deltas -1,6763pp[-2,9658;-0,3868] /-0,1934pp[-1,2250;+0,9026].
Fits491–2000paires, médiane1246, support effectif médian339,95contre190,09
au contrôle. Plus d'historique n'améliore pas ce protocole à capacité fixe.
221tests,6204lignes/6180prévisions auditées, comptes/bornes des antécédents
et climatologies reconstruits ;3102contrôles exacts022 incluant climatologie.
Références18,7621 %W1 /5,9317 %W2 conservées,30 %non atteints,
final fermé et caps inchangés, aucune activation. Rapportv31.

Historique038 : critère absolu des splits, contexte complet022 conservé.
L1 : 288/1551 W1 (18,5687 %),78/1551 W2 (5,0290 %), sous meilleurs291/92.
VsL2 -0,1934pp[-1,0961;+0,7737] /+0,1289pp[-0,8382;+1,0316], aucun
gain robuste établi. Support original complet conservé, support effectif
médian190,56L1 vs190,09L2.26succès gagnés/29perdusW1,29/27W2.
218tests passent,6204lignes/6180prévisions auditées ;3102contrôles exacts
sur zones/caps/masses/probabilités. Références18,7621 %W1 /5,9317 %W2
conservées,30 %non atteints, final fermé, aucune activation. Rapportv30.

Historique037 : classifier des états et GMM conditionnelle de sévérités,
scénarios prédictifs Sobol, jamais observations inventées. Compact251/1551W1
(16,1831 %),68/1551W2 (4,3843 %) ; mélange242/1551W1 (15,6028 %),57/1551W2
(3,6750 %), sous contrôles. Mélange vs compact -0,5803pp[-1,8698;+0,6447]
W1 et-0,7092pp[-1,8698;+0,5158]W2, sans gain établi. Aucun repli GMM ni
saturation de log-sévérité observé,384–385points/scénarios par publication.
215tests,9306lignes/9270prévisions auditées ;6180masses/scénarios compact+
mélange reconstruits, erreur de masse2,22e-16, états exacts. Baseline exact022.
Contexte compact et lissage/scénarios sont des limites : pas de rejet universel
des mélanges conditionnels. Références18,7621 %W1 /5,9317 %W2 conservées,
30 %non atteints, caps inchangés, final fermé, aucune activation. Rapportv29.

Historique036 : adaptation de masse par âge ou ratio récent/ancien.
Âge259/1551W1 (16,6989 %),71/1551W2 (4,5777 %) ; ratio264/1551W1
(17,0213 %),75/1551W2 (4,8356 %), sous contrôle exact022=291/76.
DeltaW1 âge -2,0632pp[-3,2237;-0,8382],ratio -1,7408pp[-3,0319;-0,5158].
Support effectif médian190,09contrôle,68,21âge,68,67ratio ; concentration
sans gain de couverture.211tests,9306lignes/9270prévisions auditées,
9270masses et vecteurs d'états recalculés séparément, erreurs<4,45e-16.
72fits reconstruits, mêmes paires, aucun tuning post-score de63/clips/C.
Références18,7621 %W1 /5,9317 %W2 conservées,30 %non atteints,
final fermé et caps inchangés, aucune activation. Rapportv28.

Historique035 : partitions log-amplitude/balance, paires historiques originales.
Nouveau modèle263/1551W1 (16,9568 %),72/1551W2 (4,6422 %), sous contrôle.
Vs022 : -1,8053pp[-2,9014;-0,7092] W1, -0,2579pp[-1,2250;+0,7092] W2.
24succès gagnés/52perdusW1,29/33W2. Variation totale moyenne des quatre
masses d'états0,03133, diagnostic de distribution et non gain calibré.
Contrôle exact022 zones/caps/masses/probabilités sur3102lignes ;207tests,
6204lignes/6180prévisions vérifiées. Aucun paramètre ajusté après gel.
Références18,7621 %W1 /5,9317 %W2 conservées,30 %non atteints, caps
inchangés, final fermé, aucune activation. Rapportv27.

Historique034 : raffinement de la même masse Scott, contrôle exact022.
Refined289/1551 W1 (18,6331 %),77/1551 W2 (4,9645 %) : aucun nouveau maximum.
Vs contrôle -0,1290pp[-0,4513;+0,1934] /+0,0645pp[-0,2579;+0,3885].
988zones changéesW1 et1211W2, déplacements médians2/1,75points.
203tests passent ;6204lignes et6180masses indépendamment vérifiées,
erreur maximale2,22e-16, aucune diminution de masse. Gain de masse moyen
1,903e-5 non calibré, pas une probabilité de succès certifiée. Pas de
garantie globale de l'optimiseur. Références18,7621 %W1 /5,9317 %W2
conservées,30 %non atteints, caps inchangés, final fermé, aucune activation.

Historique033 : EURUSD/or CFD pré-minuit, couverture partielle2023–2024.
Prix complets276/1551 W1 (17,7950 %),72/1551 W2 (4,6422 %), sous022 et031.
Vs blank :W1 -0,5803pp[-1,0961;-0,0645],W2 -0,2579pp[-0,6447;+0,0645].
Vs disponibilité seuleW1 +0,1290pp[-0,1934;+0,4513], pas un gain établi.
Baseline exact022 sur3102lignes ;1190séances avant sources ont parité
entre les trois designs augmentés.358dates avec prix externes,1193sans.
200tests passent,12408lignes/12360prévisions vérifiées, caps et test fermés.
Références18,7621 %W1 /5,9317 %W2 conservées,30 %non atteints, pas d'activation.
Rapportv25, spreads/volume exclus, délai60s supposé et reçus non certifiés.

Historique032 : horloge de variance restante, seule17,7305 %W1 /4,1908 %W2,
ajustée par variance préfixe17,7950 %/5,2869 %. Aucun nouveau maximum.
ContrôleATR exact022 sur3102lignes, zones/masses/probabilités comprises.
UpdatedW2 vs contrôle +0,3868pp[-0,8382;+1,6119], vs031 -0,6447pp
[-2,1293;+0,8382] : aucun gain robuste établi.196tests passent,
9306lignes/9270prévisions auditées. Références18,7621 %W1 /5,9317 %W2,
test2025+ fermé, caps inchangés,30 %non atteints. Rapportv24.

Historique031 : quatre évaluations de calibration causale des erreurs closes.
W1 uniforme16,9568 %, conditionnelle17,2792 % : référence022 conservée18,7621 %.
W2 uniforme5,5448 %, conditionnelle5,9317 % (92/1551) : nouveau maximum
exploratoire, +0,3868pp vs027, IC95[-0,9026;+1,7408]pp incluant0.
191tests passent,6204lignes/6180prévisions vérifiées. Sources historiques
as-of rétrospectives, sélectionnées sur validation consultée, jamais un
historique réel de publications prospectives. W2 hérite du délai natif60s
supposé et des réceptions non certifiées. Test2025+ fermé, caps inchangés,
30 %non atteints, aucune activation. Rapportv23.

Historique030 : six évaluations de combinaison de distributions, sans gain.
Meilleurs observés conservés : **18,76 % W1** et **5,54 % W2**.
**30 % non atteints.** 187 tests passent, test final fermé, caps inchangés.

Dernier lot : 029, quatre évaluations de géométrie Powell apprise, sans gain.
Meilleurs observés conservés : **18,76 % W1** et **5,54 % W2**.
**30 % non atteints.** Test final fermé, caps inchangés, aucune activation.

Bilan027/028 : dix évaluations de texture OHLCV5s et contrôle compact.
Meilleurs observés : **18,76 % W1** et **5,54 % W2** (86/1551).
Le gain W2 sur l’ancienne référence est d’une seule séance, incertain.
Le contrôle natif reste non concluant ; réception historique non certifiée.
**30 % non atteints.** 175 tests passent, test final fermé, caps inchangés.

Dernier lot : 027, huit évaluations de texture OHLCV5s.
Meilleurs observés : **18,76 % W1** (022) et **5,54 % W2** (027, 86/1551).
Le gain W2 est d’une seule séance, incertain ; la réception native n’est pas certifiée.
**30 % non atteints.** 175 tests passent, test final fermé et caps inchangés.
[Rapport du lot027](../reports/MIDNIGHT_NATIVE_TEXTURE_V18.md).

Dernier lot026 : quatre évaluations de calendriers annoncés, sans gain.
Meilleurs conservés18,76 %W1 /5,48 %W2 ;30 %non atteints.167tests passent.
Rapport :reports/MIDNIGHT_ADVANCE_CALENDAR_V16.md.


Dernier lot :025, quatre évaluations supplémentaires sans gain.
Meilleurs conservés18,76 %W1 /5,48 %W2 ;30 %non atteints.163tests passent.
Rapport :reports/MIDNIGHT_DISTRIBUTION_FOREST_V15.md.


Dernière recherche : 023/024, douze évaluations supplémentaires sans gain.
Références conservées : 18,76 % W1 et 5,48 % W2 ; 30 % non atteints.
159 tests réussis ; test final fermé et caps inchangés. Voir
reports/MIDNIGHT_HOURLY_V13.md et reports/MIDNIGHT_TRANSFORM_KERNEL_V14.md.


25 novembre 2026 — reprise cible 30 %, expériences 021/022.
16 évaluations supplémentaires sur les mêmes 1551 séances. Nouveau meilleur
observé W1 : 18,7621 % (291/1551), smooth_scott ; W2 : 5,4803 %
(85/1551), smooth_half_scott, expérience EXP-20261125-022.
Gains +0,7737 / +0,3224 pp ; IC95 appariés [-0,58;+2,26] / [-1,10;+1,81]
incluent zéro. Résultats exploratoires, aucune promotion ni activation.
30 % non atteints ; test final fermé, caps inchangés, absences pénalisées.
152 tests passent ; 24816 lignes et 24720 prévisions des deux lots auditées.
Rapports : reports/MIDNIGHT_HONEST_V11.md et reports/MIDNIGHT_SMOOTH_V12.md.

Les variantes 022 conservent la forêt de référence 504 séances et lissent
la masse prédictive, sans changer les largeurs. En 2024, meilleur W1 global :
6,56 %. La sélection sur validation consultée ne prouve pas la généralisation.


25 novembre 2026 — objectif utilisateur : 30 % de couverture conjointe à minuit.
Trois agents ont étudié les densités conjointes, les quantiles/copules et la sélection
causale d’experts, puis les scores de couverture, la géométrie et les paires HOD/LOD.
36 évaluations terminées (34 nouvelles, 2 contrôles), sur les mêmes 1 551 séances.
Meilleur nouveau W1 : 17,34 % ; référence conservée : 17,99 % (279/1 551).
Meilleur nouveau W2 : 4,51 % ; référence conservée : 5,16 % (80/1 551).
Objectif 30 % non atteint. Aucun nouveau modèle promu, aucune activation en production.
143 tests réussis ; 55 836 lignes et 55 620 prévisions vérifiées, sans violation détectée.
Les 23 cibles non certifiables et les prévisions absentes comptent comme échecs.
Test final fermé ; caps, ticks et publication à minuit inchangés. Le modèle de 18h
et l’afficheur TradingView restent à leur version antérieure.
Voir reports/MIDNIGHT_TARGET30_V9.md et results/MIDNIGHT_TARGET30_V9_SUMMARY.json.

25 novembre2026. **Statut expérimental, production désactivée**. Les meilleurs
scores sont sélectionnés sur une validation déjà consultée, pas sur le test final.

| Publication | Version | Candidat W1 | Joint /1551 | IC95 joint |
|---|---|---|---:|---|
|18h NY|EXP-20261125-014|scaled_leaf_gjr_sigma__vol_clock|11,86%|[9,35%;14,44%]|
|00h NY|EXP-20261125-013|leaf_forest__deviations|17,99%|[14,83%;21,15%]|

Même forêt128 arbres profondeur6, feuille20, maxfeatures0,8, seed271828,
refit mensuel, 504 observations closes, mintrain60, secours voisins<180.
À18h, normalisation des cibles signées par σGJR disponible à chaque cutoff ;
àminuit, extensions positives depuis les extrêmes connus, puis reconstruction
des extrêmes de toute la séance. Les états réalisés ne servent qu'au scoring.
Contexte v7 conservé avec les ajouts définis dans les protocoles v8.

**W1=50 points totaux par zone, W2=50×ancre/27000, ticks0,25 sans dépassement.**
La normalisation de cible ne change pas le cap. Les meilleurs W2 antérieurs
restent2,97%à18h et5,16%àminuit ; aucun nouveau modèle W2 promu.
Les nouvelles échelles manquantes utilisent le proxyATR avec signal explicite,
pas une valeurGJR/HAR inventée. Le compte `target_scale_missing_train` décrit
la fenêtre historique fournie ; le fit mensuel conserve sa propre date de gel.

Gains W1 appariés : +0,77pp IC95[-0,58;+2,13] / +0,90pp[-0,13;+2,00].
Pas de preuve d'amélioration robuste, ni d'objectif80% atteint. Les IC ne
corrigent pas la sélection parmi52 nouveaux essais et les recherches antérieures.
En2024 :6,56%à18h et7,72%àminuit, loin du résultat2019. Aucun modèle live activé.

Test NQ>=2025 fermé. Caches2017–2024 privés, contrats outright non ajustés,
calendrier v2 partiellement certifié,23 cibles inconnues comptées comme échecs.
Journaux immuables et manifestes013/014 ; 80652 lignes et80470 prévisions auditées.
Voir `reports/MARKET_MATH_V8.md` et les deux protocoles dans `docs/`.

## Historique — baseline-v0.1

Statut : expérimental ; production désactivée. Usage : recherche des extrêmes, aucun ordre.
Trois familles prix+ATR ; A 18h et B minuit ; caps W1/W2 ; min_train=60.
Distances de cibles réelles normalisées par ATR historique ; grille .25.
Pas de calibration probabiliste ni garantie conformale. Données et calendrier doivent être audités.
Évaluation stricte et promotion en attente. Aucun indicateur propriétaire substitué ou redistribué.
Les résultats exploratoires seront explicitement étiquetés et séparés du test final.

041 termine : baseline exact022291/76 succes W1/W2 ; blank289/73 ; references Quant/Kestrel280/80 (18.0529 %/5.1580 %). References-vs-blank delta -0.5803pp IC95[-1.4829;+0.3868]W1 et +0.4513pp[-0.3868;+1.2895]W2 : aucun gain robuste ni nouveau maximum.228 tests avant scores ;9306 lignes/9270 previsions auditees, controles exacts zones/probabilites/climatologie/masses, caps/ticks/fences/annees/etats/futur/hashes verifies. Neuf copies source et16392 groupes natifs rejoues. Pas de correction de port justifiee ni de parite Pine/receipts certifiee. References022W1/031W2 conservees,30 %non atteints, final ferme, aucune activation. Rapport MIDNIGHT_REFERENCE_CONTEXT_V33.

042 termine : baseline exact022291/76 succes W1/W2 ; transport280/74 (18.0529 %/4.7711 %), learned266/79 (17.1502 %/5.0935 %). Aucun nouveau maximum. Transport-vs-baseline -0.7092pp IC95[-2.2566;+0.7737]W1,-0.1289pp[-1.1605;+0.9671]W2. Learned-vs-transport -0.9026pp[-2.0632;+0.2579]W1,+0.3224pp[-0.5158;+1.1622]W2 ; learned-vs-baseline W1 -1.6119pp[-3.0303;-0.2579].234 tests avant scores,9306 lignes/9270 previsions auditees ;6180 projections/supports/etats/masses CDF reconstruits,1545 poids transport verifies,72 fits mensuels par modele, aucun repli, erreur masse max4.45e-16. Les poids learned sont recalcules par le sampler fige, pas un modele externe.2019 identites des cibles recontrolees. Caps/ticks/fences/annees/etats/futur/hashes valides. Pas de retuning apres gel a5f4f50. References022W1/031W2 conservees,30 %non atteints, final ferme, aucune activation. Rapport MIDNIGHT_FUTURE_TRANSPORT_V34.

043 termine : le critere decisionnel ne depasse pas L2 de facon robuste. Controle exact022 :291/76 succes W1/W2 ; custom L2 :259/68 (16.6989 %/4.3843 %) ; decision :254/70 (16.3765 %/4.5132 %). Decision moins L2 : -0.3224pp, IC95[-1.5490;+0.9671] en W1 ; +0.1289pp[-0.9026;+1.1605] en W2. Les deux custom perdent W1 face a Scott, mais ce contraste change aussi le rendu et les cibles.241 tests avant scores ;9306 lignes et9270 previsions auditees. Reconstruction de6180 decisions,288 ajustements mensuels par cap,36864 arbres,1061838 noeuds et549351 feuilles ; erreur de score maximale nulle. Le fit est partage avec le code fige ; recompenses, propositions, objectifs, feuilles et routage sont controles separement. Pas de validation externe. Les scores custom ne sont ni densites ni probabilites calibrees. Aucun parametre change apres gel9e39445. References022W1/031W2 conservees,30 % non atteints, test final ferme, aucune activation. Rapport MIDNIGHT_COVERAGE_POLICY_V35.

044 termine : aucun nouveau maximum. Controle exact022 :291/76 succes W1/W2 ; chronologique :237/66 (15.2805 %/4.2553 %) ; permutation fixe :235/59 (15.1515 %/3.8040 %). Chronologique moins permute : +0.1289pp, IC95[-0.9671;+1.2250] en W1 ; +0.4513pp[-0.2579;+1.1605] en W2. Aucun gain robuste du biais chronologique etabli. Les deux modeles perdent W1 face a Scott ; ce contraste change aussi contexte, rendu et objectif.251 tests avant scores,9306 lignes et9270 previsions auditees ; source horaire et legacy reconstruits. Rejeu de6180 sorties et288 ajustements, tous finis, zero repli.121 succes declares par optimiseur,167 sorties finies non convergees au budget200 ; en W1,65/72 atteignent cette limite pour chaque ordre. Erreur de score maximale2.23e-16, objectif1.78e-15, zero ambiguite argmax. Fit partage, support/scaling/recompenses/forward/rendu controles separement, aucune validation externe. Cette limite numerique interdit un rejet universel des sequences supervisees. Aucun parametre change sous044 apres gel8df39b5. References022W1/031W2 conservees,30 % non atteints, test final ferme, aucune activation. Rapport MIDNIGHT_TEMPORAL_COVERAGE_V36.

045 finalise le26novembre2026, gel e8bd3cd : le budget2000 resolut les arrets a200 sans gain de couverture. Chronologique237/66 succes W1/W2 (15.2805 %/4.2553 %), identiques044 ; permute234/59 (15.0870 %/3.8040 %), un succes W1 perdu, delta -0.06447pp IC95[-0.19342;0]. Baseline exact022291/76. Les288 ajustements declarent succes en118a549iterations ; objectif moindre pour162, egal dans tolerance pour126, aucun accroissement. Les121 controles naturels,2606publications correspondantes, sont reproduits sans refit200. Meilleure optimisation du risque ne produit donc aucun nouveau maximum ici.259 tests avant scores ;9306 lignes/9270 previsions auditees,6180 sorties et288fits nouveaux rejoues ; zero repli, erreur score max2.23e-16, objectif3.56e-15. Fit partage explicitement, calculs support/scaling/recompenses/forward separes, pas validation externe ni preuve optimum global. Interruption avec handle absent consignée : cinq journaux deja presents retrouvent exactement leurs SHA apres reprise du meme gel ; seul le modele incomplet fut reproduit. Note de reprise ajoutee au reporter apres scores, sans changer modele/config. References022W1/031W2 conservees,30 %non atteints, caps inchanges et test final ferme, aucune activation. Rapport MIDNIGHT_TEMPORAL_BUDGET_V37.

046 termine, gel fbe0670 : ajout lineaire de geometrie au head CNN sans gain robuste. Baseline exact022291/76 succes W1/W2 ; blank914237/66, memes zones que045chronologique722 ; physical914216/69 (13.9265 %/4.4487 %). Physical moins blank : -1.3540pp IC95[-2.5790;-0.1289] en W1, +0.1934pp[-0.6447;+1.0316] en W2.758/569 zones changees ;28gagnes49perdus en W1 et22/19 en W2.269 tests avant scores ;9306 lignes et9270 previsions auditees, source horaire/legacy reconstruits,4082vecteurs physiques recontroles.6180 sorties et288 fits rejoues,144paires matched supports/scalers/init identiques,144fits blank avec192coefficients ajoutes nuls. Tous288 declarent succes, zero repli,118a549iterations ; erreur score max2.23e-16, objectif1.78e-15. Fit partage, geometrie/forward/rendu controles separement ; pas validation externe. Echec concerne ajout LINEAIRE, sans interaction ni monotonie imposees ; aucune preuve que geometrie universellement inutile. Aucun retuning sous046. References022W1/031W2 conservees,30 %non atteints, caps et final2025+ inchanges, aucune activation. Rapport MIDNIGHT_PHYSICAL_CONTEXT_V38.

047 termine, gel 0718c81 : aucun gain du biais conditionnel avant tanh. Baseline exact 022 : 291/76 succes W1/W2 ; blank728 : 237/66 ; physical728 : 219/61 (14.1199 %/3.9329 %). Physical moins blank : -1.1605 pp, IC95 [-2.5790 ; +0.1289] en W1 et -0.3224 pp [-1.3540 ; +0.7092] en W2. Les changements de zones touchent 902/756 seances, avec 43 gains et 61 pertes W1, 27/32 W2.

279 tests avant scores ; 9306 lignes et 9270 previsions auditees. Reconstruction de 6180 sorties et 288 fits, avec 144 paires matched et 144 Gblank nuls. Tous les fits declarent succes, sans repli, en 118 a 726 iterations. Erreurs maximales : score 2.23e-16, objectif 1.78e-15, shift 0. Parmi les activations d entrainement repetees, abs(tanh)>.99 concerne 8.8623 % en physical et 11.0288 % en blank ; ce diagnostic ne constitue ni nouvelles observations ni metrique de trading.

Le premier audit a echoue avant replay sur une cle de manifeste mal nommee. Correction du lecteur seul, puis audit complet reussi : modeles, configuration et journaux inchanges. Incident conserve dans CONDITIONAL_GEOMETRY_V39_AUDIT_INCIDENT. Fit partage explicite, references 045/046 sans refit et aucune validation externe. Ce contraste unique est clos sans grille de variantes. References 022W1/031W2 conservees, 30 % non atteints, caps et test final 2025+ inchanges, aucune activation. Rapport MIDNIGHT_CONDITIONAL_GEOMETRY_V39.

048 termine, gels ed7a29b puis6c89298 : calibration des propres probabilites022 closes sans gain. Baseline exact022 :291/76 succes W1/W2 ; biais :287/75 (18.5042 %/4.8356 %) ; matrice :281/73 (18.1173 %/4.7066 %). Biais moins baseline : -0.2579 pp IC95[-0.8382;+0.3240]W1, -0.06447 pp[-0.7092;+0.5158]W2. Matrice moins biais : -0.3868 pp[-1.2250;+0.4513]W1 et -0.1289 pp[-0.8382;+0.5803]W2 ; aucun gain robuste.

300 tests avant scores,9306 lignes/9270 previsions auditees.6180 nouvelles sorties et144 calibrations communes aux caps rejouees,1545 backbones et3090 zones controles ; source y/w immutables. Tousfits declarent succes, zero repli ;5a8iterations biais et31a99matrice. Erreurs max objectif2.23e-16, gradient1.13e-16, CDF3.34e-16. Archive2065lignes,434probabilites pre2019 generees et1545copies022validation, toutes absences preservees ; SHA baa06d38... ; premierfit2019dispose252sourceforecasts deja clos. Aucunancien2019-2024 refit pour reconstruirearchive ; backbone rejoue pouraudit expose.

Diagnostics sur1528ciblesconnues seulement : Brier brut0.51516226, biaisproj0.51484405, matriceproj0.51807731 ; logloss0.88995439,0.89063244,0.90510747. Une cible realisee non supportee parpoidsorigine reste cependant couverte enW1 pourbiais/matrice : pas assimiler etatnon-supporte et echecdezone. Masse projetee retiree moyenne1.56e-13biais/1.65e-8matrice, sans creationdesupport. Fit/transformexactetselectionScott partagesdisclosés, selectionclosee/softmax/poids/CDF controlesseparement ; pasvalidationexterne oucalibrationgarantie. Les regles/calendrier/vintages/receipts restentlimites. References022W1/031W2 conservees,30 %nonatteints, caps etfinal2025+ inchanges,aucuneactivation. Rapport MIDNIGHT_STATE_CALIBRATION_V40.


049 termine, gels bdb9938 puis 6f158e0 : deux lois Scott conservent leurs poids et bandes propres. Controles exacts 022 : 291/76 succes W1/W2 ; 027 compact : 262/86. Melange fixe : 273/81 (17.6015 %/5.2224 %) ; appris : 268/82 (17.2792 %/5.2869 %). Appris moins fixe : -0.3224 pp IC95 [-0.7092;0] W1, +0.0645 pp [-0.3868;+0.4513] W2. Aucun nouveau maximum, aucun retuning sous 049.

322 tests reussis ; archive 2065 lignes avec 6204 parites exactes de sources. Audit final : 12408 lignes et 12360 previsions, 6180 sorties de melange reconstruites, 3056 densites source verifiees, 72 ajustements mensuels. Erreurs maximales masse 0, logdensite 7.11e-15, objectif 1.12e-15. Tous les optimiseurs declarent succes, aucun repli ; alpha min/mediane/max 0.309171/0.492890/0.905018, aucun endpoint. Aucun double-zero dans les fenetres effectivement utilisees par ces 72 fits ; un cas pre2019 reste conserve dans archive.

Cadence du premier cutoff publiable mensuel, cache intra-mois, metadonnees de composants/grilles, objectifs et KKT controles. Replay de foret et optimisation partages explicitement ; selection closee, densite, bandes, grilles et CDF controles separement, sans validation externe. Les limites calendrier/ATR/vintages/receipts et validation reutilisee restent. References 022 W1 / 031 W2 conservees, 30 % non atteints ; test final 2025+ ferme, caps inchanges, aucune production. Rapport MIDNIGHT_KERNEL_MIXTURE_V41.


050 termine, gels 0990ac0 puis a575613 : parts horaires de variance de la derniere seance cloturee sans nouveau maximum. Baseline exact022 :291/76 succes W1/W2 ; blank :282/69 ; disponibilite :285/73 ; valeurs :279/78 (17.9884 %/5.0290 %). Valeurs moins disponibilite : -0.3868 pp IC95 [-1.1622;+0.3868] W1, +0.3224 pp [-0.3868;+1.0316] W2. Aucun gain robuste. Les differences modifient1012/1270paires de zones, avec17gains/23pertes W1 et19/14 W2.

343 tests reussis dont21nouveaux.4130lignes de variables reconstruites independamment, tous champs et valeurs historiques preserves. Sur1551seances de validation, contexte disponible1506fois ;45absences (24contratsdifferents,21qualitepriorinvalide). Aucune substitution ancienne ni omission de publication pour absence du contexte. Grille/pauses/domaine ferme avant qualite, increments sans gap ni roll, parts et metadonnees controles.

Audit final :12408lignes,12360previsions,9270sorties nouvelles et4635queries de modele rejouees, erreur CDF maximale0. Baseline exact022, regles de caps/ticks/publication et metriques annuelles/etats/futur controles. Replay foret/Scott partage et masques/bandes/grilles/CDF independants explicites ; pas validation externe. Aucun retuning sous050, ni nouvelle certification du calendrier. References022W1/031W2 conservees,30 %nonatteints,test final2025+ferme,caps inchanges,aucune production. Rapport MIDNIGHT_PRIOR_PHASE_V42.


051 termine, gel ee6c4d7 : transport local LOO sans gain. Baseline et controle zero exactement022 :291/76 succes W1/W2 ; actif278/67 (17.9239 %/4.3198 %). Actif moins zero : -0.8382 pp IC95 [-1.6119;-0.1273] W1, -0.5803 pp [-1.3540;+0.1934] W2.14gains/27pertes et1027zoneschangees W1 ;15/24et1278 W2. Cette variante est close sans nouvelle grille de transports/ridge/predicteurs apres resultat.

360 tests passes ;9306lignes/9270previsions auditees, quatre controles source exacts.6180sorties custom dont3090actives reconstruites,1545controles zero bitwise,72supports mensuels alignes.600235exclusions OTHERrow et572920regressions explicites4x4 controlees. Erreur support max5.83e-13, CDF0, neff direct2.28e-13 ; aucun boundary straddle reel ni repli numerique de tout un etat. Probabilites detats, poids etneff source conserves.

Correction effectivement active :388scenarios modifies en mediane par publication ; decalage log maximal par publication median1.042765 etmax3.790302 ; deplacement maximal en unitesATR median1.057518, P959.330590, max78.140561.47queries horsboite des coordonnees du support. Ces amplitudes restent finies mais montrent une extrapolation possible ; pas de clipping ou nouveau cap de severite apres scores. Les largeurs des zones publiees restent sous leurs caps. Scenarios ajustes ne sont pas de nouvelles observations, et repetitions des supports/solves ne gonflent pas le nombre de seances.

Foret/adapteur partages exposes ; scalers, alignement, LOO avec intercept, grilles et CDF controles separement. LOO retire la reponse numerique de la regression conditionnelle, mais pas sa dependance historique via les etats ou les partitions originales. Pas de validation externe. Limites calendrier/ATR/vintage/receipt heritees. References022W1/031W2 conservees,30 %nonatteints,final2025+ferme,caps inchanges,aucune production. Rapport MIDNIGHT_LOCAL_TRANSPORT_V43.


052 termine, gels97ff2e9 puisfe4a697 : calendrier initial GDP/Personal Income and Outlays sans nouveau maximum. Baselineexact022291/76,blank284/75,disponibilite283/66,calendrier287/72 succes W1/W2 (18.5042 %/4.6422 %). Calendrier moins disponibilite : +0.2579 pp IC95 [-0.5803;+1.0961] W1, +0.3868 pp [-0.3224;+1.0961] W2 ; aucun gain robuste.27gains/23pertes et998zoneschangees W1 ;20/14et1250 W2. Les deux scores restent sous leurs references globales.

376tests reussis ;12408lignes/12360previsions auditees,9270sorties nouvelles et4635queries rejouees, erreur CDF0.4130lignes de variables preservees/reconstruites et72dates verifiees contre pages3PDF rendues ; known775/1551envalidation. Mois vides/doubles et directions absentes en annee connue preserves, all1551seances conservees. Octets historiques exacts restent noncertifies, initialplan seulement : aucune publication effective, reschedule, heure, surprise ou valeur GDP/PIO inventee.

Foret/Scott partages discloses, masques/missingness, faitsvisuels, calendrier causal/bandes/grilles/CDF controles independamment. Aucun retuning famille/annee/proximite sous052, aucune validation externe. References022W1/031W2 conservees,30 %nonatteints, caps etfinalNQ2025+fermes/inchanges,aucuneproduction. Rapport MIDNIGHT_PLANNED_BEA_V44.


053 terminé, gels 92d29e2 puis 164823a : contexte inter-échéances sans nouveau maximum. Baseline exact022 : 291/76 succès W1/W2 ; blank : 284/75 ; qualité : 286/73 ; valeurs : 285/85 (18.3752 %/5.4803 %). Valeurs moins qualité : -0.0645 pp IC95 [-0.8382;+0.7092] W1, +0.7737 pp [0;+1.4829] W2. Le second intervalle touche zéro et ne corrige pas la sélection. Aucun gain robuste établi ; W2 reste sous la référence031 à92succès.19gains/20pertes et1009zoneschangées W1 ;23/11et1281 W2.

406 tests réussis. Les4130lignes de variables sont reconstruites indépendamment par dictionnaires de timestamps et arithmétique scalaire, erreur maximale4.45e-16. Contexte disponible1543/1551envalidation, huit next_absent ; aucune séance exclue pour cette absence. Sources8730005m/282849935s prouvées pré2025 par métadonnées AVANT prix,46216clés demandées/43648retrouvées sur toute la période,2029contexts disponibles àminuit etaucunà18hcommefixé.

Audit final :12408lignes/12360prévisions,9270sorties nouvelles/4635queries rejouées, CDF0 etcontrôles022exacts. Prix raw nonajustés, same5sbucket et lag60supposé ne sont pas quotes synchrones ou receipts certifiés. Volumes limités aux mêmes records observés, aucune barre manquante traitée comme zéro. Parseur de maturité relatifas_of nonsecuritymastercertifié ; aucun alias observé ne vaut certification générale. Pas de nouveau TR/ATR, de changement de calendrier ou de sourcefront.

Foret/Scott etparseur/I/O partagés exposés, sélection de clés et features/masques/bandes/grilles/CDF indépendants vérifiés. Validation réutilisée, pas confirmation indépendante. Pas de grille de fréquence/lag/seuil/courbe après résultat. Références022W1/031W2 conservées,30 %nonatteints,test final2025+fermé,caps inchangés,aucuneproduction. Rapport MIDNIGHT_NEXT_CURVE_V45.


055 termine : gap signe inter-seances, aucune nouvelle reference. Baseline022 exacte :291/76 succes W1/W2 ; blank285/74 ; qualite285/71 ; valeurs289/79 (18.6331 % et5.0935 %). Valeurs moins qualite : +0.2579pp IC95[-0.5158;+1.0316] W1, +0.5158pp[-0.2579;+1.2895] W2. Aucun gain robuste, references022W1=291/1551 et054W2=96/1551 conservees. Branche gap close sans seuil, signe, fenetre, annee ou week-end additionnel.

Source initiale zero-context preservee avec incident et SHA ; correction UTCns exacte puis regeneration r1 et audit independant avant score. Gel source30f2ce7, revision8479e13, gel final152790d. Cache b4ffea..., contexte disponible1506/1551, aucunjour exclu. Incident postscore uniquement comparaisons de chemins Windows normalisees, aucun journal/modele/score change. Audit generique12408lignes/12360previsions, lineage4130 et zero violation ;3102lignes controle022 exactes et9270sorties nouvelles avec CDF0. Foret/source labels partages et limites divulgues. Suite481tests lors de preparation056 et22audit tests apres correction chemins. Calendrier et bar-end restent partiellement certifies ; gap de bars et non settlement. Final2025+ferme, caps inchanges,30 % non atteints, aucune production. Rapport MIDNIGHT_INTERSESSION_GAP_V47.


056 termine et audite : activite des records OHLCV1s, aucun gain. Baseline022 exacte291/76 succes W1/W2 ; blank et qualite282/69 avec zones exactement identiques ; valeurs281/71 (18.1173 %/4.5777 %). Valeurs moins qualite : -0.0645pp IC95[-0.9026;+0.7737] W1, +0.1289pp[-0.5803;+0.8382] W2. Aucun intervalle ne separe zero et aucun nouveau maximum ; references022W1=291/1551 et054W2=96/1551 conservees. Branche activite close sans fenetre, ratio, seuil ou stage additionnel.

Gels sourcec3c3f67 et final80bb33f ; cache69395cdf... et manifestb8975b4a..., source4colonnes metadata/count apres footerreserveguard.2055/2065contextes minuit et1545/1551validation,0a18h. All4130features/source metadata reconstruites avec erreur0, aucun prix/volume dans helper. Audit general12408lignes/12360previsions et zero violation,3102controles022exacts et9270nouvelles sorties avec erreurCDF0. Foret/labels partages et limites divulgues.481tests avant sourcefreeze puis22tests apres correction separateur audit, aucun modele change. Counts OHLCV1s ne prouvent ni transactions ni secondes uniques ; calendrier/ATR/vintage/receipts limites persistantes. ALL1551, caps figes, final2025+ferme,30 % nonatteints, aucune production. Rapport MIDNIGHT_RECORD_ACTIVITY_V48.
