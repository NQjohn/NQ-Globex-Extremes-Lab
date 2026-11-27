# N08 — jour de séance, contrôle de dimension et information

Gel avant scores. NQ seul, N04 HGB résiduel comme contrôle ; aucune
combinaison avec N07 ou dispersion N05.11variables historiques intactes,
mêmes cas/contrats/ancreclose/D20, publications18h et00hNY indépendantes.
Deux niveaux fixes par jour/horaire,±20par extrême,40par zone, ticks0,25.
Pas de macro, férié, phase mensuelle, IV, nouvelle source ou production.

## Antécédents et contraste

Registre parallèle lu jusqu’à056. market_math_feature_groups_v8 inclut
weekday_sin/cos, issus de scripts/build_indicator_features.py : date de
séance et sin/cos de2*pi*weekday/5. Ce sont des antécédents connus, pas
une découverte du calendrier. Aucun contraste exact local13contreblank13,
N04/largeur40/deuxhoraires retrouvé. N08 fixe une période7comme demandé,
sans comparaison postérieure avec5ou un autre encodage.

Trois branches par horaire :
1. `control11` : journaux N04 gelés, replay exact des niveaux/masses ;
2. `blank13` :11variables plus deux constantes exactement0 ;
3. `weekday13` :11variables plus sin(2*pi*d/7),cos(2*pi*d/7),
   d=weekday de la DATE DE SÉANCE cible (lundi0…dimanche6).

Une publication dimanche18h vise normalement la séance lundi ; ne pas
prendre la date locale de publication. La séance issue du calendrier est
connue à publication, sans observation future ou attribution macro(NFP).
Vérifier les transitions DST et l’identité des11premières colonnes.

Contraste principal weekday13−blank13, même dimension/paramètres.
Blank13−control11 mesure d’éventuels effets de dimension/ties/randomisation.
Si blank reproduit le contrôle, publier la duplication, pas une confirmation
indépendante. Un gain weekday−control seul ne prouve pas l’information.

## Modèles et causalité

HGB N04 inchangé, deux sorties C/logR, paramètres réels sklearn archivés :
squared_error,learning_rate.05,max_iter80,max_leaf_nodes7,min_samples_leaf25,
l2_regularization10,max_bins64,early_stoppingFalse,random_state26026.
Un thread. Pool252labels maximum/minimum60, banque252résidus maximum/
minimum60. Chaque branche13a ses propres prédictions brutes et erreurs
réellement préquentielles ; mêmes dates/labels/supports que le contrôle.
Pas de résidu in-sample ou LOO, pas de normalisation future.

Les deux branches aux DEUX heures sont calculées avant ajout de tous les
labels du jour à leurs historiques/banques. Vérifier end<publication pour
chaque fit/support et fit_end<publication<label_end pour chaque résidu.
Archiver prédictions brutes, dates, features et résidus. Si le contexte de
base est indisponible, même repli diagnostique/statut d’abstention que N04,
pas de zéro inventé pour une information absente. Le blank est une variable
constante intentionnelle, jamais une imputation.

Placement N04 et largeur40inchangés, R>0 dans les scénarios et H>=L.
Modules et archives N01–N07 non modifiés. Aucun indicateur activé, aucun
score C01 appliqué : il ciblait strict_joint d’autres sorties, pas ces
nouveaux modèles ni le joint complet.

## Comptage, sélection et rapport

Préannoncer4nouvelles évaluations (blank/weekday×2heures), cumul32après28,
même si une branche s’avère numériquement duplicative. Les2contrôles11
sont des replays ; aucune évaluation n’est une étude indépendante.
Consigner séparément les duplications réellement constatées, sans effacer
des tentatives après scores ni les compter comme confirmations.

Sélection2021–2023 sur JOINT DE PRIX Globex COMPLET, toutes séances.
Égalité : control11 puis blank13 puis weekday13. Geler les choix avant
agrégation2024 déjà réutilisé.2017–2024 est entièrement du développement
consulté ; test désigné2025+fermé. Aucun nouveau paramètre ou facteur après
scores. Inconnues, absences et abstentions échouent au dénominateur global.

Rapporter toutes branches, prix conjoint/strict, marges, C/R, effectifs,
fréquences, visites avant/après et extrêmes déjà formés. Une capture passée
n’est pas une anticipation. Contrastes appariés principaux et de dimension,
IC descriptifs4semaines/2000réplicats/seed26011, sans correction pour
multiplicité/réutilisation. Aucun50%présumé ou fabriqué par abstention.

Tests avant scores : dimanche18h/date cible, DST, base11/blank invariants,
poison des labels courants, rejet de labels futurs, banques séparées avec
horodatages, immutabilité et largeur/ticks. Aucune re-sélection historique.
