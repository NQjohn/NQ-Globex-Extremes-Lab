# NQ Globex Extremes Predictor — afficheur expérimental v1.0.0

Demandé par l'utilisateur le 25 novembre 2026. Ce script affiche les sorties
Python déjà calculées ; il ne remplace pas les forêts par une approximation ATR.
Choisir **18h** ou **Minuit** dans les paramètres. HOD rouge et LOD vert,
rectangles fixes de la publication à la clôture CME enregistrée, ticks 0,25,
cap W1 inchangé de **50 points au total par zone**. Aucun ordre ni alerte d'exécution.

`rtk proxy python -m src.visualization.pine_export` prépare les 60 dernières
séances de validation de chaque publication (120 lignes, absences conservées).
Le fichier `data/processed/NQ_Globex_Extremes_Predictor_private.pine` est la
copie locale à installer ; `tradingview_forecasts_v1.txt` permet de remplacer
le champ d'import dans les paramètres. Ces fichiers privés restent hors Git.
Le manifeste `data/manifests/TV_VIEWER_V1.json` contient les empreintes.
L'export refuse les séances à partir de 2025 et ne transmet aucun résultat
HOD/LOD réalisé, état futur ou barre brute.

Le tableau donne la version exacte, les statistiques de validation W1 sur
1551 séances (absences comptées comme échecs), la référence et l'ATR14 **proxy**
historique. Les pourcentages affichés ne constituent pas une probabilité calibrée
de la séance consultée. L'objectif de 80% n'est pas atteint.

Les prévisions importées couvrent le 8 octobre au 31 décembre 2024.
Elles ne constituent pas des niveaux pour la séance actuelle. L'afficheur indique
« Aucune prévision pour cette séance » hors de cette période et ne reconduit
jamais d'anciennes zones. Le modèle Python n'est pas connecté automatiquement :
ce n'est ni un port natif du modèle, ni une activation de production.
Ces prévisions sont des reconstructions de backtest walk-forward produites
pendant la recherche de 2026, pas des publications réellement diffusées en 2024.

## Contrats et affichage

Les bornes sont en prix **bruts des contrats outright**. Le symbole exact est
requis par défaut (ex. NQH2025 pour décembre 2024). Sur NQ1!, les zones sont
masquées tant que l'option de raccordement continu n'est pas cochée.
Ne la cocher qu'après vérification du contrat et désactivation de B-ADJ ;
Pine ne vérifie pas cet état d'interface. Une option déclarative ne remplace
pas l'audit du raccordement. Les sources d'indicateurs de référence sont intactes.

La copie Pine versionnée a un import vide. Ne pas la remplacer dans Git par
la copie contenant les niveaux. Les éditions manuelles TradingView recompilent
le script : l'autorité immuable reste le journal Python et son manifeste.

Pour une future prévision prospective, il faudra d'abord produire un journal
causal avec données fraîches et calendrier produit validé, puis une nouvelle
version de cet adaptateur avec sa propre identité et ses statistiques.
Pine ne peut pas être présumé capable d'appeler arbitrairement Python par HTTP.
