# Échecs et incidents

2026-11-24 : git init refusé dans sandbox sur .git, réussi par autorisation d'exécution.
git ls-remote : DNS bloqué dans sandbox ; réussi hors sandbox, dépôt distant vide.
Premier accès natif TradingView : fenêtre minimisée puis géométrie inutilisable ;
abandonné au profit du navigateur intégré, conformément à la préférence utilisateur.
Source code locator par texte non trouvé : contrôle title inspecté puis source lue par UI.
Export 5m initial : 317 lignes, sans volume/sorties d'indicateurs. Insuffisant pour backtest.
Ces incidents sont des erreurs d'accès ou qualité, pas des échecs prédictifs mesurés.

EXP-20261124-001 tentative 1 : arrêt avant tout score, pandas merge_asof refusait
datetime64[us, UTC] vs datetime64[ns, UTC]. Correction : normalisation ns explicite
des clés temporelles. Aucun résultat ni manifeste n'avait été créé.
# Résultats négatifs ou non concluants007–010

Les102variantes n'atteignent pas80%. Combiner les groupes ne bat pas nettement
le contrôle. Les écarts individuels W1 de Quant/Kestrel/Josh/autoLIT ont des IC
englobant zéro. Le LIT manuel n'est pas évalué ; ne pas lui attribuer le résultat
du challenger automatique. Le boosting mensuel et l'IVexterne ne résolvent pas
l'objectif. Le modèle direct des extrema déjà observés atteint15,47%jointW1.
La correction de support améliore quelques cas sans dépasser le meilleur16,05%.
Résultats complets, essais moins performants et détails par année conservés dans
007/008/009/010 et les rapports ; aucune variante défavorable supprimée.
# Modèles d'extension 011/012 — 25 novembre 2026

Les 48 variantes n'atteignent pas 80 %. Le changement de représentation des
cibles et les modèles hurdle ne produisent pas de saut de couverture. Les forêts
par feuilles améliorent les meilleurs scores observés à 11,09 % / 17,09 %, mais
leurs gains appariés sur les anciens meilleurs résultats ne sont pas établis.
Les variables de niveaux connus inspirées de la capture ont un apport inconstant
selon la famille ; aucun algorithme de réussite 95 % n'est présumé reproduit.
Tous les modèles, années, cohortes et résultats défavorables sont conservés.
Deux reprises techniques sont documentées sans modification statistique ni
écrasement des anciens journaux. Aucun modèle promu en production.
# Mathématiques / calendriers013–014 — 25 novembre2026

Les52nouveaux essais n'atteignent pas80%. Les hausses W1 à11,86%/17,99%
ne constituent pas des gains robustes : IC appariés englobant zéro, pas de
correction de sélection. Tous les modèles W2 restent sous les meilleurs précédents.
La réunion de toutes les variables fait10,51%à18h, sous le contrôle11,09% ;
les mesures ajoutées ne sont pas automatiquement complémentaires.
Les simulations browniennes/t4 et les distributions empiriques normalisées ne
résolvent pas l'objectif. Les forêts normalisées EWMA/GJR/HAR/MAD ne battent pas
le meilleur modèle de minuit avec déviations. En2024, les deux meilleurs W1 ne
font que6,56%/7,72%. Sources macro partielles, diagnostics α non assimilés à un
fit α-stable, leg60min non assimilé à une manipulation institutionnelle.
Résultats et erreurs conservés ; aucune promotion, aucun élargissement.

## Bilan des expériences 015–020 à minuit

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

Les six familles nouvelles ne dépassent pas les références. Les gels successifs
3e4c80a, fca9f73 et ca1e70c précèdent les scores de leurs lots respectifs.
La validation a déjà été consultée à répétition ; la bibliothèque d’experts et
les comparaisons restent exploratoires. Les unions de succès calculées après coup
sont des diagnostics non causaux, jamais des performances atteignables annoncées.
Ces échecs ne prouvent pas que 30 % est impossible. Aucun réglage après score
n’est réintroduit dans les mêmes identifiants d’expérience.

## 25 novembre 2026 — expérience 021, densités honnêtes et transport

Protocole gelé au commit 116d9b6 avant les scores. Six méthodes, 12 résultats,
1551 séances par méthode, mêmes caps W1/W2, test final fermé. Meilleur lot :
transport_sqrt_points, W1 16,56995 %, W2 4,31979 %, sous les références
17,98839 % / 5,15796 %. Aucun gain ni promotion ; objectif 30 % non atteint.
Audit indépendant : 18612 lignes, 18540 prévisions, métriques et hashes recalculés,
aucune violation. 152 tests réussis après ajout du protocole 022 de lissage,
gelé séparément au commit 0806399 avant ses propres scores.
Rapport : reports/MIDNIGHT_HONEST_V11.md. Les résultats négatifs sont conservés.

## 25 novembre 2026 — expérience 022, lissage des rectangles

