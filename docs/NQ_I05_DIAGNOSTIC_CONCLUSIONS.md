# I05 : conclusion du diagnostic avant2026

I05 et ses seuils restent clos au commit e4a2f91. Le diagnostic lit uniquement les prévisions préquentielles2020–2025 ; aucun nouveau fit et aucune sélection sur2026. Les scores représentent la persistance du prix final dans±20, pas une garantie de première occurrence future.

Sur2021–23, mêmes candidats connus/calibratables avec poids total1 par jour/côté :

| Côté | Jours communs | Brier raw / calibré / fréquence passée | Logloss raw / calibré / fréquence passée |
|---|---:|---|---|
| HOD |728|0,18688 /0,19018 /0,19414|0,55970 /0,56743 /0,57703|
| LOD |722|0,19007 /0,19190 /0,19340|0,56755 /0,57195 /0,57572|

Le brut bat légèrement la calibration et la fréquence sur ces scores, sans établir une capacité de publication à deux signaux. Les probabilités calibrées sont comprimées ; cela ne prouve pas qu'elles devraient dépasser0,50. La cible50 %joint et un seuil de probabilité0,50 sont deux objets distincts.

Le complément **postérieur** au premier diagnostic mesure le classement à l'intérieur des journées :

| Cohorte/côté | Jours à2classes | Constants exclus | Inconnus/indisponibles | AUC brute ET calibrée moyenne |
|---|---:|---:|---:|---:|
|2021–23 H|560|168|47|0,64736|
|2021–23 L|556|166|53|0,53003|
|2024 H|182|64|13|0,69540|
|2024 L|173|73|13|0,59500|
|2025 H|181|62|16|0,64618|
|2025 L|182|56|21|0,40635|

La transformation monotone conserve ici exactement le classement de chaque journée. L'écart d'AUC poolée ne doit donc pas être présenté comme une destruction du classement interne par la calibration. HOD porte un signal de rang modeste ; LOD est faible et instable, jusqu'à une AUC moyenne inférieure à0,50 en2025. Aucune affirmation de significativité indépendante : années réutilisées, événements corrélés, score conditionné aux journées à deux classes. Les jours exclus du calcul d'AUC restent dans toutes les métriques globales des politiques.

L'état final est prêt pour les deux côtés, avec derniers labels strictement antérieurs au cutoff. Coefficients/standardisations/calibrateurs complets demeurent privés dans final_models.json, empreinte4f21ec9a9196cf824fe80ab7c28ec25df57ecf2b77fa38c45163620f93b301cb. Les normes et états agrégés sont dans pre2026_score_diagnostic.json. Une bonne estimation de fréquence ne signifie pas que le modèle sait quand employer son unique signal.

[I06 proposé](NQ_I06_CONTINUATION_POLICY_PROPOSAL.md) : deux améliorations bornées d'une politique initiale, valeur de continuation d'une politique historique causalement apprenable, pas max des labels futurs. La première étape est explicitement myope ; la seconde apprend le retour de cette politique future. Ni arrêt optimal exact ni garantie de gain. Réutilisation des mêmes caches/features/scores ; un seul candidat final, sans choix de stage après résultats. **Aucune implémentation ni aucun fit I06 à ce stade.**

Résultat scientifique actuel inchangé : zéro signal I05 en2026 au seuil gelé, aucun gain prédictif validé. Diagnostics sauvegardés localement ; aucun push des résultats privés, R2 inchangé.
