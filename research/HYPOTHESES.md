# Hypothèses préenregistrées

H001 : une distribution des distances normalisées ATR surpasse la projection .5 ATR.
H002 : les six premières heures augmentent la couverture conjointe à cap identique.
H003 : le maximum de masse marginale surpasse la médiane à largeur fixée.
H004 : optimisation conjointe des zones > optimisation marginale ; à tester hors développement.
H005 : Kestrel/Josh/LIT/VWAP ajoutent une information au-delà de prix+ATR ; ablations appariées.
H006 : couverture 80% sous cap étroit peut être inaccessible ; établir Pareto sans gonfler production.
H007 : régimes et quantiles réduisent l'erreur conditionnelle ; calibration temporelle nécessaire.
H008 : ICT/liquidité sont des variables testables, aucune preuve marketing acceptée.

État initial : non testées dans ce laboratoire, sauf résultats explicitement consignés.
# Mathématiques / calendrier v8 — 25 novembre2026

- H-v8-vol : les mesuresσ20/MAD/EWMA/Parkinson/RV/GJR/HAR ajoutent de l'information.
  013 : effets petits et incertains ; pas de saut de couverture.
- H-v8-dev : écarts aux VWAP, ouverture connue et projections d'une jambe60min
  aident à prévoir les extensions. Àminuit W1 :17,99%, +0,90pp avec IC englobant0.
  Hypothèse partiellement soutenue en score ponctuel, pas confirmée statistiquement.
- H-v8-clock : un profil de variance NY apprend le temps restant et les rythmes:00/:30.
  18h W1 :11,41%contre11,09% ; le groupe ne prouve pas un effet propre des horloges.
- H-v8-cal : jours civils, semaine d'expiration standard et dates préannoncées.
  Apport limité ; années macro inconnues maintenues manquantes, pas de proxyNFP fictif.
- H-v8-scale : normaliser les cibles avec la volatilité plutôt que modifier la largeur.
  GJR à18h :11,86%meilleur observé ; aucune preuve de gain robuste ; les autres
  échelles et le modèle de minuit restent en retrait.
- H-v8-law : diffusion brownienne / mélange t4 comme distributions prédictives.
  Ne battent pas les anciens meilleurs ; hypothèses sans jumps/gaps trop restrictives.
  Le diagnosticα caractéristique n'est pas un ajustement complet de loi stable.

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

H-v11-honest/transport : séparation estimation/partition et transport des résidus
chronologiques, échelles ATR/points/racine. EXP-021 : aucun des six modèles
ne bat les références ; meilleure couverture W1 16,57 %, W2 4,32 %.
H-v12-smooth : lisser les masses conditionnelles discrètes en gardant les atomes
zéro ; EXP-022 gelé avant scores (0806399), évaluation en cours.

H-v12-smooth : score ponctuel favorable (18,76 % W1 / 5,48 % W2),
mais IC des écarts englobant zéro ; hypothèse non confirmée, cible30 non atteinte.

H-v13-hourly : décomposer les six heures connues dans leur ordre améliore
les distributions jointes au-delà des agrégats de chemin. EXP-023 préenregistré,
paramètres forest/Scott inchangés ; deux contextes pour mesurer ajout et dilution.

H-v14-transform : noyaux dans un espace log1p/racine des extensions ATR,
pour séparer densité près de zéro et queues ; EXP-024 préenregistré.

H-v13-hourly : non soutenue par023 ; meilleurs17,79 %W1 /5,09 %W2,
sous022. H-v14-transform : non soutenue conjointement ;17,60 %/5,35 %,
pertesW1 vs022 avec IC95 négatifs. Les deux hypothèses conservent leurs
protocoles, résultats, caches privés et manifestes ; aucun réglage rétroactif.

H-v15-distribution : des partitions apprises sur une représentation de la
distribution jointe ou de la couverture dépassent celles apprises sur la
moyenne log des extensions. EXP-025 : deux objectifs fixes, Scott inchangé.

H-v15-distribution : non soutenue par025 ; Fourier presque à égalitéW1,
couverture plus faible. H-v16-calendar candidate : remplacer les années macro
inconnues par calendriers annoncés uniquement après certification historique
de leur disponibilité, protocole futur à figer avant scores.

H-v16-calendar : éditions annoncées étayées par citations primaires datées ;
EXP-026 préenregistré pour tester10variables de dates avec forêt/Scott
inchangés. Résidu de vintage exact explicitement conservé.

H-v16-calendar : non soutenue par026 ; quatre résultats sous022.
Les dates ajoutent une information disponible, sans preuve de gain conjoint.
H-next-native : tester des statistiques5s causales absentes des agrégats5m ;
aucun résultat ni protocole figé à ce stade, aucune assimilation au vrai orderflow.