25 novembre 2026 — reprise cible 30 %, expériences 021/022.
16 évaluations supplémentaires sur les mêmes 1551 séances. Nouveau meilleur
observé W1 : 18,7621 % (291/1551), smooth_scott ; W2 : 5,4803 %
(85/1551), smooth_half_scott, expérience EXP-20261125-022.
Gains +0,7737 / +0,3224 pp ; IC95 appariés [-0,58;+2,26] / [-1,10;+1,81]
incluent zéro. Résultats exploratoires, aucune promotion ni activation.
30 % non atteints ; test final fermé, caps inchangés, absences pénalisées.
152 tests passent ; 24816 lignes et 24720 prévisions des deux lots auditées.
Rapports : reports/MIDNIGHT_HONEST_V11.md et reports/MIDNIGHT_SMOOTH_V12.md.

Gel 0806399 avant scores ; aucun réglage après score. Deux méthodes fixes,
quatre évaluations. Audit 6204 lignes, 6180 prévisions, aucun défaut de
cap/tick/horodatage/hash. La normalisation des noyaux respecte le support
positif et conserve la masse des extensions nulles. Les gains ne sont pas
statistiquement établis ; W1 2024 reste 6,56 %, contre 7,72 % auparavant.

## 25 novembre 2026 — bilan 023/024

Douze évaluations supplémentaires figées avant scores, mêmes 1551 séances.
023 (séquence horaire) : meilleur W1 17,79497 %, W2 5,09349 %.
024 (noyaux transformés) : meilleur W1 17,60155 %, W2 5,35139 %.
Aucun modèle ne dépasse les meilleurs022 : W1 18,76209 % et W2 5,48034 %.
Les noyaux log/racine ont davantage de couvertures marginales dans certains cas
mais ne gagnent pas conjointement ; leurs pertes W1 vs022 ont des IC95
entièrement négatifs dans ce lot. Le contexte horaire complet peut diluer
le signal ; le compact fait mieux sans battre022. Pas de généralisation de
ces constats au-delà des méthodes fixes testées. 30 % non atteints.
159 tests passent ; 18612 lignes et18540 prévisions auditées, aucun défaut
de cap/tick/horodatage/hash ; les4130 features horaires sont recalculées.
Test final2025+ fermé, largeurs inchangées, aucune activation en production.
Rapports : reports/MIDNIGHT_HOURLY_V13.md, reports/MIDNIGHT_TRANSFORM_KERNEL_V14.md.

## 25 novembre2026 — bilan025, objectifs distributionnels

Quatre évaluations figées au33999de, mêmes1551séances. Fourier/Scott :
18,69761 %W1 et4,70664 %W2 ; couverture/Scott :17,15023 % et4,44874 %.
Aucun gain sur022 (18,76209 % /5,48034 %). FourierW1 manque une réussite
par rapport à022 ; Δ -0,0645pp, IC95[-1,10;+0,90]. La grille couverture
perd1,6119pp W1, IC95[-2,84;-0,39]. Aucun modèle promu,30 %non atteints.
163tests passent ;6204lignes/6180prévisions auditées, métriques/états/futur
et hashes recalculés ; aucun défaut de largeur/tick/cutoff. Testfinal fermé.
Rapport :reports/MIDNIGHT_DISTRIBUTION_FOREST_V15.md.

Sources candidates supplémentaires : calendriers OMB2019/2021/2022 récupérés,
hashés et pages travail vérifiées visuellement,108dates valides. Aucun prix
ouvert. Métadonnées anciennes insuffisantes pour certifier une disponibilité
publique ponctuelle : config désactivée, sans known-at inventé. Ces dates ne
sont utilisées dans aucun score. Voir research/sources/OMB_ADVANCE_SCHEDULES_V16.md.

## 25 novembre2026 — bilan026, calendriers annoncés

Quatre résultats gelés au3e61b71 sur les mêmes1551séances. Meilleur du lot :
Scott+calendrier18,11734 %W1 (281/1551) et4,44874 %W2 (69/1551),
sous02218,76209 % /5,48034 %. Écartsvs022 : -0,6447ppW1
IC95[-1,48;+0,19] ; -1,0316ppW2[-2,19;+0,13]. Forêt non lissée :
16,63443 %/3,803997 %. Aucun gain,30 %non atteints, aucune promotion.
215jours BLS annoncés et1336autres jours connus restent dans la population.
Scott ne gagne pas sur les jours BLS :15,35 %W1 vs16,74 %avec022.
Ces cohortes sont secondaires ; aucun choix rétrospectif du modèle par cohorte.
167tests réussis avant scores ;4130features recalculées ;6204lignes et6180
prévisions auditées, métriques annuelles/états/futur/hashes/caps/ticks/fences
vérifiés. Testfinal fermé,23cibles inconnues et6absences pénalisées.
Disponibilité des éditions étayée par citations primaires antérieures, octets
historiques exacts non certifiés. Rapport :reports/MIDNIGHT_ADVANCE_CALENDAR_V16.md.

