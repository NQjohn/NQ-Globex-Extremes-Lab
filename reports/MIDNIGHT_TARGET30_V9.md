# Objectif 30 % à minuit — bilan v9

25 novembre 2026. Les protocoles et paramètres de chaque lot sont figés avant leurs scores respectifs.
Premier gel déclaré `3e4c80a` ; les commits réellement enregistrés par lot figurent en métadonnées.
**36 résultats : 34 nouveaux et 2 contrôles.**
Même population de **1 551 séances éligibles 2019–2024** par résultat ; aucune séance difficile supprimée.
Les 23 cibles non certifiables et les prévisions manquantes restent des échecs au score global.
**W1 = 50 points totaux par zone ; W2 = 50 × ancre / 27 000 ; tick 0,25. Test final NQ ≥2025 fermé.**

## Meilleurs scores du lot

| Cap | Modèle fixe choisi sur toute la validation | Joint | IC95 joint (%) | Δ vs référence (pp) | IC95 Δ (pp) | Publications |
|---|---|---:|---|---:|---|---:|
| W1 | EXP-20261125-015 / leaf_forest__deviations | 17.99 % | [14.83 ; 21.15] | 0.00 | [0.00 ; 0.00] | 1545/1551 |
| W2 | EXP-20261125-020 / paired_marginal_gate__fixed_pair_gate | 4.51 % | [3.35 ; 5.74] | -0.64 | [-1.81 ; 0.64] | 1545/1551 |

Référence W1 : EXP-20261125-013 / leaf_forest__deviations, **17.99 %**.
Référence W2 : EXP-20261124-009 / 007_base, **5.16 %**.

Le meilleur modèle global est conservé identiquement dans les tableaux annuels et par état ;
aucun choix rétrospectif du meilleur modèle de chaque année n’est présenté comme une prévision.

## Familles évaluées

- 015 : classification de densité conjointe, bins fixes/adaptatifs et factorisation autorégressive marginalisée ; contrôle forêt v8.
- 016 : quantiles LightGBM, copule empirique et atomes à zéro, avec variante de sévérité normalisée EWMA.
- 017 : sélection causale parmi 17 experts fixes, selon succès clos récents ou contexte/routage mensuel.
- 018 : score supervisé de couverture simultanée de rectangles, deux contextes connus à minuit.
- 019 : complément de routage basé sur la géométrie des seules zones disponibles au cutoff.

- 020 : sélection distincte d’un expert HOD et d’un expert LOD ; une seule zone originale par côté, sans union ni élargissement.

Les états d’extension courants sont énumérés ou prédits, jamais fournis depuis la vérité future.
Le runner retire les HOD/LOD réalisés, extrêmes futurs, état réalisé et certification future de la requête courante.
Aucune bougie terminée commençant à minuit n’est utilisée.

## Tous les résultats