H-v18-native : texture5s disponible sous hypothèse de délai60s, sans vrai
orderflow, ajoute une information conjointe aux résumés5m. EXP-027 figé
avant scores :32variables, deux contextes et deux estimateurs inchangés.

H-v18-native : pas de gain W1 ; meilleur W2 ponctuel +1séance, incertain,
effet non isolé du retrait des anciens groupes. H-v19-control : EXP-028
compare le compact sans natives au compact027, paramètres identiques.

H-v19-control : comparaison028 effectuée, W2 natif+0,64pp mais IC englobe0 ;
W1 -0,32pp, également incertain. H-v18-native reste non confirmée.

H-v20-Powell : la géométrie des gaps et ranges de retournement observés,
non encore franchis jusqu’à publication, complète la distribution jointe
apprise. EXP-029 préenregistré, quatre évaluations, mêmes contrôles Scott.
Les flags sont issus d’une reconstruction personnelle, pas d’ordres observés.

H-v20-Powell : non soutenue robustement par029. Les légers gains de
contexte compactW1 et completW2 ont des IC englobant0 ; perte complèteW1.
Aucune conclusion sur une méthode originale non identifiée ou du vrai flow.

H-v21-pool : combinaison de masses conditionnelles sur support apparié,
avant sélection du rectangle, dépasse un seul contexte régularisé. EXP-030
préenregistré : deux pools fixes et un contrôle de régularisation identique.

H-v21-pool : non confirmée par030, les deux pools sous leur contrôle.
Diagnosticv22 : médiane Hproche0, biais Lverslebas et grandes erreurs de
queue. Une calibration causale sur résidus de prévisions closes est une
hypothèse suivante, non testée, sans nouvelle performance annoncée.

H-v23-residual: les erreurs fermees des simulations as-of apportent une
calibration utile des centres et dispersions. EXP-031 preenregistre deux
methodes fixes, minimum60/window252/conditional180, quatre evaluations.
Current/future truth poison tests passent; aucune performance encore calculee.

H-v23-residual résultat031 : rejet utile pourW1 (les deux méthodes en baisse),
gain ponctuel conditionnelW2 de6séances (+0,3868pp), IC95 inclut0.
Pas de preuve robuste de calibration améliorée ni de30 %atteints.

H-v24-clock-scale : la variance restante prédite à minuit et sa mise à jour
par variance préfixe normalisent mieux les extensions que l'ATR quotidien.
EXP-032 préenregistré, contrôleATR et deux facteurs fixes, sans retuning.
Horloge issue de séances closes, ratio issu uniquement du préfixe connu.

H-v24-clock-scale résultat032 : non confirmée. Prior sous contrôle aux
deux caps ; updated sous contrôleW1, gain ponctuelW2 sans IC excluant0,
et sous meilleure référence031. Ne pas régler le blend après ces scores.

H-v25-cross : les rendements/variance pré-minuit EURUSD,or et GER40 apportent
du contexte causal supplémentaire. Source locale partielle2023–2024 trouvée,
pas de résultat encore. Disponibilité incomplète conservée et explicitée ;
les1551séances doivent rester dans les futurs scores. Spread rempli avec
profil global exclu. Des contrôles appariés et un gel séparé sont nécessaires.

H-v25-cross préenregistrée033 : deux actifs retenus avant scores selon
disponibilité, baseline/blank/availability/prices pour isoler les effets de
dimension et de présence des données. GER40 écarté du modèle car1contexte
exploitable seulement. Aucun score033 calculé au gel,200tests passent.

H-v25-cross résultat033 : non soutenue sur cette représentation/méthode et
cette période partielle. Prix sous blank et références, faible différenceW1
vs availability avec IC incluant0. Pas de conclusion universelle sur les
relations entre actifs ; ne pas rechercher un seuil de disponibilité après scores.

H-v26-selector : améliorer numériquement la masse du même rectangle prédictif
peut améliorer la couverture par rapport à la grille022. EXP-034 préenregistré,
deux méthodes×W1/W2 ; aucune étiquette courante dans l'optimisation.
Masse monotone ne signifie pas succès réel accru : comparaison falsifiable.

H-v26-selector résultat034 : masse effectivement accrue et vérifiée, mais
aucun gain de couverture robuste ni nouveau maximum. Rejeter l'idée que
ce raffinement local fixe suffit à résoudre l'écart ; aucune preuve de
maximum global, ni impossibilité de tous les autres placements.