Piste suivante : cache natif5s2017–2024 confirmé via métadonnées uniquement,
28284993lignes/1901groupes,413588806octets. Hypothèse future sur dynamiques
plus fines, sans les confondre avec un vrai delta agressif ou un carnet.
Trois fichiers Nahom/orderflow externes sont apparus pendant026 ; aucun
changement à ces fichiers ni inclusion dans le commit du bilan026.
# 25 novembre 2026 — NAHOM-V17

ATP retardé seul : 8 évaluations sans optimisation, 1551 séances par horaire.
Joint W1 1,5R 3,55 %, 2R 2,71 % ; W2 0,64 %. Pas de promotion.
Adaptation causale à18h/minuit, pas test de la méthode originale ni du flow.
Voir reports/NAHOM_ORDER_FLOW_V17.md et results/NAHOM_V17.json.


## 25 novembre 2026 — bilan 027 et gel du contrôle 028

Huit évaluations natives 5s, gel 29a0d7f. Meilleur W1 du lot : 17,79497 %,
sous la référence 022 à 18,76209 %. W2 compact Scott : 86/1551=5,54481 %,
contre 85/1551=5,48034 % auparavant ; +0,0645 pp, IC95 apparié
[-1,29;+1,35]. Un seul succès supplémentaire, gain non établi.
Le contexte compact retire aussi des groupes anciens : effet natif non isolé.
028 est préenregistré pour le même compact sans les32variables natives, même
Scott et paramètres, sur le cache v8 dont les champs hérités sont identiques.
Aucun score028 calculé à ce gel ; deux résultats prévus, aucune nouvelle
implémentation de modèle ni sélection d’hyperparamètres.

175tests passent ; 12408lignes et12360prévisions027 auditées,4130features
reconstruites depuis28284993barres. Aucun défaut de cap/tick/fence/hash.
Les6absences et23cibles inconnues restent pénalisées. Délai natif supposé60s,
réception historique non certifiée ; aucun vrai delta/CVD/carnet inféré.
30 %non atteints, final2025+ fermé, caps inchangés, aucune promotion.
Rapport reports/MIDNIGHT_NATIVE_TEXTURE_V18.md ; protocole028 :
docs/MIDNIGHT_NATIVE_ABLATION_V19_PROTOCOL.md.

## 25 novembre 2026 — contrôle compact028 terminé

Gel9ddef7b avant ses deux scores. Contrôle Scott sans natives :
W1 17,21470 %, W2 4,90006 %, sur1551séances, mêmes caps et paramètres.
Effet apparié natif027 moins contrôle028 : W1 -0,3224pp,
IC95[-1,35;+0,71] ; W2 +0,6447pp, IC95[-0,45;+1,68].
Les écarts ne sont pas établis ; aucune attribution forte aux variables natives.
Références exploratoires conservées :022W1 18,76209 %,027W2 5,54481 %.
30 %non atteints. Aucun modèle promu, testfinal fermé, largeurs inchangées.
028 :3102lignes et3090prévisions auditées. Total027/028 :15510lignes et
15450prévisions vérifiées, métriques/années/états/futur/hashes/caps/ticks/fences
recalculés. 175tests passent avant scores027 ;028 n’ajoute pas de modèle.
Le délai natif60s reste une hypothèse sans réception historique certifiée.
Rapport :reports/MIDNIGHT_NATIVE_ABLATION_V19.md.
Recherche de noms de fichiers DBN/MBP/MBO/trades parquet surD:/Projets :
seuls8artefacts de trades de backtests d’un autre projet apparaissent ;
aucun prix de ces fichiers n’a été lu. Cela ne constitue pas un inventaire
exhaustif de toutes les sources possibles ni des transactions classées disponibles.

## 25 novembre 2026 — bilan029, variables de géométrie Powell

Quatre résultats figés au aaef146 : contexte complet17,73050 %W1 et
5,02901 %W2 ; compact17,60155 %W1 et4,83559 %W2. Aucun modèle
ne dépasse les références022W1 18,76209 % et027W2 5,54481 %.
Comparaisons au même contexte sans Powell : completW1 -1,03pp
IC95[-2,06;-0,06], completW2 +0,13pp[-0,71;+0,90] ; compactW1
+0,39pp[-0,84;+1,55], compactW2 -0,06pp[-0,90;+0,77]. Pas de gain
robuste de la géométrie apprise dans ce lot. 30 %non atteints.

6204lignes et6180prévisions auditées,4130features recalculées, sourceport
et cache vérifiés par hash ; métriques/années/états/futur/caps/ticks/fences
recalculés sans défaut. Comptages observables sur1550/1551séances ; la
séance manquante, les6prévisions absentes et23cibles inconnues ne sont pas
retirées du dénominateur. Tests nouveaux3 ; suite partagée182 et scope178
passés avant scores (fichiers orderflow externes en cours alors).

