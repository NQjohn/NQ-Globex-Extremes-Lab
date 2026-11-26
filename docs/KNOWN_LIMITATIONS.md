# Limites connues

- Calendrier produit CME historique non encore ingéré et vérifié : pipeline strict bloquant.
- Exports continus ajustés sans mapping des contrats ; OHLC1h ne distingue pas les pauses internes.
- Les anciennes données ont des trous, sélection de contrats par volume passé et provenance à auditer.
- Pas de délai de réception réel historique ; bar close est une hypothèse de disponibilité.
- Réinitialisation ATR à chaque rollover coûte des prédictions : pénalité visible.
- Reconstruction Kestrel/Josh != original ; aucune parité universelle ou licence implicite.
- Quatre ablations, macro point-in-time, ML, Pareto et prévisions prospectives restent à faire.
- Aucune validation Pine ni modèle activé. Aucun taux de réussite réel présumé.
# Limites précisées après les expériences007–010

- Aucun des102essais ne valide80% ; meilleur joint W1 16,05%àminuit et10,51%à18h.
- Apports individuels W1 des facteurs compatibles avec zéro ; essais multiples non corrigés.
- Refiner/LIT manuel : pas de journal d'ancres historiques ; l'autoLIT est une autre méthode.
- Ports Kestrel/Josh/Quant sur contrats non ajustés, pas de parité numérique B-ADJ certifiée.
- Les états natifs sont réinitialisés au roll ; certaines sorties historiques du nouveau
  contrat ne sont pas présentes dans le cache primaire. Comptes d'événements observés seulement.
- VXN/VIX FRED historiques, décalés de deux jours ouvrés ; vintages et publications
  historiques non certifiés. Les valeurs brutes restent locales et sont citées comme CBOE/FRED.
-23cibles incertaines conservées au dénominateur ; test final NQ toujours fermé.
# Modèles d'extension 011/012 — 25 novembre 2026

- Le meilleur joint W1 atteint 17,09 % à minuit ; 80 % non atteints. L'écart de
  +1,03 point sur le meilleur précédent a un IC95 apparié [-0,52 ; +2,58] points.
- Forte variation annuelle : 48,45 % en 2019, 6,18 % en 2024 pour ce même modèle.
- Les deux extrêmes déjà formés ne représentent que 6 des 1 528 cibles connues ;
  cette classe rare ne permet pas d'établir une calibration conditionnelle fiable.
- La disponibilité des barres à leur clôture est supposée ; latence réelle et
  vintages IV conservent les limites précédentes.
- Niveaux de périodes avec prix de plusieurs contrats non ajustés ou données
  inconnues : manquants. Aucun saut de rollover brut n'est utilisé comme cible.
- La capture Λ_σ(MD) n'apporte pas d'équation opérationnelle ni de preuve du
  taux annoncé ; les variables inspirées ne sont pas une reproduction de son algorithme.
# Complément v8 —25novembre2026

Les hausses ponctuelles W1 à11,86%/17,99%ne sont pas des gains robustes établis.
Calendriers CPI/NFP/PPI uniquement2018/2020/2023/2024, FOMC2019/2021/2022/2023/2024.
Les archives annuelles sont préannoncées, mais les révisions successives et
horodatages de chaque version ne sont pas entièrement reconstitués ; disponibilité
conservatrice selon la configuration, sans assimilation à un calendrier actualisé exact.
Ni résultats macro révisés ni réunions d'urgence imprévisibles utilisés.

σ20/MAD/EWMA/GJR/HAR utilisent les observations closes certifiables ; les jours
incomplets sont sautés sans inventer de rendement. Le temps entre observations
n'est donc pas toujours une séance ; l'âge du dernier état est explicite.
Le contexte et les caps héritent encore du proxyATR v7 et du calendrier v2.
Les profils VWAP utilisent les seules barres disponibles du même contrat ; une
semaine incomplète ou un contrat peu actif peut réduire leur représentativité.

