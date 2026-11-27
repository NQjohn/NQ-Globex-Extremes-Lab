# I05 : diagnostic préquentiel avant2026, pas un nouveau modèle

Comparaisons raw/calibré/fréquence passée sur EXACTEMENT les mêmes candidats à label connu et probabilités disponibles. Chaque journée/côté a poids total1. Étiquette = persistance du prix final dans±20, pas anticipation stricte. Les journées non calibratables sont comptées à part ; les abstentions des politiques restent en échec dans le rapport I05.

| Cohorte/côté | Jours communs | Candidats | AUC raw / calibré | Brier raw / calibré / fréquence | Logloss raw / calibré / fréquence | Maximum calibré |
|---|---:|---:|---|---|---|---:|
|2020_warmup/H|0|0|indéfini|indéfini|indéfini|indéfini|
|2020_warmup/L|0|0|indéfini|indéfini|indéfini|indéfini|
|2021_2023_selection_reused/H|728|299489|0.604/0.576|0.1869/0.1902/0.1941|0.5597/0.5674/0.5770|0.6480|
|2021_2023_selection_reused/L|722|236380|0.572/0.549|0.1901/0.1919/0.1934|0.5676/0.5719/0.5757|0.3991|
|2024_descriptive_reused/H|246|102029|0.613/0.608|0.1822/0.1836/0.1884|0.5495/0.5520/0.5644|0.5841|
|2024_descriptive_reused/L|246|65725|0.583/0.551|0.1815/0.1839/0.1850|0.5482/0.5548/0.5575|0.3923|
|2025_initialization/H|243|74760|0.620/0.600|0.1853/0.1887/0.1925|0.5551/0.5636/0.5734|0.4877|
|2025_initialization/L|238|44530|0.605/0.555|0.1741/0.1780/0.1800|0.5304/0.5407/0.5461|0.3025|

Les distributions complètes de scores, maxima par jour, états et effectifs sont archivés en JSON. Les maxima journaliers sont une description des scores, pas une sélection oracle de l’événement gagnant. AUC agrégée mélange dates/fits mensuels et candidats dépendants ; elle ne mesure pas directement la capacité de choisir un seul événement par côté. Les coefficients complets restent privés dans l’état final déjà gelé. Aucune nouvelle lecture de prix ou étiquette2026 dans ce diagnostic, aucun fit et aucun nouveau seuil. Une compression n’est pas à elle seule une erreur : une probabilité inférieure à0,50 peut être correcte tout en imposant l’abstention à cette politique.