Référence personnelle PowellV11, fidélité historique non certifiée ; géométrie
OB propre à l’expérience, aucune inférence de carnet. ATP courant exclu à
minuit. Calendrier partiellement certifié et réception nominale hérités.
Testfinal2025+ fermé, caps inchangés, aucune promotion. Rapport :
reports/MIDNIGHT_POWELL_GEOMETRY_V20.md. Le travail de confluence fixe
parallèle reste distinct de cette ablation de variables apprises.

## 25 novembre 2026 — bilan030 et diagnostic des résidus

Six résultats figés au fc08984, mêmes1551séances. Contrôle régularisé :
18,69761 %W1 /4,90006 %W2 ; pool arithmétique17,92392 %/4,70664 % ;
pool logarithmique17,60155 %/4,57769 %. Aucun gain sur022W1/027W2.
Face au même contrôle régularisé, logarithmiqueW1 -1,10pp
IC95[-2,00;-0,26] ; arithmétiqueW1 -0,77pp[-1,68;+0,06].
Ces règles fixes ne confirment pas l’hypothèse, sans conclusion sur tous les
pools possibles. 187tests passent avant scores ;9306lignes/9270prévisions
auditées, masses/membres/support effectif/fences/caps/ticks/hashes et
métriques annuelles/états/futur vérifiés. 30 %non atteints, final fermé.
Rapport :reports/MIDNIGHT_DENSITY_POOL_V21.md.

Diagnostic après clôture des références, sans nouvelle prévision ni correction :
W1 291succès,421échecs Hseul,301Lseul,515deux,6absences et17cibles
noncertifiables avec prévision. Les6absences ont aussi des cibles inconnues :
les23cibles inconnues ne doivent pas être ajoutées encore aux6absences.
Résidu médianW1 H≈-0,0029ATR, L≈-0,0419ATR ; médiane de la plus grande
distance hors zone sur les échecs mesurables83points. Régimes définis
uniquement sur le log(ATR/prix) des séances closes avant2019. Aucun score
rétrospectivement corrigé ni intervalle élargi n’est calculé.
Rapport :reports/MIDNIGHT_RESIDUAL_DIAGNOSIS_V22.md. Cette observation motive
un futur test de calibration sur erreurs de prévisions antérieures closes,
pas un déplacement vers les extrêmes réalisés de la séance courante.

Recherche de formats natifs supplémentaires (noms seulement, dossiers ignorés
inclus hors répertoires techniques exclus) : aucun SCID/NTD/QSH/TCK/TICK/DBN
renvoyé dansD:/Projets,Documents,Downloads. Périmètre et limites dans
data/manifests/tick_format_inventory_v22.json ; aucun prix décodé, pas une
preuve d’absence sur tous supports ou services distants.

031 : calibration des erreurs closes ne résout pas l'écart à30 %.
Uniforme16,9568 %W1 /5,5448 %W2 ; conditionnelle17,2792 %/5,9317 %.
W1 sous022, uniformeW2 identique au score027 (zones distinctes).
ConditionnelleW2 nouveau maximum exploratoire92/1551, six succès nets
supplémentaires, IC95 du delta[-0,90;+1,74]pp : pas de gain robuste prouvé.
Les simulations sources ne sont pas des publications historiques réelles.
Originales immuables, aucun oracle, test final fermé, caps identiques.

032 : hypothèse d'horloge de variance non confirmée, normalisation prior
17,7305 %W1 /4,1908 %W2 ; updated17,7950 %/5,2869 %. Contrôle exact022
18,7621 %/4,9001 %, meilleure référenceW2031=5,9317 % conservée.
UpdatedW2 +0,39pp vs contrôle[-0,84;+1,61] mais -0,64pp vs031
[-2,13;+0,84]. Pas de gain robuste et pas de nouveau maximum. Aucune
correction de sélection des IC, validation réutilisée. Facteurs connus à
publication et caps d'origine indépendamment vérifiés, pas d'activation.

033 : ajout de prix EURUSD/or pré-minuit non soutenu sur ces données et
cette méthode. Prix276/1551 W1 (17,7950 %),72/1551 W2 (4,6422 %), sous
blank285/76 et baseline291/76. Prix vs blankW1 -0,5803pp[-1,0961;-0,0645],
W2 -0,2579pp[-0,6447;+0,0645]. Petit écartW1 vs disponibilité seule
+0,1290pp[-0,1934;+0,4513] ne prouve pas un apport utile. Couverture externe
358dates seulement, tous1551dénominateurs conservés, aucune généralisation
à d'autres marchés/historiques. Blank vs baseline montre aussi un effet de
structure des colonnes ; ne pas attribuer celui-ci aux données externes.
30 %non atteints, références022W1/031W2 conservées, test final fermé.

034 : raffinement numérique du placement échoue à améliorer les références.
Même densité/même largeur, masses jamais décroissantes vérifiées sur6180zones,
mais289/1551W1 et77/1551W2, sous291W1/92W2 conservés. Vs contrôle022
-2succèsW1,+1W2, IC englobant0. Le gain moyen de masse1,903e-5 est minime
et non calibré ; ne pas le présenter comme une couverture accrue. Optimisation
locale multi-départs sans certificat global, pas une impossibilité universelle.
203tests,6204lignes auditées, final fermé et aucune activation.