La réflexion suppose une diffusion sans drift/jumps. Les chemins sont discrétisés
et sont des prévisions simulées évaluées sur de vraies cibles, pas des données réelles.
Le t4 est un mélange commun de variance, pas un modèle de ticks iid. Le diagnosticα
n'est pas un fit MLE de loi stable. Le leg60min est une convention causale explicite,
pas l'identification d'une manipulation. Turn-of-month et expiration sont des
proxys calendaires déterministes définis au protocole, pas une nouvelle certification CME.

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

## Mise à jour025/v16

025 ne dépasse pas022 : meilleurs conservés18,76 %W1 /5,48 %W2,
validation réutilisée,30 %non atteints. Calendriers OMB2019/2021/2022
candidats désormais récupérés et transcrits ; aucune disponibilité publique
historique certifiée ni utilisation dans les features à ce stade. Les limites
macro des scores antérieurs restent donc inchangées.

026 rétablit des éditions macro2019/2021/2022 étayées par citations primaires
Census datées avant ces années. Les octets historiques exacts restent non
certifiés. L’ajout des dates ne gagne pas :18,12 %W1 /4,45 %W2.
Meilleurs022conservés,30 %non atteints ; testfinal fermé, caps inchangés.

027 : W2 exploratoire 5,54481 % (86/1551), +1réussite non établie.
Le compact retire aussi des variables anciennes ; contrôle028 nécessaire
pour isoler la contribution native. Source OHLCV5s sans timestamps de
réception, délai supposé60s ; aucune assimilation à agressor delta ou carnet.
Meilleur W1 conservé18,76209 %. 30 %non atteints, aucune activation.

Contrôle028 : effet des natives dans le compact isolé algorithmiquement,
pas preuve causale économique : W2+0,64pp[-0,45;+1,68], W1-0,32pp
[-1,35;+0,71]. Validation réutilisée, conclusions non confirmées.

029 ne gagne pas globalement ; géométrie issue d’un port personnel et
définitions de recherche, pas certification d’ordres au carnet ou des dessins
originaux. Références18,76 %W1 /5,54 %W2,30 %non atteints.

030 : pas de gain des pools fixes, pas de conclusion universelle. Le
diagnosticv22 utilise les réalisations pour analyser les erreurs, jamais
pour déplacer les zones courantes ; il ne constitue pas un score prédictif.
Six absences sont incluses dans les23cibles inconnues, pas29échecs distincts.

031 : calibration uniquement sur erreurs de simulations as-of closes, pas
sur un historique réellement publié prospectivement. Sources choisies après
consultation de validation : sélection héritée. Gain W2 six succès nets,
92/1551 (5,9317 %), IC95 du delta[-0,90;+1,74]pp, non concluant.
W1 en baisse, référence022 conservée. Délais natifs W2 supposés60s et
vintages/réceptions historiques non certifiés, limites calendaires/ATR héritées.
30 %non atteints, aucun réglage post-score sous031, aucune activation.

032 : normaliser par variance restante estimée ne prouve aucune meilleure
couverture. Le blend préfixe est une hypothèse fixe, pas une estimation
certifiée de variance future. UpdatedW2 gagne ponctuellement face au
contrôleATR, reste sous031 ; IC incluent0. Aucune modification post-score
du blend/clips, aucune sélection par année ; limites sourcesv8 héritées.
Meilleurs18,7621 %W1 /5,9317 %W2,30 %non atteints, final fermé.

Sourcev25 : les CFD externes locaux ne couvrent qu'une partie de2023–2024,
pas2019–2022. Source cTrader rétroextraite, récéptions historiques non
certifiées, future hypothèse de délai60s à déclarer. Le champ spread utilise
un fallback de profil global : exclu, avec volume. Des CFD EURUSD/or/GER40 ne
prouvent aucune information prédictive NQ ; audit de temps seul, pas de score.
Aucun fichier NAS100/NQ final ni colonne de prix n'a été décodé par cet audit.

