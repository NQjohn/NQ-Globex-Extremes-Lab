# Incident : mails GitHub « all jobs have failed »

Demande directe de John : arrêter les erreurs reçues en boucle. Inventaire Actions des 35 dépôts accessibles : les cinq dernières exécutions du workflow `invariants` de `NQjohn/NQ-Globex-Extremes-Lab` échouaient à chaque push. Kestrel n'avait aucune exécution Actions. Aucune désactivation de notification, workflow ou test.

Exécution analysée : 45894766558, commit `053ae4c1f79204b1af7e6477cd1e8f02ee36c183`. Installation réussie puis dix erreurs de collecte pytest : `ModuleNotFoundError: No module named 'requests'`. Deux modules de collecte source importent requests, sans déclaration dans l'extra research utilisé par la CI.

Correction ciblée via le connecteur GitHub sur demande directe de dépannage : ajout de `requests>=2.31` dans l'extra research de pyproject.toml. Aucun autre fichier, résultat privé, modèle ou donnée n'a été publié. Commit distant `9c0f4ded825e155263ead2944fbec854f1f01b5a`, nouvelle exécution 45895550236. Le checkout local du laboratoire racine n'a pas été modifié : il reste au commit précédent, avec ses modifications locales préexistantes ; son prochain push devra intégrer cette correction distante.

La première copie de test produite par git archive sous Windows transformait les LF en CRLF, causant huit échecs de hashes gelés qui ne prouvaient pas des échecs Linux. Copie reconstruite avec `git -c core.autocrlf=false archive` : hash de l'auditeur Phase A identique au hash gelé. Aucun hash attendu ni protocole n'a été changé. Les sorties privées de test sont conservées dans data/databento/github_ci_fix_20261126.

Le statut définitif de la nouvelle exécution et le résultat de la copie LF doivent être consignés après leur fin, pas déduits du seul ajout de dépendance. Cette correction de CI ne constitue aucun gain prédictif. L'interdiction antérieure de pousser les résultats privés Kestrel reste distincte et n'a pas été contournée.

Résultat définitif : exécution GitHub 45895550236 SUCCESS sur commit 9c0f4ded825e155263ead2944fbec854f1f01b5a. Copie locale LF du code exact : 1 926 tests PASS en 167,88 secondes. Cause de la série de mails corrigée, aucune notification désactivée.