H-v27-range-balance : distinguer taille de l'extension totale et direction
d'allocation aide les partitions conditionnelles sans modifier le support.
EXP-035 préenregistré :2coordonnées fixes, deux méthodes×W1/W2, mêmes
features et Scott. Pas de nouvelle information, seulement une représentation.
207tests passent avant scores ; aucun résultat035 encore calculé.

H-v27-range-balance résultat035 : non soutenue. PerteW1 de28succès nets,
IC du delta entièrement négatif, perteW2 de4avec IC englobant0. L'inversibilité
des coordonnées ne rend pas la perte de forêt ni ses partitions invariantes.
Pas de retuning des axes/poids après scores sous cet identifiant.

H-v28-regime : réservoir504 uniforme trop lent face aux changements de
régime ; tester âge seul vs ratio de densité des entrées récentes. EXP-036
préenregistré,63séances et clips/C fixés, mêmes paires et contexte022.
Les poids n'utilisent aucune cible actuelle ou performance historique pour
sélectionner un régime.211tests passent avant scores, aucune amélioration
encore annoncée ; drift d'entrée ne prouve pas stabilité conditionnelle.

H-v28-regime résultat036 : non soutenue. Les deux règles perdentW1 avec
IC entièrement négatifs, W2 sous contrôle sans différence établie. Support
effectif fortement réduit sans gain. Pas de sélection post-score d'une
demi-vie/clips/C différente sous036, ni de généralisation à toute adaptation.

H-v29-mixture : une densité paramétrique conditionnelle peut mieux déplacer
les sévérités positives que le réservoir discret de paires historiques.
EXP-037 préenregistré, GMM conditionnelle avec états hurdle, deux contrôles
baseline/compact, même Scott. Scénarios de modèle et non nouvelles données.
215tests passent avant scores ; probabilités non calibrées et hypothèse
gaussienne exploratoire, aucune garantie d'atteindre30%.

H-v29-mixture résultat037 : non soutenue pour ce protocole. Perte ponctuelle
face au contrôle compact avec IC incluant0, perte nette vsbaselineW1 mais
contexte compact déjà plus faible. Tous états positifs ajustés sans repli ni
saturation ; pas une défaillance de repli. Pas de retuning ni de rejet de
toute densité paramétrique, probabilités/scénarios non calibrés.

H-v30-robust-split : l'impureté L1 peut réduire l'influence des grandes
erreurs sur les partitions sans éliminer leurs observations du support.
EXP-038 préenregistré, contexte complet022, deux critères×W1/W2, mêmes
poids de feuilles et Scott. Pas un objectif de couverture joint direct.
218tests passent avant scores ; aucune amélioration présumée.

H-v30-robust-split résultat038 : non soutenue par un gain robuste. L1 perd
3succès netsW1 et gagne2W2 vsL2, IC englobant0, aucun nouveau maximum.
Support effectif comparable, pas de conclusion universelle sur toutes les
pertes robustes ou tous les objectifs de couverture. Ne pas retuner après scores.

H-v31-history : davantage de régimes historiques normalisés peut enrichir
le support au lieu de concentrer les observations récentes. EXP-039
préenregistré : rolling504contrôle vs expandingdepuis archive2017, mêmes
features/modèle/Scott. Pas une fenêtre optimale recherchée après coup.
221tests avant scores, aucun30%présumé, anciennes périodes possiblement
non stationnaires et limites de source héritées.

H-v31-history résultat039 : non soutenue.26succès netsW1 perdus avec IC du
delta entièrement négatif,3W2perdus avec IC incluant0. Davantage de support
effectif mais couverture inférieure, sous hyperparamètres fixés. Pas de
retuning de longueur/capacité sous039, ni de rejet universel des fenêtres croissantes.

H-v32-sequence : similarité élastique du chemin observé peut choisir des
analogues différents de résumés aplatis et de l'alignement strict.040figé,
band1heure et4canaux du cachev13, contrôle aligné même cadence/scaling/K,
baseline exact022, aucun nouveau prix ni création d'observations.
225tests passent avant scores ; aucune amélioration présumée.

H-v32-sequence résultat040 : non soutenue par un gain robuste du warping,
2succès netsW1/4W2 de plus que l'alignement mais IC incluent0. Les deux
analogues sont sous baseline, avec un contexte plus réduit et une autre
cadence. Pas de rejet universel de tous les chemins/résolutions/métriques,
ni de changement post-score du band/K/canaux sous040.

H-v33-reference: existing Quant/Kestrel research inputs may add information to full022 Scott context. Baseline removes20 columns, blank masks their values, references retains them. Matched references-vs-blank comparison separates input content from dimension/randomness changes. No Josh/manual LIT, no new data, no assumed gain.228 tests before scores.

