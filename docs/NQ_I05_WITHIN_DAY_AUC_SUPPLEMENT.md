# Complément I05 : classement au sein des journées

Demandé après exécution du diagnostic poolé ; pas préenregistré comme test indépendant, aucun fit ni seuilnouveau. Moyenne d’AUC par journée/côté à deux classes, mêmes candidats raw/calibré/fréquence. Journées à labels constants exclues de ce seul diagnostic de rang, jamais retirées des métriques de politique.

| Cohorte/côté | Journées à2classes | Constantes exclues | Inconnues/indisponibles | AUCjournalière raw / calibré / fréquence |
|---|---:|---:|---:|---|
|2021_2023/H|560|168|47|0.6474/0.6474/0.5000|
|2021_2023/L|556|166|53|0.5300/0.5300/0.5000|
|2024/H|182|64|13|0.6954/0.6954/0.5000|
|2024/L|173|73|13|0.5950/0.5950/0.5000|
|2025/H|181|62|16|0.6462/0.6462/0.5000|
|2025/L|182|56|21|0.4063/0.4063/0.5000|

Une transformation monotone strictement croissante conserve le classement intra-journée ; un écart poolé peut venir des niveaux différents entre fits mensuels. Ni cette AUC ni la compression des scores ne disent quand émettre de façon optimale, et une faible probabilité absolue n’est pas une preuve de bug.
