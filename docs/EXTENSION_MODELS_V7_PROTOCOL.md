# Extensions futures et extrêmes déjà formés — expériences 011/012

Protocole fixé avant les nouveaux scores. Développement 2017–2018, validation
2019–2024, mêmes 1 551 séances, mêmes 23 cibles inconnues pénalisées. Réserve finale
NQ >=2025 fermée. W1=50 points totaux par zone, W2=50×ancre/27000, tick 0,25
sans dépassement. Les anciens modèles, résultats et journaux restent intacts.

## Cibles distinctes selon l'heure

À minuit : E_H=(HOD−haut observé)/échelle et E_L=(bas observé−LOD)/échelle,
non négatives. La masse en zéro est conservée explicitement. Quatre états :
0=les deux déjà formés ; 1=extension H seulement ; 2=extension L seulement ;
3=extension des deux. Un extrême formé peut être égalé plus tard sans extension.
L'état réel courant n'entre jamais dans les variables : il est joint au journal
après calcul des prévisions, pour les diagnostics seulement.

À18h : aucun préfixe de séance n'existe. Toute la séance est future ; prédire
les deux distances SIGNÉES à la clôture précédente connue. Un HOD peut être
sous cette ancre après un gap baissier. Aucun état « déjà formé » artificiel,
aucune contrainte de signe imposée aux cibles de18h.

## Variables causales et piste de la capture utilisateur

Socle market : volatilité/prix, extrema connus, retours, volume, calendrier,
VXN/VIX retardés issus de l'expérience010. La même réserve sur les vintagesIV
et heures historiques de diffusion reste applicable.

Path : amplitude et position de clôture, ancienneté/première apparition des hauts
et bas, nombre de nouveaux extrêmes, volatilité réalisée et semi-volatilités,
efficacité directionnelle, asymétrie, occupation près des extrêmes, retour/volatilité
de la dernière heure, part de volume récente, âge de la dernière donnée.
À minuit : uniquement18h–00h clôturé ; à18h : dernière séance terminée du même
contrat. Aucune barre d'ouverture terminée ou information de la séance future.

Liquidity : hauts/bas/milieux de la dernière séance, semaine et mois terminés,
semaine/mois en cours LIMITÉS aux séances déjà terminées et au préfixe connu,
distances aux bandesVWAP/SD et confluence proche, ranges passés5/20.
Un niveau de prix portant sur une période avec données inconnues ou plusieurs
contrats non ajustés reste manquant ; aucun écart de rollover brut n'est présenté
comme signal. Les ranges intrajournaliers en points restent comparables.
Semaine et mois suivent les dates de séance du laboratoire ; aucune convention
de période externe absente de la capture n'est prétendue reconstituée.

La capture « Project Formula: Λ_σ(MD) » décrit des zones claires/sombres et des
objectifs jour/semaine/mois, mais aucune équation calculable, règle temporelle ou
preuve d'un taux conjoint95% à largeur figée. Elle inspire des hypothèses de
niveaux connus, pas une reproduction de formule ni une validation de mécanismes
institutionnels. Copie locale privée et empreinte : research/hypotheses/market_delivery_v7.json.

Trois ensembles gelés : market ; market+path ; market+path+liquidity.
Imputation par médianes de train avec drapeaux de manque. Aucune suppression de séance.

## 011 — changement de représentation des cibles

18h : voisinage empirique, distances signées. Minuit : contrôle avec anciennes
distances à l'ancre et voisinage des extensions non négatives, sans déplacer
artificiellement les observations historiques d'un préfixe à un autre.
Fenêtre504, minimum60, quart des voisins avec minimum60, IQR du passé par
variable et unité1 pour drapeaux de manque.18variantes :6à18h et12àminuit.

## 012 — autres modèles de distribution

- Leaf forest, aux deux horaires : ExtraTrees multi-sortie128arbres, profondeur6,
  min_samples_leaf20, max_features0,8, bootstrapFalse, graine271828, un thread.
  Fit mensuel sur au plus504exemples terminés ; masses conditionnelles par
  fréquence de partage des feuilles, divisée par taille de feuille. À minuit,
  log1p(extensions) pour construire les partitions, paires réelles d'extensions
  conservées pour la distribution et la projection.
