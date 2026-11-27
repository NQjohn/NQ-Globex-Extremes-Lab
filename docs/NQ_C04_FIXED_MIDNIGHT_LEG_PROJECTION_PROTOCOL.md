# C04 — projections propres de jambes, snapshot00 — proposition pour revue

26novembre2026. **Protocole seulement : aucun moteur, score, fit ou comptage de cette proposition exécuté.** Deux sorties prévues àminuit seulement ;43évaluations locales de niveaux déjàexécutées,45si et seulement si ces deux sorties sont effectivement évaluées. N18 reste sauvegardé sans fit réel. Ce document ne modifie ni C03 ni N14.

## Hypothèse et antécédents

Hypothèse réfutable : deux projections de jambes différentes, toutes confirmées avant minuit, peuvent localiser une extension future mieux qu'un déplacement déterministe du même catalogue. C03 montre une association rétrospective sweep/reclaim–extrême, pas une prévision fixe ; aucune confluence ultérieure au snapshot ne sera utilisée ici. Le coefficient−3,5 et les trois dernières jambes étaient proposés avant les résultatsC03 dans l'addendum. Leur efficacité n'est pas présumée.

Racine v8 `deviation_features` projette le plus grand déplacement clos60min avec multiples2/2,5/4 ; N11 teste un support fini d'anciens repères clos1/5/20séances, fermé sous son oracle. Ici : pivots locaux confirmés, alignement de plusieurs jambes, et une décision fixe unique à00. Ce sont des différences locales, pas une nouveauté universelle. Pas de donnée Kestrel ni d'indicateur supplémentaire.

## Formule propre, distincte de la STDV de John

Jambe chronologique A→B, **0=B,1=A**, `P(k)=B+k*(A-B)`, **k=−3.5uniquement**. Hausse100→110 :145 ; baisse110→100 :65. Il s'agit d'une projection d'amplitude, pas d'un écart-type statistique. Les sept coefficients de John restent en attente de clarification0/1 ; ils ne sont ni testés ni attribués àcette convention. Aucun balayage de coefficient/offset/fenêtre.

## Données admissibles et jambes

Même calendrier, contrat quotidienQ01, disponibilitéOHLCV5min, cibles complètes, quarantaine rétrospectiveQ01 etD20 médiane des20ranges clos connus. Source2017–2024 seulement ; aucun2025/2026. Snapshot à00:00America/New_York ; seulement le préfixe de la séance courante depuis son ouverture18h, même contrat, barres `available_at<=publication`, début de barre strictement antérieur àpublication. Le00open futur n'est pas une ancre connue. Le dernier close admissible est l'ancre du contrôle. Source absente/dupliquée/nonphysique : rupture ou snapshot indisponible explicite, aucune interpolation.

Pivot5min strict sur deux barres avant/deux après contiguës : high supérieur aux quatre highs, ou low inférieur aux quatre lows. Confirmation seulement àla disponibilité de la deuxième barre après. Égalités : pas de pivot. Si une bougie est sommet ETcreux strict, aucun endpoint retenu. Rupture de grille/contrat réinitialise la chaîne et les jambes actives ; pas de raccord au travers d'une pause ou d'un trou. Recalculer séquentiellement jusqu'à00sans lire le futur.

Connecter pivots confirmés successifs opposés. Un pivot de même type remplace le dernier endpoint en attente par le plus récent ; les jambes déjàterminées restent immuables. Quand le type change, former une nouvelle jambe entre l'endpoint en attente et le nouveau pivot puis mettre ce dernier en attente. Conserver au maximum les trois dernières jambes terminées du segment contigu courant. Chaque jambe a deux dates/prix, confirmation etsourcecontract traçables. Aucun choix selon sa longueur, sa proximité du vrai extrême ou la qualité finale courante.

## Deux décisions àcatalogue commun

P : projections réelles arrondies au tick0,25, égalité vers le haut. PLACEBO : décaler ensemble ces projections de `s*D20/2`, s=+1si ordinal de la date de séance pair,−1sinon, puis arrondir pareil. Même nombre de jambes, même confirmation, mêmes espacements avant arrondi ; ce placebo conserve beaucoup d'information et ne constitue pas un test de permutation. D20 absent/nonpositif : repli communN14, pas de zéro inventé. Prix nonpositifs : catalogue invalide et repli commun. On rapportera séparément les différences de participation dues aux contraintes physiques.