033 : OHLC pré2025 des trois sources externes ensuite extraits séparément,
sans spread/volume. GER40 exclu du modèle faute de disponibilité à minuit.
EURUSD/or apportent358dates avec contexte, pas toute2019–2024 ; prix sous
blank et références. Un effet de dimension apparaît même avec colonnes vides,
contrôlé séparément ; availability seul n'apporte pas non plus de gain.
1190séances avant sources ont parité exacte des designs augmentés ; les
absences ultérieures ne suppriment pas les variables externes de l'historique.
Conclusions exploratoires, pas preuve d'absence universelle de relation entre
actifs.30 %non atteints,200tests,12408lignes auditées, aucune activation.

034 : le raffinement local trouve des masses légèrement supérieures sans
nouveau maximum de couverture. Jamais un certificat d'optimum global ou
de probabilité de succès calibrée. Incumbent préservé même si convergence
manque ; aucune séance supprimée. Audit6180masses indépendant des optimisations,
erreur2,22e-16. Références18,7621 %W1 /5,9317 %W2 inchangées, validation
réutilisée et IC sans correction de sélection.30 %non atteints, final fermé.

035 : coordonnées inversibles ne signifient pas prévisions équivalentes ni
amélioration. La perte multi-sorties pèse différemment amplitude et balance,
ce qui change les partitions et les poids des mêmes paires. Aucun nouveau
signal, aucune calibration de masse affirmée. PerteW1 observée, référence
022 conservée ;W2reste sous031.207tests,6204lignes vérifiées, final fermé.

036 : ratio ajusté sur les mêmes entrées historiques qui reçoivent ses poids,
sans validation externe du drift ni preuve de stabilité conditionnelle des
extrêmes. La concentration de masse réduit le support effectif, sans gain ici.
Âge et ratio sous contrôle ; pas de changement post-score de63/clips/C.
Recalcul9270masses via CDF indépendante de la sélection, facteurs partagés
avec production figée : vérifie les calculs, pas l'hypothèse économique.
211tests,9306lignes auditées, références conservées,30 %non atteints, final fermé.

037 : scénarios paramétriques prédictifs, jamais données historiques. Les
classes et sévérités ne sont pas calibrées, le compact6n'est pas le contexte
complet022. Le lissage Scott sur64Sobol/composante ajoute une approximation,
une GMM jointe optimise sa densité jointe et non directement la couverture.
Aucun repli/nonconvergence ni log saturé observé, aucun gain. Audit séparé
réutilise les générateurs et une CDF indépendante : vérifie le calcul,
pas la validité externe du modèle.215tests,9306lignes auditées, final fermé.

038 : L1 modifie la géométrie des partitions et les poids conditionnels,
sans supprimer les grandes extensions. Pas un objectif direct de couverture
conjointe, pas de gain robuste constaté. L1W2 gagne2séances vs contrôle mais
reste sous031 ;L1W1 perd3. IC incluent0, validation réutilisée.218tests,
6204lignes auditées, références inchangées,30 %non atteints, final fermé.

039 : archive2017–2024 entière n'est ni stationnaire ni synonyme d'une
résolution conditionnelle plus fine à profondeur fixe. Comparaison prédéfinie
expanding/rolling504, pas une longueur optimale sélectionnée. Contrôle et
climatologie504préservés, seuls antécédents clos accessibles à chaque cutoff.
Plus de paires mais perte de couverture ici.221tests,6204lignes vérifiées,
références conservées,30 %non atteints, final fermé, aucune activation.

040 : seulement quatre canaux×sixheures pour le matching, face à une forêt
avec plus d'inputs et cadence mensuelle. Le contraste aligné/DTW isole mieux
la géométrie, sans gain robuste établi. Barres closes selon cachev13,
réceptions historiques non certifiées héritées. Préparation du repli lit
des cibles historiques closes, pas de labels actuels/futurs ; ranking n'en
dépend pas, testé et reconstruit.225tests,9306lignes auditées,6180masses/
sélections vérifiées, références inchangées,30 %non atteints, final fermé.

