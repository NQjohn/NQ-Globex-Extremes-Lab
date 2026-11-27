# Recherches NQ importées depuis le mauvais checkout

John a confirmé le 27 novembre que la destination est **NQjohn/NQ-Globex-Extremes-Lab**, et non Kestrel. Les 26 commits d'avance de la branche Kestrel n'ont pas été poussés par cette migration. Leur source HEAD est `5bfd54107004186561a4dbd90aeff1a522179f15` ; le détail de leurs SHA et des fichiers est dans `research/migrations/nq_20261127/inventory.json`. Les brouillons S02 et l'audit source novembre étaient non commités : le manifeste le distingue, aucune antériorité de gel ou d'exécution n'est inventée.

**Historique distant à distinguer :** des recherches plus anciennes étaient déjà publiées sur Kestrel. La référence distante enregistrée contient notamment `152040a`, « preserve N14 marginal candidate ». Il serait faux de dire que toute la recherche n'avait jamais été publiée sur Kestrel. Les 26 commits récents sont l'avance locale constatée ; cette migration ne supprime ni ne réécrit l'ancien historique.

## Contenu et exclusions

601 fichiers proposés/copíés, dont 218 modules Python : NQ N01–N18, C01–C05, I01–I09, S01 et brouillons S02, tests, protocoles, calendriers publics et agrégats. Le nom `research/kestrel` est conservé uniquement pour la compatibilité des imports et de provenance ; le dépôt et toutes les nouvelles sorties sont Globex. Deux dépendances optionnelles GC/R2 sont exclues : les branches Gold anciennes de l'utilitaire partagé ne font pas partie de cette migration NQ. Les tests NQ démontrent les chemins effectivement couverts, pas ces branches optionnelles.

Aucun Pine d'indicateur, secret, source propriétaire, PDF original/extrait, screenshot, cache sous licence ou journal individuel privé n'est copié. Les anciens REPRISE/PROJECT_STATE complets Kestrel sont exclus pour ne pas importer l'état de l'indicateur. Les sept alertes du scan de clés numériques ont été relues : cas synthétiques, bornes de probabilités, statistiques de strates ou écarts OHLCV de parité ; ce ne sont pas des bougies marché brutes.

La copie a été vérifiée byte pour byte. Les neuf fichiers historiques CRLF restent tels quels avec attributs Git explicites : aucune modification des hashes gelés pour masquer une conversion de checkout. Le premier diff-check a aussi signalé une ligne vide finale dans nq_n14_2026_cases.py et nq_q01_cases.py : conservation explicite de ces deux artefacts gelés, avec exception de contrôle blank-at-eof LIMITÉE à ces deux chemins, pas réécriture du code historique. Les autres contrôles restent actifs. Les manifestes de gel historiques gardent leurs chemins absolus originaux ; ils prouvent la provenance du calcul d'origine, **pas automatiquement un nouveau replay du code migré**.

## Exécution depuis le laboratoire

Les utilitaires résolvent désormais leur ROOT depuis ce checkout. Aucun lien inscriptible vers les données Kestrel. Les données privées anciennes restent à leur emplacement d'origine, en lecture seule ; les nouvelles données/résultats privés seront sous `data/databento/` de Globex (ignoré par Git). `legacy_private_inputs.json` documente cette séparation.

Le brouillon S02, jamais gelé/évalué avant migration, reçoit un adaptateur explicite de chemin d'entrée : `NQ_S02_SOURCE_CSV` peut désigner le CSV NQZ2026 autorisé, avec valeur par défaut vers l'ancien artefact privé. Ses sorties OUT/PRIVATE sont dans Globex. Ce changement de routage sera lié par son PREMIER gel à venir ; aucun manifeste ancien n'est réécrit. Les anciens scripts de clôture/acquisition ne sont pas des commandes de reprise à lancer sans leur contexte.

Replay archivé autorisé :

```powershell
rtk proxy python -m scripts.replay_imported_nq_readonly audit_nq_s01
```

L'adaptateur interdit les écritures dans tout le checkout source, mappe les seuls artefacts privés existants en lecture, et redirige le rapport vers un nouveau dossier de migration. S01 rejoué depuis Globex retrouve 155séances,366candidats et172signaux G/V. Les 171tests importés et8subtests passent. Ces contrôles ne sont pas un gain prédictif ; les négatifs et leurs limites restent inchangés.

## État du dépôt cible préservé

Base d'import : `734d180`, depuis une branche `codex/import-nq-research-20261127`. Le correctif CI `requests>=2.31` publié sous `9c0f4ded825e155263ead2944fbec854f1f01b5a` est déjà ancêtre de cette base : aucune réapplication/cherry-pick nécessaire. Les modifications préexistantes Fed v54 et fichiers v57/protocole de reprise ne sont ni écrasées ni ajoutées au commit de migration. Le registre prédictif racine n'est pas gonflé par les contrôles répétés de cette branche ; résultats importés séparés.

État scientifique au transfert : S01 clos négatif (V2/32corrects±10), S02 protocole/noyau/driver en brouillon et3testsPASS, **aucun score S02**. Accès nouveau NQZ2026 novembre OHLCV avec18grilles ordinaires complètes ; Thanksgiving/27partiel non certifiés. Footprint par mouvement de prix, tick mode actuellement bloqué par passage Premium→Ultimate, aucun achat. Mission courante : quelques HOD/LOD fiables par semaine, abstention, max2 total/un côté, signal20total et zone40total ; les anciennes cibles quotidiennes et horaires ne sont plus imposés. Aucun trade/activation.

Toute poursuite se fait dans ce laboratoire. La publication demandée vise uniquement son remote Globex ; un refus automatique éventuel doit être rapporté sans route alternative.