035 : range/balance échoue à améliorer les partitions sur ce protocole.
263/1551W1,72/1551W2, sous291/76du contrôle exact022 et sous92W2de031.
W1 -1,8053pp[-2,9014;-0,7092],W2 -0,2579pp[-1,2250;+0,7092] vs contrôle.
Support historique conservé, mais nouvelle géométrie des pertes de forêt.
Aucun facteur/poids d'axe ajusté après lecture, ni conclusion universelle sur
toutes les représentations.207tests,6204lignes auditées,30 %non atteints.

036 : pondérer le même support par récence ou ratio d'entrées récentes ne
gagne pas. Âge259/1551W1,71/1551W2 ;ratio264/75, sous contrôle291/76
et meilleurs291/92. PertesW1 vscontrôle -2,0632pp[-3,2237;-0,8382] et
-1,7408pp[-3,0319;-0,5158]. Support effectif médian réduit190→68–69 sans
gain de couverture.211tests,9306lignes,9270masses recalculées,72fits
de poids reconstruits. Ne pas retuner63/clips/C à partir de ces résultats.
Pas une impossibilité de toute adaptation de régime, final fermé,30 %non atteints.

037 : mélange conditionnel classifier+GMM ne gagne pas.242/1551W1 et57W2,
sous contrôle compact251/68 et baseline291/76. Vscompact -0,5803pp
[-1,8698;+0,6447] /-0,7092pp[-1,8698;+0,5158]. Aucun repli ni saturation
de log-sévérité, donc pas une perte expliquée par ces gardes numériques.
Six variables seulement, hypothèses lognormales,64Sobol/composante et Scott
supplémentaire limitent l'interprétation. Pas de rejet universel des GMM.
215tests,9306lignes,6180masses/scénarios reconstruits,30 %non atteints.

038 : critère absolu des partitions ne dépasse pas les références. L1=288/1551
W1,78/1551W2, vs291/76contrôleL2 et291/92meilleurs. Delta -0,1934pp
[-1,0961;+0,7737] /+0,1289pp[-0,8382;+1,0316]. Support complet conservé,
sans réduction du contexte ni poids de difficulté. Résultat incertain mais
aucun gain robuste établi ; ne pas le présenter comme une amélioration.
218tests,6204lignes vérifiées, test final fermé,30 %non atteints.

039 : expanding tout passé clos ne gagne pas face au rolling504.265/1551W1,
73/1551W2 contre291/76contrôle ; delta -1,6763pp[-2,9658;-0,3868] et
-0,1934pp[-1,2250;+0,9026]. Support effectif médian340contre190 mais perte
W1observée. Capacité forêt et source identiques ; aucune conclusion sur
tous les modèles avec ancien historique.221tests,6204lignes auditées,
antécédents/climatologies reconstruits,30 %non atteints, final fermé.

040 : analogues horaires alignés/DTW ne gagnent pas les références.242/64
succès alignésW1/W2,244/68DTW, sous291/76baseline et291/92meilleurs.
DTWvsaligné +0,1289pp[-0,9026;+1,1605] /+0,2579pp[-0,6447;+1,2895],
pas de gain robuste. Aucun repli, sélections de123–126paires closes, pas
d'observation créée par DTW.225tests,9306lignes,6180sélections/probabilités/
masses recalculées. Différence d'inputs/cadence vsbaseline explicitée,
30 %non atteints, final fermé, pas de retuning post-score sous040.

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

## 049 — separate original Scott kernels, archived scalar likelihood stacking

Fixed half-mixture273/81 successes W1/W2; learned scalar268/82 on all1551 sessions. Original022control291/76, original027compact262/86. No new best and no30percent. Density objective need not align with fixed-cap joint coverage. Each source retained its own bandwidth/support; mixture candidate-grid union shared between fixed/learned. True structural zeros remained zero. Do not retune alpha window/ridge/source library under049. Source/model/calendar/receipt limitations and repeatedly reused validation remain. Final2025+closed, widths unchanged, no production.

## 050 — prior closed-session variance phase shares

Three RV shares plus availability did not improve the primary reference: values279/78 successes W1/W2, availability control285/73, blank282/69, exact022baseline291/76. Main contrasts have intervals including zero. Prior context available1506/1551 sessions; missing context did not exclude forecasts. This is a negative result for the frozen representation and method, not proof that every prior-session variable is useless. No further phase/window/feature tuning under050. Final2025+closed, caps unchanged, no production.

## 051 — local state-preserving LOO severity transport

Active278/67 successes W1/W2 versus exact022andzero controls291/76. NegativeW1contrast -0.8382pp, CI95[-1.6119;-0.1273], W2 -0.5803pp[-1.3540;+0.1934]. Weights/state masses/neff unchanged, but transported positions, bandwidth and dependency changed. Audit600235OTHERrowexclusions/572920explicit4x4solves, no numerical fallback. Finite severity displacement reached78.14ATR in an extreme support scenario; no postscore clipping, ridge or predictor grid. This single local transport hypothesis is closed negative, not universal rejection of conditional distributions. Final2025+closed, caps unchanged, no production.

