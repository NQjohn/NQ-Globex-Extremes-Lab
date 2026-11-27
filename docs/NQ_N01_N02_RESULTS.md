# Lot N01/N02 — NQ fixe18h et00h, objectif50%conjoint

26 novembre2026. **Cible50%non atteinte ; recherche non terminée.** NQ uniquement, pas de Kestrel, pas de GC ni de reconnaissance tardive, pas d’activation. Deux niveaux diagnostiques immuables par horaire, tolérance absolue20points par extrême, largeur expérimentale40par zone sur tick0,25. Aucun cap de production modifié.

## Protocole et statut des données

Consigne humaine vérifiée dans le chat pilote : comparer18hNY et00hNY comme deux protocoles indépendants, sans meilleur horaire par jour. L’abstention ou prévision manquante reste un échec dans le taux global. Les niveaux/statuts sont des sorties de recherche reconstruites, pas des publications live.

Prix réels Databento : 873000barres5m isolées2017–2024, SHA256`02a7109680991c9d3a76acf4b69b9077474511d3eacd19592ccb632d5ba10353`. Période`2017-01-02 23:00:00+00:00` à`2024-12-30 09:30:00+00:00`. Calendrier NQ versionné : 2065séances, 1977cibles connues, 70exceptions encore non certifiées, 19séances avec grille incomplète (dont chevauchements avec exceptions), 69séances avec imprimés additionnels conservés. Pas d’imputation ou retrait des séances difficiles. Les absences ne prouvent pas une panne fournisseur.

Calendrier : segments prévus, DST, pause16h15–16h30avant28juin2021 puis suppression. Les exceptions non certifiées restent au dénominateur en échec et ne servent pas de labels. Le30décembre2024est partiel et le31sans données dans l’extraction protégée ; les deux dates restent éligibles. Cela explique259séances2024 plutôt qu’un dénominateur arrêté au dernier prix disponible.

Contrats : 37échéances/identités distinctes, 32changements du contrat sélectionné, 0retour vers une échéance antérieure. Choix sur volume de la dernière fenêtre terminée ; ancre du même contrat, sans TR à travers un gap. available_at=bar_end sur toutes les barres, conversion temporelle explicite ns pour calendrier/prix/disponibilité.

À18h, dernière clôture connue du contrat, typiquement17h ; jamais open/high/low/close achevé de18h. À00h, préfixe clôturé de18h à00h seulement. Les âges de l’ancre, y compris week-ends et données partielles, sont enregistrés. À18h trois cas de source17h55closant18h existent : données déjà disponibles selon le fichier, pas la bougie18h achevée. Leur caractère hors horaires habituels doit être résolu avant une certification live. Pas de normalisation sur tout le dataset.

Apprentissage initial2017–2020, validation walk-forward2021–2023, contrôle2024après gel des choix. Tout2017–2024est du développement déjà consulté, pas un test neuf. Les labels du jour ne sont ajoutés qu’après toutes ses prévisions. D=médiane20ranges clos, pool252labels, voisins75, sept caractéristiques connues.

## État du test final

Aucun row group prix du brut NQ.parquet décodé dans cet audit. Métadonnées seules : 1317groupes entièrement avant2025, 1groupe chevauchant la frontière et 223groupes démarrant2025+. Le brut s’arrête à`2026-08-06 23:59:58+00:00`. Le groupe frontière n’est pas réintégré dans les prix du lot.

Les fixtures Kestrel préexistantes ont déjà exposé du NQ en novembre2026, hors de la période de ce brut qui se termine en août2026. Cela ne démontre pas que le holdout désigné janvier2025–août2026a été consommé ; cela interdit de certifier aveuglément « tout2025+jamais vu ». Un inventaire des accès antérieurs et du périmètre exact est requis avant tout usage. Le test désigné reste fermé et aucun modèle de ce lot n’en justifie la consommation.

## Résultats2024 — toutes les259séances

Joint prix = les deux extrêmes finaux dans±20. Joint anticipé = même capture ET premières bougies des deux extrêmes strictement postpublication. Une bougie à l’heure frontière reste ambiguë, jamais ordonnée favorablement. « Segment futur » évalue les mêmes deux niveaux sur les seuls extrêmes postpublication, sans les confondre avec les HOD/LOD complets. Les contacts futurs OHLC5m ne prouvent ni l’extrême final ni un print exact au tick.