041 termine : baseline exact022291/76 succes W1/W2 ; blank289/73 ; references Quant/Kestrel280/80 (18.0529 %/5.1580 %). References-vs-blank delta -0.5803pp IC95[-1.4829;+0.3868]W1 et +0.4513pp[-0.3868;+1.2895]W2 : aucun gain robuste ni nouveau maximum.228 tests avant scores ;9306 lignes/9270 previsions auditees, controles exacts zones/probabilites/climatologie/masses, caps/ticks/fences/annees/etats/futur/hashes verifies. Neuf copies source et16392 groupes natifs rejoues. Pas de correction de port justifiee ni de parite Pine/receipts certifiee. References022W1/031W2 conservees,30 %non atteints, final ferme, aucune activation. Rapport MIDNIGHT_REFERENCE_CONTEXT_V33.

042 termine : baseline exact022291/76 succes W1/W2 ; transport280/74 (18.0529 %/4.7711 %), learned266/79 (17.1502 %/5.0935 %). Aucun nouveau maximum. Transport-vs-baseline -0.7092pp IC95[-2.2566;+0.7737]W1,-0.1289pp[-1.1605;+0.9671]W2. Learned-vs-transport -0.9026pp[-2.0632;+0.2579]W1,+0.3224pp[-0.5158;+1.1622]W2 ; learned-vs-baseline W1 -1.6119pp[-3.0303;-0.2579].234 tests avant scores,9306 lignes/9270 previsions auditees ;6180 projections/supports/etats/masses CDF reconstruits,1545 poids transport verifies,72 fits mensuels par modele, aucun repli, erreur masse max4.45e-16. Les poids learned sont recalcules par le sampler fige, pas un modele externe.2019 identites des cibles recontrolees. Caps/ticks/fences/annees/etats/futur/hashes valides. Pas de retuning apres gel a5f4f50. References022W1/031W2 conservees,30 %non atteints, final ferme, aucune activation. Rapport MIDNIGHT_FUTURE_TRANSPORT_V34.

Revue calendrier20261125 :92exceptions existantes (70ouvertes/22fermees ;53/15en validation) preservees sanschangerflags/cohorte1551. PreuveNQpause2021corroboree parCME21-244R ; avisclearing2024 insuffisants pourcertifierbornesGlobex.23ciblesinconnues toutesregulieres, categoriesdegrade/trouschevauchantes,2frontiere2025 ; holidaycertification ne lesreparepas. SixSHA sourceslocauxverifies,aucunSHAwebinventé,nouveauprix/testfinal nonslus. Rapport CALENDAR_EVIDENCE_REVIEW_20261125 etmanifesteseparé. Aucunscorepredictif recalculé.

043 termine : le critere decisionnel ne depasse pas L2 de facon robuste. Controle exact022 :291/76 succes W1/W2 ; custom L2 :259/68 (16.6989 %/4.3843 %) ; decision :254/70 (16.3765 %/4.5132 %). Decision moins L2 : -0.3224pp, IC95[-1.5490;+0.9671] en W1 ; +0.1289pp[-0.9026;+1.1605] en W2. Les deux custom perdent W1 face a Scott, mais ce contraste change aussi le rendu et les cibles.241 tests avant scores ;9306 lignes et9270 previsions auditees. Reconstruction de6180 decisions,288 ajustements mensuels par cap,36864 arbres,1061838 noeuds et549351 feuilles ; erreur de score maximale nulle. Le fit est partage avec le code fige ; recompenses, propositions, objectifs, feuilles et routage sont controles separement. Pas de validation externe. Les scores custom ne sont ni densites ni probabilites calibrees. Aucun parametre change apres gel9e39445. References022W1/031W2 conservees,30 % non atteints, test final ferme, aucune activation. Rapport MIDNIGHT_COVERAGE_POLICY_V35.

044 termine : aucun nouveau maximum. Controle exact022 :291/76 succes W1/W2 ; chronologique :237/66 (15.2805 %/4.2553 %) ; permutation fixe :235/59 (15.1515 %/3.8040 %). Chronologique moins permute : +0.1289pp, IC95[-0.9671;+1.2250] en W1 ; +0.4513pp[-0.2579;+1.1605] en W2. Aucun gain robuste du biais chronologique etabli. Les deux modeles perdent W1 face a Scott ; ce contraste change aussi contexte, rendu et objectif.251 tests avant scores,9306 lignes et9270 previsions auditees ; source horaire et legacy reconstruits. Rejeu de6180 sorties et288 ajustements, tous finis, zero repli.121 succes declares par optimiseur,167 sorties finies non convergees au budget200 ; en W1,65/72 atteignent cette limite pour chaque ordre. Erreur de score maximale2.23e-16, objectif1.78e-15, zero ambiguite argmax. Fit partage, support/scaling/recompenses/forward/rendu controles separement, aucune validation externe. Cette limite numerique interdit un rejet universel des sequences supervisees. Aucun parametre change sous044 apres gel8df39b5. References022W1/031W2 conservees,30 % non atteints, test final ferme, aucune activation. Rapport MIDNIGHT_TEMPORAL_COVERAGE_V36.