## 052 — initial planned GDP/Personal Income and Outlays dates

Calendar287/72 successes W1/W2 versus availability283/66, blank284/75, exact022baseline291/76. Main contrasts +0.2579pp[-0.5803;+1.0961] and +0.3868pp[-0.3224;+1.0961] do not establish robust gains. Three initial OMB editions supply775/1551validation dates; no unknown years filled or actualreschedules substituted. All72date facts independently visually checked. No family/year/proximity search under052. Final2025+closed, widths unchanged, no production.

## 053 — observed next-quarter NQ context

Values285/85 W1/W2 versus quality286/73, blank284/75, exact022baseline291/76. Main W2 delta +0.7737pp CI95[0;+1.4829] touches zero and remains below best031at92. No robust primary gain or30percent. Context1543/1551, all sessions retained. Timing and sparse observations are explicit, no fake quotes/orderflow/full-prefix volumes. Stop source frequency/lag/coverage/value ablations under053; any distinct future stage test needs its own frozen hypothesis and selection caveat. Final2025+closed, widths unchanged, no production.


054 termine et audite : baseline031 exacte268/92 succes W1/W2 ; blank270/88 ; qualite270/91 ; valeurs269/96. Nouveau maximum exploratoire W2=96/1551=6.1895551257253385pourcent, W1 conserve022=291/1551=18.762088974854932pourcent. Valeurs moins qualite W1 -0.0645pp IC95[-0.7092;+0.6447], W2 +0.3224pp[-0.1289;+0.8382]. Vs031 W2 +0.2579pp[-0.3224;+0.9026],14gagnes/10perdus ; gain robuste non etabli. Cette interaction de deux experiences deja consultees reste adaptative et la branche courbe/stage est close sans grille supplementaire.

Audit generique12408lignes/12360previsions,4130features, zero violations largeur/tick/publication. Reconstruction independante12360outputs dont3090controle031,142024vecteurs,138supports mensuels,2815656lignes support ; erreurs poids et CDF0. Sources/calculforest partages et rendu surpoidsorigineaprescomparaisontolerance divulgues ; dates/centres/erreursoriginaux031 inchanges. 428tests avantgel054 ;450suite pendantpreparation055 puis25testsciblesrevision055 sanschangementmodele054. Gel054 bbec4be, final2025+ferme, capsfiges,30pourcentnonatteints, aucuneproduction. Rapport MIDNIGHT_RESIDUAL_CURVE_V46.


055 termine : gap signe inter-seances, aucune nouvelle reference. Baseline022 exacte :291/76 succes W1/W2 ; blank285/74 ; qualite285/71 ; valeurs289/79 (18.6331 % et5.0935 %). Valeurs moins qualite : +0.2579pp IC95[-0.5158;+1.0316] W1, +0.5158pp[-0.2579;+1.2895] W2. Aucun gain robuste, references022W1=291/1551 et054W2=96/1551 conservees. Branche gap close sans seuil, signe, fenetre, annee ou week-end additionnel.

Source initiale zero-context preservee avec incident et SHA ; correction UTCns exacte puis regeneration r1 et audit independant avant score. Gel source30f2ce7, revision8479e13, gel final152790d. Cache b4ffea..., contexte disponible1506/1551, aucunjour exclu. Incident postscore uniquement comparaisons de chemins Windows normalisees, aucun journal/modele/score change. Audit generique12408lignes/12360previsions, lineage4130 et zero violation ;3102lignes controle022 exactes et9270sorties nouvelles avec CDF0. Foret/source labels partages et limites divulgues. Suite481tests lors de preparation056 et22audit tests apres correction chemins. Calendrier et bar-end restent partiellement certifies ; gap de bars et non settlement. Final2025+ferme, caps inchanges,30 % non atteints, aucune production. Rapport MIDNIGHT_INTERSESSION_GAP_V47.


056 termine et audite : activite des records OHLCV1s, aucun gain. Baseline022 exacte291/76 succes W1/W2 ; blank et qualite282/69 avec zones exactement identiques ; valeurs281/71 (18.1173 %/4.5777 %). Valeurs moins qualite : -0.0645pp IC95[-0.9026;+0.7737] W1, +0.1289pp[-0.5803;+0.8382] W2. Aucun intervalle ne separe zero et aucun nouveau maximum ; references022W1=291/1551 et054W2=96/1551 conservees. Branche activite close sans fenetre, ratio, seuil ou stage additionnel.

