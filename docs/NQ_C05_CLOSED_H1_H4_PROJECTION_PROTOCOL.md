# C05 — deux jambes de bougies closes H4/H1 à00 — protocole pour revue uniquement

26novembre2026, après clôtureC03/C04/N18. **Aucun code de cette méthode, comptage, score ou fit lancé.** Deux décisions proposées, projection et placebo ;47évaluations achevées,49seulement si elles sont exécutées. N14 demeure contrôle. Le résultat de C04 n'est ni effacé ni retuné.

## Mécanisme et antécédents bornés

Hypothèse : l'alignement de projections de deux déplacements clos non chevauchants àdes horizons H4/H1 pourrait localiser une extension de prix mieux qu'un décalage du même catalogue. Motivation limitée :97,261%des3067jambesC04initiales durent moins d'une heure ; leur échec ne teste pas cette échelle. C03a montré une association temporelle avec des référencesH1/H4 mais ne prouve pas l'utilité d'une projection ni d'un snapshotà00.

Déduplication consultée : racine `MARKET_MATH_V8_PROTOCOL.md`, `src/features/market_math.py::deviation_features` utilise le plus grand déplacement absolu de clôtures contiguës60min et des extensions **opposées** `end-m*leg`,m2/2,5/4 ; ce sont des variables de modèle, pas un alignement direct de deux bougiesH1/H4. `MIDNIGHT_HOURLY_V13_PROTOCOL.md` EXP023a déjàles retours open-close de chacune des six heures : le contenuH1n'est pas nouveau en soi. `MIDNIGHT_POWELL_GEOMETRY_V20_PROTOCOL.md`/`src/features/nahom.py` concernent FVG/OB/ATPretardé, pas cette équation. N11emploie les anciens extrêmes1/5/20séances comme support ; C04emploie trois jambes de pivots5min2/2. Ces antécédents sont proches ; le contraste retenu est la construction directe cross-horizon et son témoin, pas une nouveauté générale. Aucun doublon exact trouvé dans ce périmètre documentaire et sources ; pas preuve d'absence universelle.

## Sources et formule propres

MinuitAmerica/New_York seulement, sourceQ01frozen2017–2024,même contrat quotidien etD20clos. Utiliser EXACTEMENT deux intervalles de la séance courante : H4[18h,22h) et H1[23h,00h), ancrés sur18NYcommeC03. Ils ne se chevauchent pas ; cela n'implique aucune indépendance statistique. Aucun choix du meilleur H1ouH4. Pas deH4enformation22–02, pas de bougie00–00:05, pas de donnée de séance suivante. Les heures sontNYet convertiesUTCavecDST/calendrier ; aucune heureUTCfixe substituée.

Chaque intervalle doit contenir tous les slots actifs5min attendus, uniques, même contrat,OHLCphysiques, `available_at<=publication`. Open=A=open de la première barre attendue ;close=B=close de la dernière barre attendue ; pas la première/dernière ligne disponible d'un intervalle incomplet. Disponibilité=maxavailable_atdescomposantes, donc22h/00hau plus tôt sous notre modèle barend, pas réception live certifiée. Les champs existent dans le parquet privé ; un audit de parité/calendrier/contrat sera obligatoire avant exécution. Aucune qualité finale courante ne sélectionne ces observations ; statut de source partielle reste explicite. Les labelsQ01inconnus échouent au dénominateur et ne fournissent pas deD20.

Jambe propre=open→close de LA bougieclose ; pas une jambe de swingH/L ni une STDV statistique. **0=B,1=A**, `P=B-3.5*(A-B)=B+3.5*(B-A)` ;hausse100→110donne145,baisse110→100donne65. Coefficient unique−3,5hérité de la proposition propre, pas les sept coefficients de John. Son placement0/1 reste inconnu et n'est pas attribué àcette formule. Amplitude=|B−A|enpoints, traçable avec durée4h/1h. Une amplitude<1tick rend le contexte indisponible pour les DEUXméthodes ; pas de seuil de volatilité sélectionné après résultats.

## Alignement et paire fixe, sans sélecteur appris

P : deux projections arrondies au tick0,25(égalité vers le haut). PLACEBO : décalage COMMUN des deux niveaux de sD20/2,puis même arrondi,s=+1si ordinal de date de séance pair,−1sinon. Identités, disponibilité et densité préarrondi identiques. Si source/D20invalide ou un des quatre prix P/placebo nonfini/nonpositif, les DEUXméthodes recopient exactement N14. Aucun prix inventé ni jour retiré.

Confluence si les DEUXprojections ont un span<=40points. Centre=milieu min/max au tick le plus proche(égalité vers le haut), vérifier chaque projection dans centre±20. Une seule zone possible, donc pas de choix du meilleur cluster. Aucun élargissement ni ajout d'autres niveaux.

Si centre>=Hpréfixeconnu : remplacer seulement le niveauHdeN14parcecentre. Sinon si centre<=Lpréfixeconnu : remplacer seulementL. Sinon aucun remplacement. Au cas dégénéréHpréfixe=Lpréfixe=centre, prioritéHfixée. L'autre niveau reste exactement N14. Si pas de centre admissible, copier la paireN14. Si ordreH>=Lrompu ou base manquante, recopier la paireN14et son statutforecast exact ; diagnostic sansforecast ne devient jamais une réussite publiée. Filtrages physiques après translation peuvent changer la participation entreP/placebo : le contraste ne sera pas présenté comme un effet pur avec jours modifiés identiques. Pas de nouvelle abstention ciblée, pas de retouche après00.

## Contraste et règles avant tout résultat

Principal PmoinsPLACEBO ; secondaire PmoinsN14. Rapporter présence de données, amplitudes/durées, span, fréquence de confluence,0/1côté effectivement changé,replis, prix d'ancrage, toutes dates. Les jours de repli participent àtous les taux ; analyses des seuls jours modifiés sont secondaires et non promues comme précisionglobale. Pas d'accumulation de familles de coefficients ou d'union de plusieurs zones.

Mêmes2065dates éligibles ; inconnues/absences échouent. Cible principale HOD/LODGlobexCOMPLETS, joint et margesH/L/union. Séparer captures dont première occurrence est strictement future, somme de côtés futurs et unionfuture,passé/frontière, contacts de niveau/zone. Erreurs signées/absoluesH/L/C/R sur vérités connues avecn. IC appariés descriptifs blocs4semaines2000tiragesseed26011. Une zone fait toujours40points, pas40multiplié parD20.

Sélection2021–2023 sur somme de côtés futurs capturés,tieN14puisPLACEBOpuisP. Pcandidate exploratoire seulement si dépasse les DEUXcontrôles, sans promesse de robustesse.2017–2020descriptif. Geler choix avant agrégation2024déjàréutilisé. Aucun2025/2026, aucune confiance C02recyclée, aucune activation. Un négatif clôt cette règle sans chercher une autre heure, autre amplitude, autre coefficient ou bougieH1gagnante.

## Tests et porte

Avant calcul : exemples145/65 ; paritéH1/H4aux48/12barres sources attendues quand complets, contrat/DST, dernier slot attendu et disponibilité exacte, trou/duplicat/retard, absence de l'open00, source invalide commune et zero-leg, span40vs40,25,ticks,translation,contrainteH/L/repliN14. Poison des barres post00et des target/first/post/finalquality doit laisser la décision inchangée. Audit indépendant des deux bougies et niveaux depuis les données privées. Geler code/API/manifeste avant scores. **Ce document est la seule prochaine hypothèse proposée ; aucun calcul de cette méthode n'est autorisé par le simple fait de l'avoir écrit.**