H-v33-reference resultat041 : ajout archive Quant/Kestrel non soutenu par gain robuste face au blank ; aucun nouveau maximum, IC incluent zero. Ne pas conclure a inutilite universelle des indicateurs ou parite du port. Aucune ablation de famille apres scores sous041.

H-v34-future: baseline final extensions embed historical prefix censoring. Same-date future excursion pairs transported through current barriers may retain useful information. Transport-vs-baseline isolates representation plus Scott atoms/bandwidth effects; learned-vs-transport isolates partition targets. Six fixed evaluations, no post-score tuning or presupposed gain.

H-v34-future resultat042 : hypothese non soutenue par gain robuste ; transport seul sous baseline, apprendre U,D perd encore W1. Le contraste learned-vs-baseline est negatif avec IC95 excluant0W1. Pas de conclusion universelle sur toute modelisation de futur. Pas de retuning sous042.

H-v35-policy: partitioning for best-action coverage may allocate capacity more directly than vector membership variance. MatchedL2/decision contrast isolates gain formula; comparisons with Scott also change rendering and objective. No claim30 achievable, no action-grid retuning after scores.

H-v36-temporal : des filtres supervises peuvent exploiter une adjacence horaire que les resumes aplatis et distances DTW fixes ne valorisent pas. Le controle permute conserve les24valeurs et les722parametres ; il change le voisinage des filtres, sans retirer information. Pas de recherche architecture/seed/penalite sur validation. Comparaison a Scott multifactorielle, aucune performance supposee.

H-v35-policy resultat043 : aucun gain robuste du meilleur gain decisionnel face au controle L2. Le menu fini et arret strictement positif restent des limites documentees ; pas de retuning sous043 ni de conclusion universelle sur toutes les politiques de couverture.

H-v36-temporal resultat044 : pas de gain robuste de chrono face a permutation, aucune nouvelle reference. Limite du budget :167/288 ajustements finis ne declarent pas de succes et atteignent200 iterations. La representation, le petit echantillon et optimisation limitee interdisent une conclusion universelle ; aucun retuning sous044.

H-v37-budget : le budget200 laisse167fits044 au plafond. Budget2000 unique, fige avant scores, teste diminution du risque d entrainement et des arrets par limite ; ne suppose ni optimum global ni gain predictif. Les121fits deja declares reussis doivent conserver sorties et comptes. Comparaison couverture045moins044 sur toutes1551seances, sans nouvelle grille ni alteration de044.

H-v37-budget resultat045 : hypothese numerique soutenue (288succes declares,162objectifs reduits) mais aucune amelioration predictive. Le manque de convergence au budget200 ne suffit pas a expliquer la faible couverture. Pas de budget supplementaire sous045 ni changement de044.

H-v38-physical : les24canaux du CNN ne codent ni largeur/ATR ni barrieres exactes. Tester leur contenu en comparant physical914 a blank914, pas une nouvelle information universelle :018/022 utilisent deja largeur/geometrie. L addition est lineaire au head, sans interactions ni monotonie imposees. Aucun gain suppose, aucune recherche de grille ou retuning apres scores.

H-v38-physical resultat046 : omission reelle du CNN mais correction additive ne gagne pas. Perte W1 face au blank avec IC95 excluant0 ; petite hausse W2 incertaine. Blank reproduit exactement zones045 ; tousfits declares reussis. Pas de conclusion universelle sur interactions geometrie-chemin, pas de retuning de046.

H-v39-conditional : biais partage avant tanh peut modifier sensibilite au chemin selon geometrie, contrairement au logit additif046. Un seul contraste physical728 moins blank728 de memes dimensions ; comparaison914 multifactorielle. Ce nest ni porte multiplicative ni contrainte physique et46negative ne prouve pas que cette interaction manque. Pas de gain suppose ni de nouvelle grille apres47.

H-v39-conditional resultat047 : aucun gain robuste du biais avant tanh, pertes de compte W1/W2 face au blank. Gradient et sorties verifies, tousfits declares succes, saturation de training non accrue. Ce contraste unique est clos sans autres placements/filters/gates sur validation. Pas de conclusion universelle sur toutes interactions ou toute geometrie.

H-v40-state : recalibrer probabilites022 sur previsions reellement anterieures closes peut corriger erreurs conditionnelles sans changer paires historiques. Un calibrateur commun W1/W2 ; masse sur etat originalstrictementpositive seulement, projection/renormalisation explicite. Ratios intra-etat preserves, mais Scottbandwidth/neff/grille ponderée varient. Hypothese distincte du hurdle deja present ; aucune calibration ou couverture garantie. Final2025+ et caps inchanges.

