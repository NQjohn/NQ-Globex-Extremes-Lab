# N18 — revue uniquement : capture future conditionnée au prix candidat

26novembre2026. **Aucun modèle, aucune proposition de prix réelle, aucun score/oracle ajusté ou calculé dans N18.** N16 clos localement,43évaluations de niveaux réalisées ; N17 en attente de source. Ce document répond à la demande d’examen avant tout nouveau calcul.

## Déduplication : l’idée générale existe déjà

L’apprentissage discriminatif contexte×géométrie de candidat a déjàété testé. Ne pas le présenter comme une invention ou une famille entièrement inexplorée :

| Antécédent | Entrées/cible vérifiées | Différence précise avec l’hypothèse ci-dessous |
|---|---|---|
| Racine EXP018, `docs/MIDNIGHT_COVERAGE_V9_PROTOCOL.md`, `src/models/coverage_score_v9.py` | LightGBM binaire, contexte répété +coordonnées de rectangle +largeur/ATR,32propositions par cap/jour, label joint des deux prix complets ; grille de quantiles àl’inférence | C’est déjàun score discriminatif de candidat, avec interactions. Pas une régression C/logR. Le label n’impose pas première occurrence future ; il score une paire, pas chaque côté |
| Racine EXP020, `docs/MIDNIGHT_PAIRED_GATE_V10_PROTOCOL.md`, `src/models/paired_expert_gate_v10.py` | Classifieurs H/L ou joint sur zones de17experts, poids total1par jour, copies de zones immuables | Score par proposition déjàprésent. Bibliothèque finie d’experts et labels d’inclusion complète, sans événement first-future |
| Racine EXP043, `MIDNIGHT_COVERAGE_POLICY_V35_PROTOCOL.md` |64actions, forêts de politique et gain de décision sur récompense jointe complète | Menu fini/action-par-feuille, pas une fonction binaire prix-candidat avec ce label temporel |
| Racine EXP044/045, `MIDNIGHT_TEMPORAL_COVERAGE_V36_PROTOCOL.md` | CNN et64logits d’inclusion complète, contrôles d’ordre/budget | Pas un apprentissage du premier extrême futur conditionné àun niveau prix générique |
| Local N13 | Représentant modal continu de feuille, splits L2/couverture | Aucun candidat comme variable d’un classifieur ; aucune perte binaire first-future |
| Local N15 | Masque d’extension des scénarios Q01, banque et fits inchangés | Le masque approxime une extension, sans apprentissage supervisé de la vraie première occurrence future |
| Local C02 | Calibration de la seule paire N14 déjàchoisie | Pas d’apprentissage sur différents niveaux candidats ; n’influe pas sur les niveaux |

Le bilan racine015–020 les conserve négatifs et ne promeut aucun modèle. Ses caps50et cohortes1551 ne sont pas les résultats de notre40points/259jours. Aucune duplication **exacte** du label temporel par côté sur une grille propre àchaque publication n’a été identifiée dans ce périmètre. Ce n’est pas une preuve d’absence universelle. La nouveauté retenue est étroite : apprendre l’événement temporel réel dans une famille déjàétudiée, pas ajouter une prétendue nouvelle information de marché.

## Une seule hypothèse réfutable et son témoin

Àminuit, une fonction non additive `s_side(X,prix_candidat,20/D20)` entraînée directement sur une capture **encore future** pourrait mieux choisir les niveaux que la même fonction entraînée sur une capture complète qui récompense aussi le passé.

Pour une séance historique i,côté j et prix c :

`Yfull(i,j,c)=I(|c−extreme_final(i,j)|<=20)` ;

`Yfuture(i,j,c)=Yfull(i,j,c)*I(first_final_bar_start(i,j)>publication_i)`.

Les deux branches proposées ne changent que le label Yfull/Yfuture. Même algorithme/capacité, contexte11Q01, mêmes journées/grilles/poids/initialisations/normalisations/cadence/fallbacks. Deux classifieurs par branche, un par côté ; pas de régression préalable ni banque de résidus pour ces nouvelles sorties. N14 demeure référence figée, sans nouveau fit de sa formule. La comparaison principale future-label moins full-label isole ce changement de cible d’apprentissage ; elle ne prouve pas le gain de «classification contre toute densité» ni un effet du support seul face àEXP018.