- Residual forest à18h : même forêt, fit sur les trois premiers quarts du passé,
  dernier quart en calibration de résidus appariés ; centre courant + résidus.
- Hurdle forest àminuit : forêt de sévérité sur le premier75% ; classifier
  HistGradientBoosting100itérations,7feuilles,leaf30,lr0,05,l2=10,early_stoppingFalse,
  graine271828. Probabilités des4états corrigées par ratios de fréquences sur le
  quart de calibration non utilisé au fit du classifier. Distribution de sévérité
  issue des paires de fit et pondérée par ces probabilités d'état.
- Hurdle logit-neighbors àminuit : LogisticRegression C=0,1,max_iter500, graine271828,
  centrage médiane/IQR du fit (échelle1 si IQR quasi nul), même correction de
  fréquences sur calibration. Au sein de chaque état, quart des voisins du fit,
  minimum20 limité au nombre disponible, paires d'extensions conservées.

Pour modèles à calibration : dernier quart, minimum30 ; minimum180histoires,
sinon repli documenté sur voisinage. Calibration marginale des fréquences d'état,
pas preuve d'une calibration conditionnelle exacte. États sans exemple de fit
de sévérité : masse nulle et renormalisation, pas d'extension fictive inventée.
Aucun paramètre choisi après les scores de validation.
012 :12variantesà18h et18àminuit, soit30. Total011+012 :48variantes.

## Publication et mesures

Rectangle conjoint pondéré exact sur les deux zones au tick, avec support connu
àminuit ; aucune augmentation de largeur. Départages déterministes. La masse
empirique du rectangle n'est pas un taux réel de couverture garanti.
Si des échantillons prédictifs résiduels à18h inversent H et L, leurs deux valeurs
sont ordonnées pour conserver H>=L ; aucune observation réelle n'est modifiée.

Mesure principale : couverture conjointe globale sur toutes les séances.
HOD,LOD, absences et labels inconnus séparés ; future-only mesuré àpart.
Àminuit : couverture par état réel0/1/2/3, Brier multiclasses, log-loss et comparaison
aux fréquences historiques. Ces cohortes ne remplacent pas le dénominateur global.
Bootstrap blocs10,2000répétitions,graine271828 ; IC non corrigés des essais multiples.
Comparaisons appariées entre contrôles, modèles et ajouts de variables sur les mêmes jours.
Les53tests précédents et les nouveaux tests de causalité doivent passer avant scoring.

## Reprise technique sans changement statistique

Les premiers lots ont été interrompus par l'export JSON des tableaux de probabilités
NumPy àminuit. Les journaux18h terminés sous7772e13 sont conservés avec leurs hashes.
La correction convertit ces probabilités en listes et reprend les journaux complets
existants sans les modifier. Ni variables, modèles, réglages, cibles, largeur ou
départages ne changent. L'incident et les fichiers repris sont consignés dans
results/EXTENSION_V7_SERIALIZATION_INCIDENT.json et les manifests finaux.

Une seconde reprise technique conserve les12journaux18h de012 et déplace la
limitation à un thread depuis chaque prédiction vers un contexte unique du lot.
Le test compare à l'identique les distributions, poids et probabilités avant/après.
Aucun paramètre statistique ne change ; empreintes des fichiers conservées dans
results/EXTENSION_V7_THREADING_RESUME.json. Cette optimisation évite de répéter
la découverte des bibliothèques de calcul à chaque séance.

Sources techniques primaires consultées :
https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.ExtraTreesRegressor.html
https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html
https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html

Référence de recherche complémentaire : Nicolai Meinshausen, Quantile Regression
Forests, JMLR7(35):983–999,2006, https://jmlr.org/papers/v7/meinshausen06a.html.
L'estimation de distributions conditionnelles par feuilles inspire l'approche ;
notre adaptation ExtraTrees/paires/rectangles ne reprend pas automatiquement les
garanties théoriques ou résultats empiriques de cet article.