H-v40-state resultat048 : aucune amelioration de couverture. Correction biais presque neutre ; matrice degrade aussi Brier/logloss. Projection de masse trop faible pour expliquer globalement la perte. Source022 deja raisonnable ne necessitait pas une grande correction demontree. Pas de fenetre/penalite/covariable alternative sous048 ; archive causale conservée pourprovenance.


H-v41-separate-kernels (049, avant scores) : les contextes022deviations et027native_compact peuvent fournir des lois complementaires. Contrairement030, chaque composante conserve ses poids et bandes Scott ; melange des masses apres noyaux sur grille union. Poids fixe0.5 contre scalaire appris mensuellement sur252previsions source deja closes, min60, ridge10 vers0.5. Controle exact de chaque source sur sa grille originale. Un endpoint sur grille union peut differer du controle source ; learned-vs-fixed isole apprentissagealpha. Densite mixte atomique/continue commune ; doublezero structurel sans ajout de support, penalite constante seulement numerique et vraielogscore nonfinie explicite. Aucun gain suppose, aucune grille de reglages, caps et testfinal inchanges.

H-v41 resultat049 : le melange des lois Scott separees ne soutient pas un gain. Fixed273/81 et learned268/82 succes W1/W2, contre022291/76 et027262/86. Apprendrealpha par densite ne suffit pas a ameliorer la couverture souscaps. Aucun retuning049 ; le contraste learned-fixed conservegrille etcomposantes. References022W1/031W2 conservees.


H-v42-prior-phase (050, avant scores) : la concentration temporelle de variance dans la derniere seance cloturee peut distinguer des contextes que le seul niveau de volatilite ou une horloge moyenne ne distingue pas. Trois parts de RV (00-09:30, 09:30-16:00, 16:00-fin NY) ont pour denominateur la RV totale de cette seance ; la part 18:00-minuit est implicite. Il ne sagit pas dun nouveau sigma ou dune modification de cible. Derniere vraie seance du calendrier, meme contrat, admissibilite et couverture existantes ; source invalide reste manquante sans recul selectif. Quatre methodes : baseline exacte022, dimensions blank, disponibilite seule, valeurs. Le contraste principal valeurs-disponibilite conserve la dimension et le motif de valeurs manquantes. Aucun score, gain suppose ou retuning ; caps et reserve finale inchanges.

H-v42 resultat050 : les parts de variance de la derniere seance close ne soutiennent pas un gain robuste face au controle de disponibilite. Valeurs279/78 contre disponibilite285/73, IC incluent zero dans les deux caps. Aucun nouveau maximum ; la source reste causalement disponible1506/1551fois mais cette representation ne suffit pas. Pas de retuning des phases sous050.


H-v43-local-LOO (051, avant scores) : un ajustement du decalage geometrique entre query et voisins peut ameliorer les severites conditionnelles sans modifier les masses des quatre etats022. Famille deja exploree par transport021 ; nouveaute limitee a regression locale ponderee, conditionnelle a letat et leave-one-out sur log extension positive. Trois covariables fixes : barrieres H/L normalisees ATR et log(ATR/ancre), mediane/IQR du support du fit mensuel original. Pentes ridge10 avec intercept libre, effectif pondere des autres lignes >=20. Etat0/zeros/poidsnuls inchanges, echec numerique ou changement detat => identite pour tout letat. Baseline et penteszero doivent reproduire022bitpourbit ; positions nouvelles, bandes/grille/dependance peuvent changer. Aucune grille de ridge/predicteurs ou serie de transports apres ce test borne. Aucun label courant.

H-v43 resultat051 : correction locale LOO des severites historiques non soutenue par gain ;278/67 contre291/76. Contraste W1 negatif avec IC95 sanszero, W2 sansgainrobuste. Les invariants de masses/poids/etats sont respectes, mais les positions et bandes peuvent beaucoup changer. Cette variante ne justifie pas de nouveaux seuils/ridges/clips apres resultats.


H-v44-planned-BEA (052, avant scores) : les dates initialement annoncees GDP et Personal Income and Outlays peuvent fournir un contexte conditionnel absent des familles CPI/NFP/PPI exploitees en026. Trois editions OMB locales2019/2021/2022,72dates exactes, pas de valeurs/surprises ni reports effectifs. Information date/proximite en sept colonnes, cap31 dans la meme annee. Source inconnue reste manquante et les directions sans evenement restentNone. Baseline022, blankdimensions, disponibilite/missingness, calendrier complet ; contraste principal calendrier-disponibilite. Source connue selon conventionJan1 et preuvesannonceprecedente, octets historiques exacts noncertifies. Cible/caps/calendarNQ inchanges, pas de grille par famille/annee/proximite.