Gels sourcec3c3f67 et final80bb33f ; cache69395cdf... et manifestb8975b4a..., source4colonnes metadata/count apres footerreserveguard.2055/2065contextes minuit et1545/1551validation,0a18h. All4130features/source metadata reconstruites avec erreur0, aucun prix/volume dans helper. Audit general12408lignes/12360previsions et zero violation,3102controles022exacts et9270nouvelles sorties avec erreurCDF0. Foret/labels partages et limites divulgues.481tests avant sourcefreeze puis22tests apres correction separateur audit, aucun modele change. Counts OHLCV1s ne prouvent ni transactions ni secondes uniques ; calendrier/ATR/vintage/receipts limites persistantes. ALL1551, caps figes, final2025+ferme,30 % nonatteints, aucune production. Rapport MIDNIGHT_RECORD_ACTIVITY_V48.

## 057 — sequential closed-donor block transitions

Completed at frozen execution e3c9869a4e050ce2994ef9b01645f0a3c357208a. Independent236/69 and Markov259/69 joint successes W1/W2 on ALL1551, versus exact022Scott291/76. Markov is16.6989%W1 and4.4487%W2. The primary paired Markov-minus-independent W1 contrast is +1.4829pp, CI95[+0.1289;+2.9658] (80gained/57lost); W2 is0pp[-1.0961;+1.0961] (42/42). This narrowly favorable W1 dependence contrast does not rescue the frozen predictive branch: versus Scott W1 -2.0632pp[-3.9974;-0.1934], versus best054W2 -1.7408pp[-3.2882;-0.2579]. Intervals are exploratory circular block-bootstrap10/2000/seed271828 without selection correction.

Both methods and caps have1464active publications and81identical insufficient-transition-support fallbacks to original022; no numerical fallback occurred. The observed contrast therefore has no differential numerical-fallback effect, while retaining the entire published-method fallback behavior. Six missing forecasts and23unknown targets remain failures in1551; active-only subsets cannot replace the primary result.

Generic9306rows/9270forecasts and full6180new-output reconstruction passed:5856active/324fallback,72monthly closed libraries,2928scenario batches and51912704canonical donor choices, maximum rectangle-mass error0. Baseline3102rows exact022. Source OHLC/G-C-U-D, donor windows, scalers, sorted exact tie sets, paths and CDFs independently reconstructed; calendar/forest/Scott replay shared, no external validation. No frozen model/config/parameter/journal changed after scores. The preserved lost-handle incident and original-runner resumption do not imply that the optional checkpoint wrapper ran057.

The frozen branch is closed negative, without additional state/K/window/seed/path-budget/signature/kernel/cap grids. Best remains291/1551W1 (022) and96/1551W2 (054). Saved ranking now406evaluations from55source files, including repeated controls; no30percent, final2025+closed, widths unchanged, no production. Report: MIDNIGHT_PATH_TRANSITION_V49; summary and both verification artifacts retained.


## 059 — first extrema-bar trading-time phases of the actual prior session

Negative bounded result. Exact022 baseline291/76 joint successes W1/W2; blank285/74, quality288/75 and values282/75 (18.1818%/4.8356%) on ALL1551. Main values-quality: -0.386847pp CI95[-1.225016;+0.451322] W1, zero[-0.773694;+0.838169] W2. No robust gain and no new global maximum; unchanged references022W1=291/1551 and054W2=96/1551. Both intervals include zero, so this does not establish universal uselessness of timing information.

The feature context is available1506/1551 validation sessions;45source absences (24contract changes,21invalid closed priors) remain in the forecasts. Each method/cap has1545forecasts, six forecast absences and23unknown-target failures in the primary1551 denominator. Selection uses the actual previous open calendar interval BEFORE quality, never an older good/matching-contract replacement. Exact first-tie bar rank uses (index+0.5)/activeN, including flat sessions, excluding calendar pauses; no tick or intrabar-time claim.

All4130legacy/source rows independently verified, seven source columns admitted only after pre2025footer fencing. Generic12408rows/12360forecasts passed;3102exact022baseline rows and9270new Scott outputs/216monthly matrix checks replayed with zero weight/CDF error. Forest fitting/core Scott and frozen calendar shared, arithmetic/source reconstruction independent; no external validation or production approval. Phase-B freeze c117126d83e331c11a211aac031ecb2b24ec1067; source deec5aef79529284407b8056346e80e184689f84, prior pre-I/O metadata transport failures preserved.

Branch closed without alternative timing/tie conventions, lag/window, side/subgroup, model-stage, seed/kernel or width grids. Thirty percent not reached; final2025+closed and fixed caps unchanged. CPI058 is still calculating and not audited; existing aggregate406through057 remains pending consolidation, not retroactively expanded from unfinished scores. Evidence: MIDNIGHT_PRIOR_EXTREMA_CLOCK_V52 report/summary, PRIOR_EXTREMA_CLOCK_V52_FEATURE_VERIFICATION, EXP-20261126-059_VERIFICATION and EXP-20261126-059_CLOCK_VERIFICATION.



## 058 — last-published national CPI annual rate and initial-release age

