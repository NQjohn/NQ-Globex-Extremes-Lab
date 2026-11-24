# Protocole v1, enregistré avant nouveaux scores

Développement <=2018, validation chronologique 2019–2024, réserve finale >=2025.
La commande stricte interdit d'évaluer la réserve ; sa libération sera une étape
séparée après gel écrit du modèle. L'historique a été utilisé par d'autres projets :
la réserve n'est pas prétendue vierge au niveau de toutes les recherches du propriétaire.

Walk-forward expanding ; minimum 60 exemples train, sensibilité rolling 252/504 plus tard.
Même calendrier et mêmes sessions pour A/B et chaque baseline ; warmup et données
invalides ne sont jamais supprimés après le début d'évaluation enregistré.
Jour manquant = échec global ; vérité manquante = non mesurable et score conservateur
séparé, jamais succès. Documenter explicitement les exclusions techniques préannoncées.
HOD, LOD, joint, erreurs, largeurs et incidents ; bootstrap circulaire par blocs de
10 séances, graine 271828 ; sensibilité 5/20 à prévoir. CI95 non fourni si n<20.
Les IC conditionnels ne corrigent pas les essais multiples ni la mauvaise qualité des données.
Couverture 80% observée n'établit pas que la vraie couverture >=80%.

Expérience exploratoire initiale : données locales dérivées, calendrier nominal
18h–17h, jours ouvrés uniquement ; couvertures incomplètes pénalisées.
Ce calendrier est une hypothèse de diagnostic, PAS un calendrier CME vérifié.
Résultats exploratoires interdits dans le classement des modèles validés.
W1/W2 seulement ; aucune optimisation, aucune variation des caps pour chercher 80%.
ATR14 réinitialisé au rollover ; baselines .5ATR, médiane ATR, masse marginale.
Comparaison future minuit séparée, jamais substituée à la cible session complète.