H-v44 resultat052 : information des dates initialement planifiees GDP/PIO sans gain robuste sur controle de disponibilite ;287/72contre283/66, ICincluentzero. Aucun nouveau maximum face291/92references globales. Ne pas choisir famille/annee/proximite apres resultats ; limites de provenance initiale et validation reutilisee maintenues.


H-v45-next-quarter (053, avant valeurs/scores) : niveaux et activite observes entre le contrat NQ courant et son label trimestriel suivant peuvent ajouter un contexte absent du seul chemin courant. Prix next5m ancre au front natif5s autour du dernier record1s next, pas une quote synchronisee ni du sentiment/fairvalue/orderflow. Septchamps : disponibilite, fraction/age, dernier/moyen/changement gapATR et logratio volumes des memesrecords observes. Lag60s fixe avant analysevaleurs, pas de remplissage ou minimumcouverture saufunrecord ; driftNone siN1, ratioNone si0volume. Baseline022,blank,qualite vraie et valeurs ; contraste principal valeurs-qualite conservequaliteetmissingness. Les1551seances restent, rawprices sansajustement/TRroll, mappingas_of relatif nonsecuritymastercertifie. Aucun gain suppose ou nouvelle grilleapresresultat.

H-v45 résultat053 : valeurs inter-échéances285/85 contrequalité286/73. W1sansgain ; W2gain ponctuel12succès maisIC95touche0 etpasnouveau maximum92. Cela ne confirme pas indépendamment la valeur du proxy ; pas de réglage de lag/fréquence/coverage après résultat.


H-v46-residual-stage (054, avant scores) : le bloc inter-échéances figé peut identifier un régime des erreurs des prévisions déjà émises, distinct du partitionnement des cibles brutes053. Ce croisement adaptatif de031et053 ne constitue ni nouvelle information de marché ni preuve indépendante. Contrôle exact031 à12dimensions, puis blank/qualité/valeurs à19 ; même252erreurs closes, min60, forêt>=180, paramètres/calendrier mensuel/Scott inchangés. Sources toujours022W1/027W2, aucune récursion de sorties031 ni historique pré2019 inventé. Jointure par publication et disponibilité historique propre ; pas de sélection cap/champ/fréquence/seuil après ce test borné.


H-v47 / EXP-20261126-055 before scores: signed same-contract intersession boundary gap may add information absent from current-prefix returns. Exact previous open calendar session chosen before quality; previous full grid and exact final/current first bars required. No last-good substitution or settlement claim. Three fields availability/closure hours/signed gap ATR; matched baseline/blank/quality/values, unchanged022 Scott and caps, ALL1551, final2025+closed. No gap threshold/year/weekend grid after outcome. Source-code freeze then audited feature freeze before scores.


H-v46 outcome: values269/96 versus quality270/91, ALL1551. W2 exploratory best96, four net over031 but interval includes zero; W1 under022. No robust main contrast and no independent confirmation. Bounded curve/stage branch closed, no field/lag/frequency/stage grid. Goal30 not achieved.


H-v48 / EXP-20261126-056 before scores: OHLCV1s retained-record activity level and between5m concentration may add context beyond prices/volume. Fixed72complete current-contract bars at nominal availability; level=sum(n)/(72*300), concentration=72*sum(n*n)/sum(n)^2-1. Zero total level0/concentrationNone; missing bars never0. Fourfields availability/coverage/twovalues; baseline/blank/quality/values exact022Scott. Primary values-quality and W1 priority, bothcapsALL1551reported. Counts nottrades/uniquesecondcertification; possible overlapnativecoverage. Source+feature freezes, no windows/ratios/stage grids after negative.


H-v47 outcome: signed gap values289/79, quality285/71, ALL1551. Neither matched interval excludes zero; no new maximum. Branch closed without gap thresholds, windows, sign or weekend subgroups. Original zero-context and audit path incidents preserved without model tuning. Goal30 not reached.


H-v48 outcome: record-activity values281/71 versus quality282/69, ALL1551; intervals include zero, no new maximum. Blank and quality zones identical after constant-feature partitioning. Branch closed without windows, count/volume ratios, thresholds or stage variants. Goal30 not reached.


