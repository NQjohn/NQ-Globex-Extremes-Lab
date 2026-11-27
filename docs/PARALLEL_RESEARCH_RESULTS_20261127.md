# Trois recherches parallèles — bilan du 27 novembre 2026

## Résultat pratique

**Aucun signal suffisamment fiable pour être utilisé n'a été démontré par ce lot.** Trois sous-agents ont exécuté trois contrastes distincts, soit six politiques avec leurs témoins. Le parent a coordonné les sources, relu le code et contrôlé les résultats. Les comparaisons ne sont ni indépendantes entre elles, ni des preuves confirmatoires nouvelles.

Tous les travaux et nouveaux artefacts sont dans `D:/Projets/nq_globex_extreme_lab`. L'autorisation directe de John permet leur publication vers `NQjohn/NQ-Globex-Extremes-Lab` uniquement. Kestrel reste une source privée historique lue sans modification ; aucun nouveau commit ou push vers ce dépôt.

Le cadrage est celui de la reprise du 27 novembre : quelques vrais HOD/LOD par semaine, abstention permise, deux signaux maximum par Globex, au plus un par côté. Signal ponctuel évalué à **±10 points**, zone séparée à **±20 points**. Les prix sont les clôtures réellement disponibles à l'émission, jamais une ancienne mèche réattribuée à cette heure. Aucun ordre, aucune activation.

## Résultats gelés

| Hypothèse / témoin | Période et séances | Signaux | Corrects ±10 | Corrects ±20 | Corrects ±10 strictement anticipés |
|---|---|---:|---:|---:|---:|
| Rejet NQ seul, B | 2–25 novembre 2026, 18 | 3 | 0 | 0 | 0 |
| Rejet avec divergence ES, D | mêmes 18 séances | 1 | 0 | 0 | 0 |
| Excursion restante, temps seul T | 2 janvier–6 août 2026, 155 | 0 | 0 | 0 | 0 |
| Excursion restante, normalisation par volatilité V | mêmes 155 séances | 0 | 0 | 0 | 0 |
| Classifieur TIME | 2021–2023, 775 | 357 | 32 (8,96 %) | 56 | 6 |
| Classifieur PATH | mêmes 775 séances | 154 | 8 (5,19 %) | 17 | 1 |

Le joint global est nul pour les six politiques, absences et cibles inconnues conservées en échec. Les pourcentages conditionnels ci-dessus sont des corrects/signaux, pas des captures par séance. TIME capture au moins un côté dans 32/775 séances, PATH dans 8/775. La frontière `première minute de l'extrême = émission` est distincte d'une anticipation certaine à la résolution minute.

PATH fournit 0,051 capture ponctuelle par semaine sur les **156 semaines** admissibles, contre 0,205 pour TIME ; on reste très loin de quelques captures fiables par semaine. PATH a 630/775 journées sans signal et 83/156 semaines sans signal ; TIME 453/775 et 73/156. Précision PATH : IC descriptif Wilson 95 % [2,66 ; 9,92] %, TIME [6,42 ; 12,38] %. Écart de précision PATH−TIME : −3,77 points de pourcentage, IC par rééchantillonnage des semaines [−7,74 ; +0,58]. Aucun gain démontré.

## Ce qui a réellement été appris

**Intermarché.** NQZ2026 et ESZ2026 ont désormais 18 grilles minute communes complètes, chacune avec 1 380 minutes. Le filtre ES ajoute une information distincte, mais sa première règle figée n'a produit aucune capture. Les trois candidats avant budget échouent aussi à ±20 : il ne suffit pas ici de mieux choisir parmi eux. Thanksgiving et la séance partielle du 27 ont été exclus du périmètre avant scores, pas retirés après échec. L'export est un contrat outright, pas un continu ajusté. La réception historique réelle n'est pas certifiée.