Suivi des preuves de haltes (25 novembre2026) : les23cibles inconnues restent des echecs. Les huit cas de mars comportent182slots absents, dont175avant09h30NY ; les haltes cash diurnes ne suffisent pas a les expliquer. Les sept autres slots sont compatibles avec des fenetres documentees, sans preuve des statuts exacts NQ ni de capture complete. Les horaires prevus de reprise ne sont pas des premiers trades observes. Regles CME datees preservees : pas de retroapplication des limites nocturnes adoptees en octobre2020. Aucun flag, prix final, score ou cohorte modifie. Rapport HALT_EVIDENCE_REVIEW_20261125 et manifeste separe ; quatre hashes locaux verifies.

045 finalise le26novembre2026, gel e8bd3cd : le budget2000 resolut les arrets a200 sans gain de couverture. Chronologique237/66 succes W1/W2 (15.2805 %/4.2553 %), identiques044 ; permute234/59 (15.0870 %/3.8040 %), un succes W1 perdu, delta -0.06447pp IC95[-0.19342;0]. Baseline exact022291/76. Les288 ajustements declarent succes en118a549iterations ; objectif moindre pour162, egal dans tolerance pour126, aucun accroissement. Les121 controles naturels,2606publications correspondantes, sont reproduits sans refit200. Meilleure optimisation du risque ne produit donc aucun nouveau maximum ici.259 tests avant scores ;9306 lignes/9270 previsions auditees,6180 sorties et288fits nouveaux rejoues ; zero repli, erreur score max2.23e-16, objectif3.56e-15. Fit partage explicitement, calculs support/scaling/recompenses/forward separes, pas validation externe ni preuve optimum global. Interruption avec handle absent consignée : cinq journaux deja presents retrouvent exactement leurs SHA apres reprise du meme gel ; seul le modele incomplet fut reproduit. Note de reprise ajoutee au reporter apres scores, sans changer modele/config. References022W1/031W2 conservees,30 %non atteints, caps inchanges et test final ferme, aucune activation. Rapport MIDNIGHT_TEMPORAL_BUDGET_V37.

046 termine, gel fbe0670 : ajout lineaire de geometrie au head CNN sans gain robuste. Baseline exact022291/76 succes W1/W2 ; blank914237/66, memes zones que045chronologique722 ; physical914216/69 (13.9265 %/4.4487 %). Physical moins blank : -1.3540pp IC95[-2.5790;-0.1289] en W1, +0.1934pp[-0.6447;+1.0316] en W2.758/569 zones changees ;28gagnes49perdus en W1 et22/19 en W2.269 tests avant scores ;9306 lignes et9270 previsions auditees, source horaire/legacy reconstruits,4082vecteurs physiques recontroles.6180 sorties et288 fits rejoues,144paires matched supports/scalers/init identiques,144fits blank avec192coefficients ajoutes nuls. Tous288 declarent succes, zero repli,118a549iterations ; erreur score max2.23e-16, objectif1.78e-15. Fit partage, geometrie/forward/rendu controles separement ; pas validation externe. Echec concerne ajout LINEAIRE, sans interaction ni monotonie imposees ; aucune preuve que geometrie universellement inutile. Aucun retuning sous046. References022W1/031W2 conservees,30 %non atteints, caps et final2025+ inchanges, aucune activation. Rapport MIDNIGHT_PHYSICAL_CONTEXT_V38.