H-v49 / EXP-20261126-057 before source price generation: sequential future OHLC blocks can reveal dependence absent from a static paired-extrema distribution. Main Markov versus independent uses identical closed source dates, exact calendar transition pairs and512common uniform paths. Explicit paired G/C/U/D at donor00ATR, next state body/range excluding jump. Last504SOURCE closed dates before quality, min60 distinct donors; K=max60ceilN/4, IQRrule040, exact squared-distance ties all included then canonical sampling. Source archive private futures protected end<=fit, current initial/calendar only, no future completeness gate. Exact022 baseline and causal whole-publication fallbacks, no redraw/clipping. W1 priority, bothcapsALL1551, no post-negative transition grid, final2025+closed.

H-v49 outcome / EXP-20261126-057: frozen Markov259/69 joint successes W1/W2 versus independent236/69 and exact022Scott291/76, on ALL1551. The primary matched W1 contrast is +1.4829pp, CI95[+0.1289;+2.9658]; W2 is 0pp[-1.0961;+1.0961]. This is a narrow W1 dependence effect within the frozen generator, not a new best or independent validation: Markov minus Scott W1 is -2.0632pp[-3.9974;-0.1934]; versus best054W2 it is -1.7408pp[-3.2882;-0.2579]. Both methods/caps share81causal insufficient-support fallbacks and1464active publications, no numeric fallback; all1551sessions, six missing forecasts and23unknown targets remain in the primary denominator. Full6180new-output audit passed with zero mass error. Negative predictive branch closed: no state/K/window/seed/path-budget/signature/kernel/cap grid follows. Best022W1=291 and054W2=96 remain; no30percent, no final2025+access, no production.


H-v52 / EXP-20261126-059 before real clock-feature generation: the actual previous closed session first-extremal5mbar trading-time ranks may add information beyond prior levels/current-prefix ages and050variance shares. Exact first ties, phases=(index+0.5)/activeN, samecontract/fullcalendargrid/originalclosedpriortraining_valid, selectedcalendarbeforequality with no oldergoodbackfill. Threefields flag/Hphase/Lphase. Original022Scott baseline/blank/quality/values, unchanged504/min60/monthlyforest,8evaluationsALL1551 W1/W2. Main values-quality, no timing/lag/window/side/subgroup/model-stage grid after negative. PhaseA source/model/protocol freeze then independent real-source reconstruction and feature freeze before scores.26synthetic source/modeltests passed; actualavailability unknown and no30gain assumed. Final2025+closed.


H-v51 / EXP-20261126-058 before CPI predictor scores: last-published national CPI-U NSA all-items annual percentage and initial-release calendar age may condition the original022 distribution beyond existing planned-event/IV context. Exactly3fields availability/age/rawsignedannualrate, no surprise/core/trend/index reconstruction. Baseline/blank/quality/values original022Scott504/min60; main values-quality zeros BOTH known numeric age/rate while retainingflag/missingness, so no isolated-rate attribution. Whole-source proof conditionalR1documentarylevel covers108captures/97requiredinitials/99appendonlyevents/2065midnightjoins; all publication dates effective nextNYcivilmidnight, no same-day0830future. Sourcehelper/model/config frozen before features; builder frozen a0aa609,preflight b1be2f2 before2065rowgeneration. All1551validation retained, missingforecasts/unknownlabels fail, final2025+closed, capsunchanged. Separate immutable source config and frozen run config preservecodehashlineage. Independent featureaudit andfinalfeaturefreeze required beforefit. No age/rate/threshold/core/stage grid afternegative, no30gain assumed.


H-v52 outcome / EXP-20261126-059: frozen prior-extrema-bar clocks do not support a predictive gain. Baseline022 exactly291/76 joint successes W1/W2; blank285/74; quality288/75; values282/75 (18.1818%/4.8356%), ALL1551. Primary values-quality is -0.386847pp CI95[-1.225016;+0.451322] W1 and0pp[-0.773694;+0.838169] W2; both intervals include zero. Source timing context is available1506/1551 validation sessions, with45 missing contexts retained (24contract mismatches/21invalid closed priors), and does not improve the frozen global references291/96. This is a negative result for this bounded rank representation, not proof that all prior-session timing is useless. Independent4130row source/legacy audit, generic12408row/12360forecast verification and complete9270new-output/216monthly-check replay passed with zero weight/CDF error; forest/Scott and frozen calendar construction are shared, not external validation. Branch059 closed: no alternate tie convention, timing normalization, lag/window, side, subgroup, stage, seed/kernel/cap grid. Final2025+closed, caps unchanged, no production, no30percent. CPI058 remains calculating/not audited; saved aggregate remains406through057 pending completed audits of both additions.