**Loi de l'excursion restante.** Toutes les 22 256 requêtes ont 60 donneurs clos. Les maxima sont T=0,50 et V=0,70 : aucun ne franchit le seuil 0,80 préannoncé. Ce n'est ni un compteur cassé ni une absence de calcul. Sur 693 groupes ayant vrais et faux candidats à même minute NY et même côté, l'écart moyen vrai−faux vaut −0,00253 pour V. Ce résumé d'heure et de volatilité ne distingue pas les bons niveaux de manière utile dans ce lot. Ces fréquences empiriques ne sont pas des probabilités live calibrées. Aucun seuil abaissé après résultat.

**Sélection par trajet.** Sur les mêmes candidats, dimensions, poids par journée et procédures mensuelles, le contexte PATH n'améliore pas le témoin horaire. Le percentile 99 historique est une règle de rareté, jamais une confiance de 99 %. Les modèles restent capables d'émettre trop tôt : délai médian jusqu'à la clôture de 1 308 minutes pour PATH. Erreur absolue médiane 88,5 points sur 149 signaux à cible connue ; les cinq autres restent des échecs de capture, sans erreur inventée. Sur ses huit captures, une seule est strictement anticipée, six sont tardives et une a une horloge non certifiable. En 2022, les deux méthodes n'émettent rien sur les 258 séances, malgré des modèles et seuils disponibles : il ne s'agit pas d'un échauffement manquant. Le passage vers un test 2026 n'a pas été autorisé par le critère préenregistré et n'a donc pas été exécuté.

## Données et vérification

Les années 2021–2023 et 2026 sont du développement réutilisé. Novembre est une nouvelle acquisition exploratoire, pas une collecte prospective et pas un test indépendant certifié. Les normalisations et donneurs sont exclusivement clos avant l'émission ; aucune cible finale courante ne décide de l'émission.

Le parent a exécuté **12 tests synthétiques : PASS**. Audit source intermarché : 18 journées, 3 candidats et 4 publications retrouvés depuis les sources. Le parent a aussi recompté séparément leurs erreurs à partir du CSV NQ et vérifié prix courant et budget. Audit excursion : toutes les causalités des requêtes, 163 reconstructions source systématiquement espacées, zéro émission ; revue croisée sans anomalie bloquante. Audit sélection : 192 pools/seuils mensuels et premiers franchissements retrouvés depuis les scores préquentiels, sans prétendre à un refit HGB indépendant ni à une certification fournisseur. Les détails et limites sont dans chaque dossier.

Les CSV de prix, ledgers privés, matrices de features et scores individuels restent hors Git. Les empreintes des sources et les agrégats sont versionnés. Les attributs Git préservent les octets des gels entre Windows et Linux.

## Décision

Les trois critères de poursuite échouent. Aucune politique n'est promue et aucun seuil, horaire, coefficient ou largeur n'est ajusté pour transformer ces résultats. Les échecs ne prouvent pas une impossibilité universelle ; ils ferment ces trois expériences précises.

La source NQ/ES commune est une base utilisable, **pas encore un indicateur utilisable**. Une prochaine recherche doit isoler une information ou un mécanisme différent avec son témoin ; le simple ajout d'indicateurs, la baisse d'un seuil ou le choix des journées gagnantes ne serait pas un résultat. Un vrai footprint agresseur reste absent des données vérifiées : l'estimation up/down de TradingView ne le remplace pas. Aucun achat ou abonnement n'est nécessaire à la sauvegarde de ce lot.

### Dossiers reproductibles

- `research/parallel_20261127/source_cross_asset/` : source, règle NQ/ES, gel, résultats et revue croisée.
- `research/parallel_20261127/extreme_false_turn/` : loi de risque restant, contrôles, audit et clôture.
- `research/parallel_20261127/selective_detection/` : TIME/PATH, gel, build, modèles préquentiels et audit.

Les trois protocoles sont dans `docs/PARALLEL_*_20261127.md`. Aucun nouveau travail dans Kestrel ; aucune activation production.