| Expérience | Méthode / contexte | Statut | Cap | Publications | HOD | LOD | Joint | IC95 joint (%) | Δ(pp) | IC95 Δ(pp) |
|---|---|---|---|---:|---:|---:|---:|---|---:|---|
| EXP-20261125-015 | leaf_forest__deviations | contrôle | W1 | 1545/1551 | 34.56 % | 43.46 % | 17.99 % | [14.83 ; 21.15] | 0.00 | [0.00 ; 0.00] |
| EXP-20261125-015 | leaf_forest__deviations | contrôle | W2 | 1545/1551 | 18.38 % | 28.05 % | 4.00 % | [2.90 ; 5.16] | -1.16 | [-2.51 ; 0.32] |
| EXP-20261125-015 | joint_bins_fixed__deviations | nouveau | W1 | 1545/1551 | 33.53 % | 42.17 % | 16.51 % | [13.48 ; 19.47] | -1.48 | [-2.77 ; -0.19] |
| EXP-20261125-015 | joint_bins_fixed__deviations | nouveau | W2 | 1545/1551 | 17.54 % | 27.60 % | 3.61 % | [2.58 ; 4.77] | -1.55 | [-2.84 ; -0.19] |
| EXP-20261125-015 | joint_bins_quantile__deviations | nouveau | W1 | 1545/1551 | 32.62 % | 41.78 % | 15.93 % | [12.83 ; 19.08] | -2.06 | [-3.35 ; -0.71] |
| EXP-20261125-015 | joint_bins_quantile__deviations | nouveau | W2 | 1545/1551 | 17.15 % | 28.18 % | 4.38 % | [3.29 ; 5.54] | -0.77 | [-2.06 ; 0.52] |
| EXP-20261125-015 | joint_autoreg__deviations | nouveau | W1 | 1545/1551 | 34.56 % | 44.04 % | 17.02 % | [13.86 ; 20.12] | -0.97 | [-2.39 ; 0.45] |
| EXP-20261125-015 | joint_autoreg__deviations | nouveau | W2 | 1545/1551 | 18.89 % | 28.43 % | 4.19 % | [3.22 ; 5.29] | -0.97 | [-2.26 ; 0.32] |
| EXP-20261125-015 | joint_product_bins__deviations | nouveau | W1 | 1545/1551 | 43.97 % | 48.36 % | 15.67 % | [12.38 ; 19.02] | -2.32 | [-4.00 ; -0.58] |
| EXP-20261125-015 | joint_product_bins__deviations | nouveau | W2 | 1545/1551 | 27.27 % | 35.20 % | 3.42 % | [2.58 ; 4.32] | -1.74 | [-3.09 ; -0.39] |
| EXP-20261125-016 | quantile_direct_copula__deviations | nouveau | W1 | 1545/1551 | 34.30 % | 40.62 % | 15.80 % | [12.57 ; 19.02] | -2.19 | [-3.87 ; -0.52] |
| EXP-20261125-016 | quantile_direct_copula__deviations | nouveau | W2 | 1545/1551 | 17.99 % | 25.85 % | 3.61 % | [2.64 ; 4.64] | -1.55 | [-2.77 ; -0.26] |
| EXP-20261125-016 | quantile_hurdle_copula__deviations | nouveau | W1 | 1545/1551 | 35.14 % | 40.04 % | 16.18 % | [13.15 ; 19.21] | -1.81 | [-3.48 ; -0.13] |
| EXP-20261125-016 | quantile_hurdle_copula__deviations | nouveau | W2 | 1545/1551 | 20.63 % | 26.43 % | 4.32 % | [3.16 ; 5.42] | -0.84 | [-2.19 ; 0.58] |
| EXP-20261125-016 | quantile_hurdle_ewma__deviations | nouveau | W1 | 1545/1551 | 34.82 % | 39.59 % | 15.80 % | [12.70 ; 18.96] | -2.19 | [-3.80 ; -0.58] |
| EXP-20261125-016 | quantile_hurdle_ewma__deviations | nouveau | W2 | 1545/1551 | 19.41 % | 25.08 % | 4.26 % | [3.16 ; 5.48] | -0.90 | [-2.26 ; 0.58] |
| EXP-20261125-017 | expert_beta63__fixed_gate | nouveau | W1 | 1545/1551 | 33.40 % | 43.00 % | 16.63 % | [13.48 ; 19.73] | -1.35 | [-2.71 ; -0.06] |
| EXP-20261125-017 | expert_beta63__fixed_gate | nouveau | W2 | 1545/1551 | 18.12 % | 27.66 % | 3.48 % | [2.51 ; 4.45] | -1.68 | [-2.84 ; -0.58] |
| EXP-20261125-017 | expert_beta126__fixed_gate | nouveau | W1 | 1545/1551 | 33.91 % | 43.65 % | 17.02 % | [13.92 ; 20.18] | -0.97 | [-2.13 ; 0.13] |
| EXP-20261125-017 | expert_beta126__fixed_gate | nouveau | W2 | 1545/1551 | 17.92 % | 28.63 % | 3.93 % | [2.84 ; 5.03] | -1.23 | [-2.32 ; -0.13] |
| EXP-20261125-017 | expert_regime252__fixed_gate | nouveau | W1 | 1545/1551 | 34.82 % | 42.68 % | 16.89 % | [13.80 ; 19.92] | -1.10 | [-2.32 ; 0.19] |
| EXP-20261125-017 | expert_regime252__fixed_gate | nouveau | W2 | 1545/1551 | 20.05 % | 28.18 % | 4.06 % | [2.97 ; 5.22] | -1.10 | [-2.32 ; 0.19] |
| EXP-20261125-017 | expert_meta504__fixed_gate | nouveau | W1 | 1545/1551 | 34.49 % | 42.55 % | 16.51 % | [13.35 ; 19.73] | -1.48 | [-2.84 ; -0.19] |
| EXP-20261125-017 | expert_meta504__fixed_gate | nouveau | W2 | 1545/1551 | 20.18 % | 27.27 % | 4.19 % | [3.03 ; 5.48] | -0.97 | [-2.00 ; 0.13] |
| EXP-20261125-018 | coverage_boost__deviations | nouveau | W1 | 1545/1551 | 35.14 % | 45.71 % | 16.57 % | [13.48 ; 19.73] | -1.42 | [-3.16 ; 0.39] |
| EXP-20261125-018 | coverage_boost__deviations | nouveau | W2 | 1545/1551 | 20.12 % | 32.62 % | 3.61 % | [2.64 ; 4.58] | -1.55 | [-2.90 ; -0.26] |
| EXP-20261125-018 | coverage_boost__compact | nouveau | W1 | 1545/1551 | 34.88 % | 45.20 % | 15.67 % | [12.31 ; 18.96] | -2.32 | [-3.93 ; -0.58] |
| EXP-20261125-018 | coverage_boost__compact | nouveau | W2 | 1545/1551 | 20.95 % | 32.88 % | 4.00 % | [2.97 ; 5.03] | -1.16 | [-2.58 ; 0.26] |
| EXP-20261125-019 | geometry_compact__geometry_context | nouveau | W1 | 1545/1551 | 34.95 % | 43.46 % | 15.67 % | [12.64 ; 18.70] | -2.32 | [-3.81 ; -0.71] |
| EXP-20261125-019 | geometry_compact__geometry_context | nouveau | W2 | 1545/1551 | 18.57 % | 28.30 % | 4.00 % | [2.90 ; 5.16] | -1.16 | [-2.19 ; -0.13] |
| EXP-20261125-019 | geometry_full__geometry_context | nouveau | W1 | 1545/1551 | 34.43 % | 43.39 % | 17.34 % | [14.18 ; 20.57] | -0.64 | [-2.06 ; 0.77] |
| EXP-20261125-019 | geometry_full__geometry_context | nouveau | W2 | 1545/1551 | 16.25 % | 27.72 % | 3.74 % | [2.84 ; 4.77] | -1.42 | [-2.58 ; -0.26] |
| EXP-20261125-020 | paired_marginal_gate__fixed_pair_gate | nouveau | W1 | 1545/1551 | 43.07 % | 49.13 % | 15.86 % | [12.64 ; 19.08] | -2.13 | [-3.80 ; -0.39] |
| EXP-20261125-020 | paired_marginal_gate__fixed_pair_gate | nouveau | W2 | 1545/1551 | 28.69 % | 35.40 % | 4.51 % | [3.35 ; 5.74] | -0.64 | [-1.81 ; 0.64] |
| EXP-20261125-020 | paired_joint_gate__fixed_pair_gate | nouveau | W1 | 1545/1551 | 35.65 % | 44.55 % | 15.99 % | [12.89 ; 19.15] | -2.00 | [-3.29 ; -0.64] |
| EXP-20261125-020 | paired_joint_gate__fixed_pair_gate | nouveau | W2 | 1545/1551 | 18.83 % | 30.17 % | 4.00 % | [2.84 ; 5.22] | -1.16 | [-2.39 ; 0.06] |