047 termine, gel 0718c81 : aucun gain du biais conditionnel avant tanh. Baseline exact 022 : 291/76 succes W1/W2 ; blank728 : 237/66 ; physical728 : 219/61 (14.1199 %/3.9329 %). Physical moins blank : -1.1605 pp, IC95 [-2.5790 ; +0.1289] en W1 et -0.3224 pp [-1.3540 ; +0.7092] en W2. Les changements de zones touchent 902/756 seances, avec 43 gains et 61 pertes W1, 27/32 W2.

279 tests avant scores ; 9306 lignes et 9270 previsions auditees. Reconstruction de 6180 sorties et 288 fits, avec 144 paires matched et 144 Gblank nuls. Tous les fits declarent succes, sans repli, en 118 a 726 iterations. Erreurs maximales : score 2.23e-16, objectif 1.78e-15, shift 0. Parmi les activations d entrainement repetees, abs(tanh)>.99 concerne 8.8623 % en physical et 11.0288 % en blank ; ce diagnostic ne constitue ni nouvelles observations ni metrique de trading.

Le premier audit a echoue avant replay sur une cle de manifeste mal nommee. Correction du lecteur seul, puis audit complet reussi : modeles, configuration et journaux inchanges. Incident conserve dans CONDITIONAL_GEOMETRY_V39_AUDIT_INCIDENT. Fit partage explicite, references 045/046 sans refit et aucune validation externe. Ce contraste unique est clos sans grille de variantes. References 022W1/031W2 conservees, 30 % non atteints, caps et test final 2025+ inchanges, aucune activation. Rapport MIDNIGHT_CONDITIONAL_GEOMETRY_V39.

Revue Thanksgiving2024 du26novembre2026 : pas de scheduleGlobexNQ dated suffisant retrouve ; les heures de settlement/clearing ne certifient pas les bornes de trading. Les deux fenetres restent non verifiees et aucune attribution trade-date n est nouvelle. Voir reports/THANKSGIVING_2024_EVIDENCE_20261126.md ; aucun changement de cohorte ou prix final.

048 termine, gels ed7a29b puis6c89298 : calibration des propres probabilites022 closes sans gain. Baseline exact022 :291/76 succes W1/W2 ; biais :287/75 (18.5042 %/4.8356 %) ; matrice :281/73 (18.1173 %/4.7066 %). Biais moins baseline : -0.2579 pp IC95[-0.8382;+0.3240]W1, -0.06447 pp[-0.7092;+0.5158]W2. Matrice moins biais : -0.3868 pp[-1.2250;+0.4513]W1 et -0.1289 pp[-0.8382;+0.5803]W2 ; aucun gain robuste.

300 tests avant scores,9306 lignes/9270 previsions auditees.6180 nouvelles sorties et144 calibrations communes aux caps rejouees,1545 backbones et3090 zones controles ; source y/w immutables. Tousfits declarent succes, zero repli ;5a8iterations biais et31a99matrice. Erreurs max objectif2.23e-16, gradient1.13e-16, CDF3.34e-16. Archive2065lignes,434probabilites pre2019 generees et1545copies022validation, toutes absences preservees ; SHA baa06d38... ; premierfit2019dispose252sourceforecasts deja clos. Aucunancien2019-2024 refit pour reconstruirearchive ; backbone rejoue pouraudit expose.

Diagnostics sur1528ciblesconnues seulement : Brier brut0.51516226, biaisproj0.51484405, matriceproj0.51807731 ; logloss0.88995439,0.89063244,0.90510747. Une cible realisee non supportee parpoidsorigine reste cependant couverte enW1 pourbiais/matrice : pas assimiler etatnon-supporte et echecdezone. Masse projetee retiree moyenne1.56e-13biais/1.65e-8matrice, sans creationdesupport. Fit/transformexactetselectionScott partagesdisclosés, selectionclosee/softmax/poids/CDF controlesseparement ; pasvalidationexterne oucalibrationgarantie. Les regles/calendrier/vintages/receipts restentlimites. References022W1/031W2 conservees,30 %nonatteints, caps etfinal2025+ inchanges,aucuneactivation. Rapport MIDNIGHT_STATE_CALIBRATION_V40.