|Heure NY|Variante|Retenue en validation de sa famille|Joint prix|Joint anticipé, IC95%descriptif|H marginal|L marginal|Prévisions/séances|Joint segment futur|Contacts futurs niveau H/L|Contacts zone H/L|
|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
|18:00|median|non|9/259=3.47%|9/259=3.47%, [1.54;5.66]%|33/259=12.74%|38/259=14.67%|259/259|9/259|121/130|142/147|
|18:00|joint_global|non|8/259=3.09%|8/259=3.09%, [1.14;5.38]%|52/259=20.08%|29/259=11.20%|259/259|8/259|170/130|195/149|
|18:00|joint_context|non|2/259=0.77%|2/259=0.77%, [0.00;1.92]%|37/259=14.29%|31/259=11.97%|259/259|2/259|143/144|164/163|
|18:00|joint_kernel|oui|2/259=0.77%|2/259=0.77%, [0.00;1.92]%|33/259=12.74%|35/259=13.51%|259/259|2/259|125/155|145/174|
|18:00|kde_global|oui|10/259=3.86%|10/259=3.86%, [1.57;6.18]%|46/259=17.76%|33/259=12.74%|259/259|10/259|144/134|167/149|
|18:00|kde_context|non|5/259=1.93%|5/259=1.93%, [0.40;3.46]%|36/259=13.90%|34/259=13.13%|259/259|5/259|127/139|152/155|
|00:00|median|non|7/259=2.70%|6/259=2.32%, [0.75;4.31]%|43/259=16.60%|51/259=19.69%|258/259|6/259|115/133|141/158|
|00:00|joint_global|non|5/259=1.93%|4/259=1.54%, [0.00;3.42]%|51/259=19.69%|66/259=25.48%|258/259|5/259|120/149|138/170|
|00:00|joint_context|non|3/259=1.16%|1/259=0.39%, [0.00;1.16]%|49/259=18.92%|63/259=24.32%|258/259|2/259|130/137|152/156|
|00:00|joint_kernel|oui|4/259=1.54%|3/259=1.16%, [0.00;2.32]%|45/259=17.37%|66/259=25.48%|258/259|4/259|119/144|141/161|
|00:00|kde_global|non|8/259=3.09%|6/259=2.32%, [0.38;4.60]%|74/259=28.57%|77/259=29.73%|258/259|6/259|160/176|187/194|
|00:00|kde_context|oui|5/259=1.93%|4/259=1.54%, [0.38;3.11]%|75/259=28.96%|82/259=31.66%|258/259|4/259|175/181|203/201|

Les contacts de zones et les captures marginales ne sont jamais additionnés pour fabriquer un taux conjoint. Àminuit une capture de prix dont l’extrême est déjà formé n’entre pas dans le joint anticipé. Les tables JSON donnent aussi fréquence de prévision, précision conditionnelle, erreurs, effectifs et toutes les métriques de validation.

## Écart à50%et sélection

La baseline18h donne9/259=3,47%conjoints anticipés. Le maximum descriptif de ce contrôle est10/259=3,86%pour kde_global18h, aussi retenu en validation N02. Le gain n’est que1séance par rapport à la baseline ; aucun avantage stable ni proximité de50%n’est établi. Il reste46,14points de pourcentage avant la cible. Les12cibles inconnues comptent en échec ; même les créditer toutes par diagnostic ne porterait ce modèle qu’à22/259=8,49%, sans modifier les critères officiels.

N01 avait choisi joint_kernel aux deux horaires sur validation ; il tombe à2/259à18h et3/259à00h dans le contrôle. N02 choisit kde_global18h et kde_context00h ; le dernier obtient4/259=1,54%strictement anticipés. Il est interdit de lui substituer kde_global00h après lecture de son6/259. Tous les choix et échecs sont conservés.