## Détail W1 — leaf_forest__deviations

| Année | Séances | Publications | HOD | LOD | Joint |
|---|---:|---:|---:|---:|---:|
| 2019 | 258 | 257 | 69.38 % | 70.93 % | 48.45 % |
| 2020 | 259 | 255 | 37.84 % | 49.03 % | 19.31 % |
| 2021 | 259 | 259 | 32.82 % | 47.88 % | 15.44 % |
| 2022 | 258 | 258 | 17.05 % | 24.03 % | 5.43 % |
| 2023 | 258 | 258 | 25.58 % | 35.66 % | 11.63 % |
| 2024 | 259 | 258 | 24.71 % | 33.20 % | 7.72 % |

États réalisés : diagnostic après clôture seulement ; ils ne servent pas à sélectionner la prévision courante.

| État | Séances | Publications | Joint |
|---|---:|---:|---:|
| Deux extrêmes déjà formés | 6 | 6 | 16.67 % |
| H s’étend, L déjà formé | 353 | 353 | 25.78 % |
| H déjà formé, L s’étend | 240 | 240 | 14.58 % |
| Les deux s’étendent | 929 | 929 | 16.36 % |
| État non certifiable | 23 | 17 | 0.00 % |

Extrêmes futurs entre minuit et clôture : joint **9.86 %**, 1551 séances et 1545 prévisions.
Ce diagnostic ne remplace pas la cible HOD/LOD de toute la séance et ne constitue pas
une évaluation indépendante d’un modèle entraîné spécifiquement sur les seuls extrema futurs absolus.

Probabilités des quatre états, 1528 cibles mesurables : Brier 0.5152, climatologie passée 0.5501.
Ces scores de probabilité ne constituent pas la couverture conjointe des zones.