Negative bounded numeric-context test. Baseline022exact291/76 joint successes W1/W2; blank and quality285/74 with exactly identical zones; values286/77 (18.4397%/4.9645%) on ALL1551. Primary values-quality: +0.0644745pp CI95[-0.709220;+0.838169] W1 and+0.1934236pp[-0.515796;+0.902643] W2. Neither interval excludes zero and no new best is reached; unchanged references022W1=291/1551,054W2=96/1551. Values changes998/1252zone pairs, with21gains/20losses W1 and20/17 W2. The control zeros BOTH present age and rate while preserving dimensions/flag/missingness, so this is not an isolated annual-rate test.

ConditionalR1source proof covers108captures,97required initial releases,99append-only events and2065joins; all2065source/1551validation contexts remain available. Next civil NY midnight availability, original initial-release age and version resolution within each month before newest-month selection preserve temporal causality. Historical dated-content evidence is not immutable publisher HTML,08:30bytes or certified receipts. No retrospective missing-day mask or older-good substitution is introduced. Each cap/method has1545forecasts; six absences and23unknown-target failures stay in1551.

Full independent2065source/legacy/identity audit passed; generic12408rows/12360forecasts with zero violations and3102exact022baseline rows;9270new outputs/216monthly matrix checks replayed with zero weight/CDF error. Forest fitting/coreScott shared explicitly; no external validation. The preserved Windows-path generic-adapter incident did not change frozen source auditor, source/model/cache or journals; normalized manifest copies only, final generic audit passed. Full997test checkpoint058/059 and23post-fix targeted tests passed;060101targeted is a separate checkpoint.

Predictive freeze8023b40ec0a4f6479a7b2668c2e6465c434d73c1 and all source/proof/layout failure revisions remain preserved. Close058 without age-only/rate-only/core/trend/surprise/threshold/stage grids, no30percent, no production; final2025+closed and caps unchanged. See MIDNIGHT_CPI_CONTEXT_V51 report/summary and source/generic/CPI verification artifacts. Consolidation now422saved evaluations from57files through059, controls/repetitions included, superseding the earlier pending406status. Live060under7fc7871 is excluded until its audits and has no outcome asserted here.



## 060 — current-prefix ordered five-minute CLOSE drawdown/drawup

Negative bounded result under7fc7871f5413e259b6dbc468e4806c754d6287f3. Exact022 baseline291/76 successes W1/W2; blank and quality285/74 with exactly identical zones; values286/74 (18.4397%/4.7711%), ALL1551. Primary values-quality: +0.0644745pp CI95[-0.709220;+0.838169] W1 and0pp[-0.838169;+0.838169] W2; both include zero. W1 has19gains/18losses and984changed zone pairs; W2 has20/20 and1259changed pairs. No robust gain/new maximum; best022W1=291 and054W2=96 remain. This rejects improvement for the frozen representation/model/cohort, not every possible use of close order.

The pair uses exactly72completed current-contract five-minute closes, no opening-price prepend or future midnight-start bar, and divides the maximum ordered close drawdown/drawup by original closed-session ATR. Flat0/0is valid; max(DD,DU)=close-only range, so overlap with existing path information is substantial. Source context is available1545/1551validation sessions with six incomplete/non-grid prefixes retained; six absent forecasts and23unknown targets remain failures in1551. No current target/valid/training-valid source gate or older-bar backfill.

All4130legacy/source snapshots and5363748ordered close pairs were independently audited after four-column reserve-footer fences;2041/2065midnight contexts available. Generic12408rows/12360forecasts/4130features has zero violations,3102baseline022rows exact. Custom9270new outputs/216monthly matrices have zero maximum leaf-weight and rectangle-mass error; forest/coreScott shared, no external validation. Full1093test060+adapter checkpoint passed with one joblib fallback warning, following101targeted checks; no futurev55coverage is claimed. Journals and frozen predictive/source settings were unchanged.

Close the DD/DU branch without new windows, lag, tie conventions, resolution, thresholds, stages or kernel grids. No30percent, fixed W1/W2 caps, final2025+closed and no production. Repeated exploratory validation and ATR/calendar/contract/IV-vintage/nominal-receipt limits remain. Ranking now430saved evaluations/58files through060, controls/repetitions included; earlier live060/exclusion notes are superseded. Fedv54 remains metadata/PIT pending, v55 a numerical prototype only; no active forecast runner at this consolidation. Evidence: MIDNIGHT_CLOSE_DRAWDOWN_V53 report/summary, CLOSE_DRAWDOWN_V53_FEATURE_VERIFICATION and both EXP-20261126-060 verification artifacts.


EXP-20261126-061 — résultat négatif selon cible30 % et contraste prioritaire W1, pas une invalidation technique. Values281/1551 W1 et78/1551 W2 contre quality285/74 ; baseline291/76. W1 gagne18succès et en perd22, W2 gagne24 et en perd20 ; CI95 values-quality incluent0. Audits générique et replay indépendant passés, toutes les absences et cibles inconnues conservées. Meilleurs291/96 inchangés. Hypothèse conjointe taux annoncé/âge close sans attribution séparée ou variantes après résultat. Toutes sorties conservées ; source R1 documentaire conditionnelle, final2025+ fermé, aucune production.
