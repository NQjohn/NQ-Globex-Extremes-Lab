# Autre source : volatilité implicite — EXP-20261124-010

Les ablations007/008 sont terminées et ne valident pas80%. Tester une information
externe distincte : VXN et VIX de CBOE, via FRED, uniquement observations2016–2024.
La réserve finale NQ>=2025 demeure fermée ; aucun fichier NQ supplémentaire n'est lu.
Le serveur FRED a ignoré les bornes demandées : seules les lignes dont le champ
date est dans2016–2024 sont conservées, avant parsing numérique de leurs valeurs.
Aucune ligne extérieure n'est intégrée aux fichiers de recherche ou aux modèles.

Sans vintages historiques et heures de publication certifiées, une observation
n'est admissible qu'à18hNY, deux dates ouvrées après son jour de cotation.
Ce décalage est conservateur, mais n'efface pas le risque de révision historique.
Ces résultats resteront des analyses exploratoires, non des backtests certifiés
avec métadonnées de diffusion historiques complètes.

Facteurs : logVXN, ratioVXN/VIX, variationVXN sur cinq observations admissibles,
âge ; facteurs GK/YZ/HAR multipliés par la formule NQ du rebuild Kestrel déjà
consulté, avec les constantes héritées et sans ajustement sur nos scores.
Les trois sigmas sous-jacents restent décalés de deux séances. Pas de prix
d'ouverture encore inconnu utilisé pour fabriquer une nouvelle ancre.

Même voisinage conjoint que007, même fenêtre504/minimum60/quart des voisins,
mêmes imputations de train, caps W1/W2, tick0,25, séances et23labels inconnus.
Deux configurations : base+marché+IV ; base+tous les facteurs+marché+IV.
Deux horaires × deux caps : **huit variantes**. Placement sur le support possible
de009 avant publication, identité à18h. Comparer l'ajout d'IV aux contrôles007
market/all_market à18h et à leurs versions009 alignées àminuit : pas de confusion
entre l'effet de l'IV et celui du placement. Aucun paramètre recherché.

Les102 variantes nouvelles terminées (60+34+8) ne sont pas102 études indépendantes.
IC blocs10 non corrigés pour essais multiples ; meilleurs résultats sélectionnés
sur validation consultée, aucun accès au test final ni activation de production.

Sources et droits :
- Chicago Board Options Exchange, CBOE NASDAQ100 Volatility Index [VXNCLS], FRED,
  Federal Reserve Bank of St. Louis : https://fred.stlouisfed.org/series/VXNCLS
- Chicago Board Options Exchange, CBOE Volatility Index [VIXCLS], FRED,
  Federal Reserve Bank of St. Louis : https://fred.stlouisfed.org/series/VIXCLS
Les pages indiquent copyright CBOE et séries sujettes à révision. Observations
brutes conservées localement, non redistribuées ; citation dans les résultats.