## Détail W2 — paired_marginal_gate__fixed_pair_gate

| Année | Séances | Publications | HOD | LOD | Joint |
|---|---:|---:|---:|---:|---:|
| 2019 | 258 | 257 | 34.50 % | 42.64 % | 9.69 % |
| 2020 | 259 | 255 | 25.87 % | 40.54 % | 5.41 % |
| 2021 | 259 | 259 | 27.80 % | 37.84 % | 3.47 % |
| 2022 | 258 | 258 | 23.26 % | 25.19 % | 1.55 % |
| 2023 | 258 | 258 | 30.62 % | 32.56 % | 3.88 % |
| 2024 | 259 | 258 | 30.12 % | 33.59 % | 3.09 % |

États réalisés : diagnostic après clôture seulement ; ils ne servent pas à sélectionner la prévision courante.

| État | Séances | Publications | Joint |
|---|---:|---:|---:|
| Deux extrêmes déjà formés | 6 | 6 | 83.33 % |
| H s’étend, L déjà formé | 353 | 353 | 7.65 % |
| H déjà formé, L s’étend | 240 | 240 | 5.42 % |
| Les deux s’étendent | 929 | 929 | 2.69 % |
| État non certifiable | 23 | 17 | 0.00 % |

Extrêmes futurs entre minuit et clôture : joint **1.61 %**, 1551 séances et 1545 prévisions.
Ce diagnostic ne remplace pas la cible HOD/LOD de toute la séance et ne constitue pas
une évaluation indépendante d’un modèle entraîné spécifiquement sur les seuls extrema futurs absolus.

## Décision sur le palier 30 %

- **W1 : 30 % observés non atteints.**
- **W2 : 30 % observés non atteints.**

Un pourcentage observé ≥30 % et une borne basse IC95 ≥30 % sont deux critères distincts.
Les IC sont obtenus par bootstrap circulaire de blocs de 10 séances, 2 000 répétitions, seed 271828.
Ils ne corrigent pas la sélection du meilleur parmi les essais et les études antérieures.
Même une borne basse simple au-dessus de 30 % ne remplace pas une validation indépendante.

## Oracle : complémentarité après coup, pas performance prédictive

| Bibliothèque fixe de 17 experts | Union après réalisation | Usage prédictif |
|---|---:|---|
| W1 | 40.75 % | Aucun : extrêmes courants requis pour choisir le bon expert |
| W2 | 23.28 % | Aucun : extrêmes courants requis pour choisir le bon expert |

**40,75 % et 23,28 % ne sont pas les performances d’un modèle disponible à minuit.**
Cette union ne sert dans aucune variable, règle de choix ou score prédictif ;
elle n’est pas non plus une borne universelle des performances possibles.
Un éventuel oracle parmi les 289 paires HOD/LOD des 17 experts est lui aussi
un diagnostic après réalisation, distinct de cette union de 17 prévisions complètes
et distinct des scores causaux réellement obtenus par les sélecteurs020.
Voir [l’audit descriptif des experts](MIDNIGHT_ERROR_AUDIT_V9.md).

## Vérifications et limites conservées

36 journaux, **55,836 lignes** et **55,620 prévisions valides** audités/recalculés.
Hashes des journaux rapprochés des manifestes, sessions et cibles appariées aux références.
123 tests réussis avant le premier gel global ; 143 tests réussis après les compléments 019/020 et lors de la vérification finale.
La validation a déjà été consultée : ces résultats restent exploratoires, avec biais de sélection et essais multiples.
La bibliothèque d’experts et les fallbacks choisis à partir des études précédentes conservent ce biais.
Le calendrier CME v2 partiellement certifié, le proxy ATR, les vintages IV retardés non totalement certifiés
et les hypothèses de latence sont hérités du v8. Les années de calendrier macro inconnues restent manquantes.
Aucun nouveau prix du test final n’a été décodé ; aucune largeur n’a été modifiée.
Aucune activation en production, aucun ordre et aucune nouvelle prévision live ne résultent de ce bilan.
La sélection de candidats pour une prochaine recherche est une métadonnée de validation, pas une promotion.

Protocoles : `docs/MIDNIGHT_DENSITY_V9_PROTOCOL.md`, `docs/MIDNIGHT_QUANTILE_V9_PROTOCOL.md`,
`docs/MIDNIGHT_ENSEMBLE_V9_PROTOCOL.md`, `docs/MIDNIGHT_COVERAGE_V9_PROTOCOL.md`.
