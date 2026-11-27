# Source ES/NQ réellement synchronisée ; premier contraste négatif

Contrats acquis par le parent via TradingView intégré : NQZ2026 et ESZ2026, pas de continu raccordé. 18 grilles ordinaires complètes du2au25novembre, chacune1380minutes, aucune duplication, OHLCV physiques finies, ticks0,25. Les exports contiennent la minute de début et non received_at ; replay nominal à fin de minute commune, sans délai supplémentaire inventé. Thanksgiving26 et27partiel n'ont pas été scorés.

Le sourcegate est **passé pour un replay nominal**, pas pour une preuve de réception live. SHA ES : ebbced4fc8d659dfa22dbc20c18d5322be0337662c573fd383f9204fd60ca0d1. SHA NQ :307d864d384cbb31e1d9cdf4bcd6a9e65e2b7188c2b69073465a44f9588feb3b. Aucune donnée brute n'a été copiée par cet agent ni incluse dans ses artefacts versionnables.

## Test gelé avant scores

Nouveaux records NQ rejetés entre10:00et12:00NY, prix publié=close courant. B prend le premier candidat par côté ; D exige aussi une non-confirmation ES de même côté. Mêmes préfixes et budget, max unH/unL et deuxtotal, signal±10/zone±20. Aucun fit, aucun balayage d'actif, heure ou seuil. D doit dépasser B en précision, atteindre60%et4captures ponctuelles pour autoriser une poursuite exploratoire. Pas une garantie de4captures/lot.

| Politique | Signaux | Corrects ±10 | Corrects ±20 | Joint toutes séances | Jours sans signal |
|---|---:|---:|---:|---:|---:|
| B NQ seul |3|0|0|0/18|15/18|
| D divergence ES |1|0|0|0/18|17/18|

Quatre semaines, dont une partielle : zéro événement correct par semaine pour les deux politiques. D n'émet que pendant une semaine ; trois sont vides. IC95 Wilson descriptif de la précision D0/1 :[0;79,35]%, donc échantillon très faible. Ni résultat utile, ni preuve d'impossibilité universelle. Gate échoué, branche bornée fermée sans retuning.

Tous les candidats avant cap :3, dont1divergent et2confirmés, aucun à±10ou±20. Ici l'échec ne provient donc pas seulement d'un budget consommé avant un meilleur candidat de CE catalogue. La fenêtre et la géométrie de ce catalogue étaient préannoncées ; aucun élargissement après lecture. L'erreur médiane D est324,5points=1298ticks,116,71bps,0,306unité du range de préfixe connu ;408minutes restent avant clôture. Aucun appel à un ATR ou delta inventé.

## Audit et portée

Trois tests synthétiques PASS : symétrie, vrai prix courant, non-confirmation versus témoin, indisponibilité ES commune, poison de suite et cap2. Audit indépendant vectorisé à partir des fichiers sources :18jours,3candidats,4publications B/D, identité des premiers signaux/prix/hashes/captures retrouvée. Le résumé partage sa fonction avec le calcul ; pas de certification fournisseur/received_at. Les journaux individuels sont sous data/databento/parallel_20261127/source_cross_asset, ignoré par Git.

## Correction de provenance utile

Les continus locaux PKiller ont bien une intersection minute avec le NQ historique : ES36151timestamps, YM38031, RTY37892 ; pas de novembre et pas d'identité de contrat/ajustement certifiée dans leurs colonnes. Une source2025+ n'est pas exclue par principe sous la nouvelle mission, mais une origine continue non certifiée ne doit pas être fusionnée avec l'outright.

Les es_1m/es_5m.parquet de lod_hod_final stockent NY naïf, comme prouvé par data/build_dataset.py qui convertit UTC→America/New_York puis retire le fuseau. L'ancien inventaire les supposait UTC uniquement pour inventaire ; lire ces timestamps directement comme UTC crée un décalage. Aucun ancien fichier ou score n'a été corrigé silencieusement.

Les sources communes sont maintenant exploitables pour une hypothèse différente, mais cette première règle de divergence ne fournit pas de signal exploitable. Pas de variation des heures/seuils ni nouveau modèle lancé. Aucun git add, commit ou push par cet agent ; le parent coordonne la sauvegarde.