Exemple logique sans score de modèle : si Hfinal=Hpréfixe=100, première occurrence antérieure, le candidat100 reçoit Yfull=1,Yfuture=0. Si le Hfinal130se forme strictement après publication,130reçoit1/1. Si sa première bougie commence exactement à00:00, Yfuture=0, même si son prix dépasse le préfixe. Aucun ordre intrabougie ou heure exacte du tick n’est inventé. Les extrêmes restent ceux du **Globex complet**, pas les maxima/minima du seul segment futur.

## Grille et normalisation proposées avant tout fit

- Àchaque publication historique, construire ses propres candidats àpartir de son préfixe et de son D20 effectivement connu. H : Hpréfixe+20k ; L : Lpréfixe−20k, kentier de0àfloor(4D20/20). Ajouter l’extrémité4D20arrondie vers le bas au tick0,25, puis dédupliquer. Aucun prix au-delàde4D20, aucune recherche d’offset/pas/portée après scores. Les niveaux sont en ticks0,25 et les zones restent ±20,40points totaux. Le support est borné et peut manquer des extrêmes : ces jours échouent, sans extension de grille après constat.
- Utiliser le prix effectivement arrondi : entrées géométriques `(c−ancre_i)/D20_i` et `20/D20_i`, enplus des11variables Q01 de SApublication. Ne jamais substituer une tolérance normalisée constante ; ne pas utiliser un D20 réestimé depuis le jour cible. Pas de z-score appris sur les dates futures.
- Une séance fournissant M_icandidats sur un côté donne poids1/M_iàchaque ligne de ce côté : poids total1par jour et par classifieur. Le nombre de propositions n’est pas un effectif indépendant. Pas de suréchantillonnage des positifs, pas de class balancing. Les inférences et IC regroupent les journées, pas les propositions.
- Deux modèles latéraux estiment des scores, pas une loi jointe calibrée. La décision proposée maximise la somme des deux scores sous les bornes du préfixe et H>=L, tie lexicographique H puis L. La somme optimise un nombre de côtés, pas la probabilité d’union ou d’intersection. Les bornes H>=Hpréfixe>=Lpréfixe>=Lrendent l’ordre physique automatique. Aucune fusion des meilleurs côtés àpartir de2024.

Capacité proposée identique dans les deux branches : petit HGBClassifier loss log_loss,80itérations,7feuilles,leaf25,lr.05,L2=10,maxbins64,early_stoppingFalse,seed26026,threads1. Àvérifier contre l’API locale avant futur gel d’exécution, sans autre grille ni substitution guidée par scores. Mensuel,252dernières séances closes certifiables àcontexte disponible,min120. Au moins10journées positives et10journées négatives pour chacun des quatre jeux binaires, sinon repli commun N14 pour les deux branches ; le décompte se fait par journées, pas par lignes candidates. Les minima de feuille restent des contraintes numériques, pas un certificat de journées indépendantes.

Les cibles inconnues sont exclues des fits après clôture, mais échouent globalement. Aucune qualité finale du jour courant n’est un prédicteur ou filtre de publication. Le contrôle et le futur conservent exactement le même pool de jours avant leurs étiquettes ; aucun sous-groupe de gagnants ne le sélectionne. Les scores ne sont pas déclarés probabilités fiables ; C02 ne les calibre pas.

## Faisabilité causale et porte avant exécution

Les archives Q01pré2025 fournissent les11variables,ancre,D20,préfixe,contrat et dates de clôture ; les vérités complètes et premières bougies finales peuvent fabriquer les labels **seulement après clôture**. `c['first']` est interdit comme entrée du classifieur et de la grille, ainsi que target/post/qualitéfinale. Chaque grille historique dépend exclusivement des données disponibles àSApublication, même si l’apprentissage a lieu bien plus tard. Aucun besoin de flux d’options N17 ni de prix2026.

Avant tout futur modèle : figer les règles et code, vérifier l’API, tests de poids par journée/ticks/tolérance variable, poison des vérités courantes et des observations postpublication, journalisation des grilles et fermeture de tous les labels, témoin àpoids/dimension/capacité identiques. Sélection proposée sur2021–2023 en somme de captures réellement futures, tie N14 puis full puis future ;2024déjàréutilisé descriptif seulement. Joint complet, marges, union et premières occurrences/retouches séparés sur toutes les dates. Aucun seuil de confiance, aucun score2026, aucune promesse50 %. **Cette revue n’autorise pas à présenter un fit effectué : aucun n’a été lancé.**