À00uniquement, pour chaque catalogue, trier les au plus trois niveaux. Énumérer tous sous-ensembles d'au moins deux jambes distinctes dont span<=40points, éliminer ceux strictement inclus dans un autre ensemble admissible. Centre=milieu min/max au tick le plus proche, égalité vers le haut ; vérifier tous niveaux dans centre±20sinon cluster nonadmissible. Dédupliquer centres égaux en gardant provenance des ensembles. Pas de chaînage dépassant40points. Ce sont des calculs sur au plus trois points, pas un oracle recherché autour de la cible.

H admissible si centre>=Hdupréfixe ;L admissible si centre<=Ldupréfixe. Aucun déplacement/clamp du centre pour le rendre admissible. Pour chaque côté choisir d'abord le cluster avec le plus de jambes distinctes, puis le plus petit span, puis le plus récent minimum des dates de confirmation de ses jambes, puis le plus petit centre, puis liste lexicographique des identifiants de jambes. Aucune vérité finale utilisée. Pas de distinction après coup entre le cluster qui gagne et les autres.

Sans cluster admissible d'un côté : garder exactement le niveauN14figé de ce côté. Si le niveauN14 de repli manque, publication du jour incomplète : échec global, les éventuels niveaux diagnostiques restent tracés. Si les deux niveaux choisis se croisent, repli des DEUX côtés sur la paireN14 ; aucune correction de prix. Conserver le statutforecastQ01/N14 : pas de publication active inventée pendant son échauffement. Une paire fixe par date, immuable après00 ; zones±20points, tick0,25. Le repli peut contribuer aux métriques : ses résultats doivent être distingués des jours réellement modifiés.

## Comparateurs et critères préannoncés

ContrôleN14 exact ; contraste principal PmoinsPLACEBO, secondaire PmoinsN14. Ces deux décisions partagent le catalogue initial et les règles mais les contraintes peuvent changer leur participation ; aucun effet de seul coefficient ou de seule information ne sera revendiqué. Rapporter taux de repli, jours un/deux côtés modifiés, support effectif, distances et nombre de clusters, sans conditionner le taux global sur les jours faciles.

Toutes2065dates restent au dénominateur : inconnues, abstentions et absences échouent. Capture complèteH/L, joint, union ; capture de chaque côté dont première occurrence finale est strictement aprèspublication, somme future(0..2côtés/jour), unionfuture ; événements en bougiefrontière séparés. Contacts futurs ne remplacent pas la capture. Erreurs absolues/signées sur cibles connues avec effectifs. IC appariés descriptifs blocs4semaines,2000tiragesseed26011 ; aucune nouvelle taille de zone.

Lecture2017–2020 descriptive ; décision2021–2023 sur moyenne des côtés futurs capturés, ordre de préférence en cas d'égalitéN14 puisPLACEBO puisP. P ne devient candidate exploratoire que si elle dépasse les DEUX contrôles sur cette cohorte ; sinon fermer cette règle sans grille. Geler la décision avant agrégation2024 déjàréutilisé. Tout progrès reste exploratoire,2026consommé antérieurement interdit de retest dans ce lot. Pas de confiance calibrée, de50%joint proclamé ni d'activationproduction.

## Tests et porte suivante

Clarification avant gel/code et tout score : si P OU PLACEBO contient un prix nonfini/nonpositif, les DEUX méthodes recopient N14 pour cette date (repli commun). Le même repli commun s'applique au D20invalide. Une fois les deux catalogues valides, les filtrages physiques H/L peuvent conduire àdes participations différentes comme annoncé. Les identifiants de jambes sont leurs dates de pivots, indépendants de la cible.

Avant exécution : exemples145/65 ; confirmations2/2,ties,doublepivot,gap/roll ; poison de toutes barres après00et des labels finaux ; invariance d'une projection déjàcréée ; disponibilité/contrat de chaque source ; énumération clusters contre sous-ensembles exhaustifs ; tick/span, ordre ettie-break ; repli exactN14 et absence au dénominateur. Puis gel code/source/protocole/manifeste avant calcul. **Le présent livrable attend revue ; aucun score nouveau n'est lancé.** Les résultatsC03 ne déterminent pas les seuils de cette proposition.
