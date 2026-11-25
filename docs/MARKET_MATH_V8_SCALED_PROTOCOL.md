# Complément014 — normalisation des cibles par volatilité causale

Préenregistré le25novembre2026 avant toute évaluation014, pendant le calcul013.
Les premiers résultats013 à18h ont déjà été vus et sont consignés ; la validation
reste donc exploratoire et les comparaisons multiples ne sont pas corrigées.

Hypothèse distincte : une nouvelle mesure de volatilité peut être plus utile
pour **normaliser la distribution des extrêmes** que comme simple variable.
Cela ne change aucune largeur de zone : W1=50, W2=50×ancre/27000, ticks0,25.

4 échelles prédéfinies : EWMA0,94, GJR mensuel, HAR-RANGE1/5/22, MAD20.
Chaque observation d'apprentissage utilise sa propre échelle disponible à sa
publication historique. Àminuit, extensions normalisées au-delà du préfixe ;
à18h, distances signées à la clôture antérieure du même contrat. On reconvertit
les échantillons prédictifs dans les unitésATR originales avant le même
optimiseur de rectangle. Aucun remplacement ni recalcul du cap de largeur.

Forêt de distribution inchangée128 arbres, profondeur6, feuille20, maxfeatures0,8,
graine271828, refit mensuel, fenêtre504, mintrain60, fallback voisins<180.
Facteurs : meilleur contexte v7 (path à18h / liquidity àminuit), plus les groupes
vol_math et clock pour les quatre modèles. Pas de calendrier ni nouvelles
projections dans ce complément. Échelle manquante : ATR historique comme fallback
explicitement enregistré, pas une prévision GJR/HAR inventée.

4×2 publications×2 caps=16 résultats sur les mêmes1551 séances2019–2024.
Comparer à l'ancien meilleur global de chaque mode/cap et au contrôle exact013.
Réutiliser le même cache pré-2025 immuable ; test final fermé, aucune activation
TradingView ou production. Bornes immuables et journaux privés hachés.
Tous les essais, y compris négatifs, seront rapportés avec IC appariés et limites.