Sur2024, seules167/259séances ont les deux premières occurrences strictement après minuit (12cibles inconnues séparées). C’est un diagnostic de disponibilité temporelle, pas une prévision. Les variables actuelles ne résolvent pas non plus le placement des prix quand les extrêmes sont encore futurs. À18h220/259ont leurs deux premières bougies strictement ultérieures, avec27séances à au moins une bougie frontière ; cette règle est conservatrice pour les premières5minutes.

## Familles, négatifs et compte des tentatives

N01 : baseline marginale, maximum exact du rectangle joint, voisins uniformes et voisins pondérés. L’optimiseur exact est validé contre recherche brute ; il n’est pas limité à un couple observé. Son maximum d’entraînement ne constitue pas une probabilité hors échantillon. L’ajout de contexte/pondération ne tient pas son petit avantage de validation.

N02 : deux distributions conjointes lissées, globales et conditionnelles. Les composantes conservent les couples H/L, sans produit des marginales mélangées ; les masses ponctuelles sur les extrêmes déjà vus sont intégrées explicitement. Lissage fixé Scott2D, quatre départs maximum, pas de recherche de bandwidth après scores. Aucun gain démontré proche de la cible.

Compte : **12comparaisons primaires préannoncées**, huitN01 et quatreN02. Le premier calcul technique invalide n’est pas compté comme essai de marché : sa conversion ISOenmicrosecondes divisée comme des ns plaçait le calendrier en1970. Il est archivé avec diagnostic et test. Preuve2018-12-11/contrat16041 :273slots attendus et273observés après correction, zéro trou imputé.

Lissage N02 : masse de couples impossibles Hfutur<Lfutur médiane0,76%global et1,05%conditionnel, maxima3,04%et5,05%. Ces masses ne sont pas supprimées ou renormalisées a posteriori. Aucun forecast n’a tous ses départs d’optimisation en échec, mais24départs globaux et27conditionnels n’ont pas déclaré convergence sur13849chacun. Les initialisations admissibles restent candidates selon protocole ; optimum numérique non global garanti.

## Limites et prochaine expérience recommandée

Données5m, exceptions historiques incomplètement certifiées, événements de frontière, barres hors horaires habituels et disponibilité basée sur bar_end (pas journal de réception live) empêchent une conclusion confirmatoire. IC descriptifs par blocs4semaines,2000réplications,graine26011 ; pas de correction universelle des nombreuses variantes et périodes déjà explorées. Une prévision dite de recherche ne vaut pas statut exploitable validé en production.

Prochaine famille N03 recommandée : prédire le centre et le logarithme de l’amplitude positive du segment futur avec une régression régularisée simple sur les seules variables connues ; conserver des résidus H/L appariés évalués en leave-one-out plutôt que chercher de petits amas de voisins. Cela teste une relation contextuelle plus stable et un support physiquement cohérent. Fixer un seul niveau de régularisation et ses ablations avant les scores, sans grille exhaustive ni réutilisation du test final. Consulter aussi le registre du laboratoire parallèle avant de répéter ses familles déjà essayées.

Le travail suivant doit continuer NQ18h/00h, sans retour à GC ou reconnaissance08h. Le protocole, l’indicateur expérimental et son statut exploitable restent à construire au fil des preuves ; aucune formule garantie ni50%acquis n’est annoncé.

## Reprise reproductible

Lire NQ_N01_PROTOCOL.md et NQ_N02_PROTOCOL.md. Tests : `python -X utf8 -B -m unittest research.kestrel.test_nq_n01 research.kestrel.test_nq_n02`. Chaque module nq_n01/nq_n02 suit prepare, select, gel/commit, evaluate. Les dossiers sont distincts et les sorties refusent l’écrasement. Les workers de substitution tournent dans des processus isolés, jamais des threads partageant un module. Les journaux et niveaux restent privés sous data/databento.

Le rapport est généré par `python -X utf8 -B -m research.kestrel.report_nq_n01_n02`, qui vérifie les comptes sur les journaux, les horloges, les ticks, les SHA de gel et la distinction entre joint prix, joint anticipé et contacts. Intégrité historique Kestrel conservée ; son banc indépendant exact garde ses5écarts connus et ne mesure aucune performance NQ de ce lot.
