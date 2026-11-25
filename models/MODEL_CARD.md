# Model card — candidats de recherche v8

25 novembre2026. **Statut expérimental, production désactivée**. Les meilleurs
scores sont sélectionnés sur une validation déjà consultée, pas sur le test final.

| Publication | Version | Candidat W1 | Joint /1551 | IC95 joint |
|---|---|---|---:|---|
|18h NY|EXP-20261125-014|scaled_leaf_gjr_sigma__vol_clock|11,86%|[9,35%;14,44%]|
|00h NY|EXP-20261125-013|leaf_forest__deviations|17,99%|[14,83%;21,15%]|

Même forêt128 arbres profondeur6, feuille20, maxfeatures0,8, seed271828,
refit mensuel, 504 observations closes, mintrain60, secours voisins<180.
À18h, normalisation des cibles signées par σGJR disponible à chaque cutoff ;
àminuit, extensions positives depuis les extrêmes connus, puis reconstruction
des extrêmes de toute la séance. Les états réalisés ne servent qu'au scoring.
Contexte v7 conservé avec les ajouts définis dans les protocoles v8.

**W1=50 points totaux par zone, W2=50×ancre/27000, ticks0,25 sans dépassement.**
La normalisation de cible ne change pas le cap. Les meilleurs W2 antérieurs
restent2,97%à18h et5,16%àminuit ; aucun nouveau modèle W2 promu.
Les nouvelles échelles manquantes utilisent le proxyATR avec signal explicite,
pas une valeurGJR/HAR inventée. Le compte `target_scale_missing_train` décrit
la fenêtre historique fournie ; le fit mensuel conserve sa propre date de gel.

Gains W1 appariés : +0,77pp IC95[-0,58;+2,13] / +0,90pp[-0,13;+2,00].
Pas de preuve d'amélioration robuste, ni d'objectif80% atteint. Les IC ne
corrigent pas la sélection parmi52 nouveaux essais et les recherches antérieures.
En2024 :6,56%à18h et7,72%àminuit, loin du résultat2019. Aucun modèle live activé.

Test NQ>=2025 fermé. Caches2017–2024 privés, contrats outright non ajustés,
calendrier v2 partiellement certifié,23 cibles inconnues comptées comme échecs.
Journaux immuables et manifestes013/014 ; 80652 lignes et80470 prévisions auditées.
Voir `reports/MARKET_MATH_V8.md` et les deux protocoles dans `docs/`.

## Historique — baseline-v0.1

Statut : expérimental ; production désactivée. Usage : recherche des extrêmes, aucun ordre.
Trois familles prix+ATR ; A 18h et B minuit ; caps W1/W2 ; min_train=60.
Distances de cibles réelles normalisées par ATR historique ; grille .25.
Pas de calibration probabiliste ni garantie conformale. Données et calendrier doivent être audités.
Évaluation stricte et promotion en attente. Aucun indicateur propriétaire substitué ou redistribué.
Les résultats exploratoires seront explicitement étiquetés et séparés du test final.