H-v53 / EXP-20261126-060 before real source generation: current18–00 ordered5mCLOSE maximumdrawdown/drawup may summarize interior path order absent from hourly summaries and explicit scalar native features. Existing raw information, substantial overlap; max(DD,DU)=close-range, not two independent experiments. Exactly72closes (first18:05,last00), noopenprepend or00startbar, nohigh/lowintrabarordering. Threefields availability/DD_ATR/DU_ATR usingoriginalclosedATR, exactcurrentcontract/fullgrid/nominalbarend;flat0/0valid. Original022Scott/deviations baseline/blank/quality/values,504/min60/bothcaps/ALL1551. No currenttruth/valid/training-valid availabilitygate, no olderbarfill/newATR/calendarflags.60newsynthetic source/modeltests pass beforeactualcachedecode; source/model/protocolfreeze thenindependent sourceaudit/featurefreeze before scores. No window/lag/clock/resolution/threshold/stage/parametergridafternegative. No30assumed, final2025+closed.


H-v51 outcome / EXP-20261126-058: conditional last-published CPI age/annual-rate context does not establish a robust predictive gain. Exact022 baseline291/76 joint successes W1/W2; blank and quality285/74 with EXACTLY identical zone pairs; values286/77 (18.4397%/4.9645%), ALL1551. Primary values-quality: +0.0644745pp CI95[-0.709220;+0.838169] W1, +0.1934236pp[-0.515796;+0.902643] W2. Both include zero; global best remains022W1=291 and054W2=96, no30percent. Quality zeros BOTH known numeric initial-release age and raw annual rate, so the contrast cannot identify a rate-only effect. All2065source contexts/1551validation contexts are available under the separately approved conditionalR1documentary ledger:108captures/97requiredinitials/99appendonlyevents/2065joins, nextNYcivilmidnight and initial age preserved. No forensic historical-byte/receipt certificate is claimed. Independent2065feature/legacy audit,12408row/12360forecast generic checks,3102exact022baseline rows and9270new-output/216monthly-check replay passed with zero weight/CDF error; forest/coreScott shared. The Windows path-dispatch incident changed only an adapter and retained all forecast SHA. Branch058 closed negative without age-only/rate-only/core/trend/surprise/threshold/stage grids. All1551, six absent forecasts and23unknown targets remain failures; final2025+closed, fixedcaps/no production. Ranking now422saved evaluations/57source files through059, controls and repeated models included;060 remains live under7fc7871 and excluded until audited. This supersedes earlier pending058/consolidation status notes, not their historical source/protocol records.


H-v53 outcome / EXP-20261126-060: the bounded current-prefix ordered CLOSE DD/DU pair does not establish a robust predictive gain. Exact022 baseline291/76 joint successes W1/W2; blank and quality285/74 with exactly identical zones; values286/74 (18.4397%/4.7711%), ALL1551. Main values-quality is +0.0644745pp CI95[-0.709220;+0.838169] W1 and0pp[-0.838169;+0.838169] W2. Nineteen gains/eighteen losses W1 and20/20 W2; both intervals include zero. Source context is available1545/1551 validation sessions; six incomplete grids remain in the cohort, with six forecast absences and23unknown targets counted as failures. Independent4130snapshot/5363748ordered-pair source audit, generic12408rows/12360forecasts,3102exact022baseline rows and9270new-output/216monthly-matrix replay passed with zero weight/CDF error; forest/coreScott shared, no external validation. DD/DU overlap existing path information and max(DD,DU)=close range, not independent observations. Close this branch without windows, lags, tie conventions, resolution, thresholds, stages or kernel grids. Best291/96 unchanged;30percent not reached, final2025+closed, fixedcaps/no production. Verified ranking now430saved evaluations/58files through060; earlier live060/excluded-ranking notes are historical snapshots superseded by this audited outcome. Full1093test checkpoint covers060+adapter, not futurev55; Fedv54 remains metadata/PIT pending andv55 a numerical prototype only.


EXP-20261126-061 — hypothèse préenregistrée au protocole MIDNIGHT_FED_POLICY_CONTEXT_V54 et gel053ae4c avant fit : valeur supérieure annoncée Fed + âge civil du dernier changement réel de paire, conjointement, au-delà de disponibilité seule. Disposition : values-quality -4succès W1/+4 W2 sur1551 ; CI95 exploratoires en points de pourcentage[-1.096067;0.515796] et[-0.580271;1.096067]. Aucun gain établi, W1 prioritaire négatif et meilleurs291/96 non battus. Branche bornée close sans taux seul/âge seul, nouvelle fenêtre/lag ou grille. Audits passés ; source conditionnelle et validation réutilisée explicitement.
