# Mathématiques, déviations et calendrier — bilan v8

25 novembre 2026. Protocoles figés avant les scores respectifs ; commits ee0a8a9e4b8ae9941f251fbffa363b1c2cbf122e / 26303fb460e39f4b002f6ca7fac84c3cadcd003a.
**52 résultats** (36 ajouts et baselines013,16 normalisations014), 1551 séances éligibles par publication, validation2019–2024.
**Test final fermé ; W1=50 et W2=50×ancre/27000 points totaux par zone inchangés.**

## Ce qui a été ajouté et testé

σ20, MAD20, EWMA0,94, Parkinson20, RV et semi-variances, GJR-GARCH QMLE,
HAR-RANGE1/5/22 et diagnostic de queue α par fonction caractéristique.
VWAP/SD session et semaine du même contrat, distance à l’ouverture connue,
jambe60min fermée et projections opposées2/2,5/4, diagnostics de réflexion.
Horloge de variance5m apprise sur60 séances closes, préfixe et variance restante,
parts:00/:30, effets calendaires et dates macro préannoncées.
À18h, aucune ouverture18h future ; àminuit, aucune bougie00h terminée.
Les modèles brownien/t4 génèrent des distributions **prévisionnelles simulées** ;
tous leurs scores reposent sur les vrais extrêmes certifiés, jamais sur des données simulées.
Le t4 est un mélange d’échelles commun à tout le parcours, pas des ticks iid t4.
Le diagnostic α n’est pas un fit de loi α-stable, le HAR-RANGE n’est pas un HAR-RV exact.
Le complément014 normalise les cibles par EWMA/GJR/HAR/MAD avant apprentissage de la forêt,
puis reconvertit les échantillons en prix pour conserver les mêmes caps.
Les projections de jambe ne prouvent aucun mécanisme de manipulation.

## Résultats complets

| Publication | Méthode / ajout | Cap | HOD | LOD | Joint | IC95 joint | Δ vs contrôle (pp) | IC95 Δ (pp) |
|---|---|---|---:|---:|---:|---|---:|---|
| globex_open | leaf_forest__control | W1 | 24.82% | 26.56% | 11.09% | [8.51%;13.48%] | 0.00 | [0.00;0.00] |
| globex_open | leaf_forest__vol_math | W1 | 24.50% | 27.47% | 11.35% | [8.96%;13.60%] | 0.26 | [-0.77;1.29] |
| globex_open | leaf_forest__deviations | W1 | 24.50% | 27.40% | 11.15% | [8.77%;13.41%] | 0.06 | [-0.90;1.03] |
| globex_open | leaf_forest__clock | W1 | 24.95% | 27.34% | 11.41% | [9.09%;13.73%] | 0.32 | [-0.52;1.16] |
| globex_open | leaf_forest__calendar | W1 | 24.56% | 26.89% | 11.15% | [8.77%;13.48%] | 0.06 | [-0.84;1.03] |
| globex_open | leaf_forest__all_math | W1 | 24.44% | 26.24% | 10.51% | [8.25%;12.83%] | -0.58 | [-1.61;0.39] |
| globex_open | scale_neighbors__all_math | W1 | 24.31% | 26.76% | 9.74% | [7.61%;12.06%] | -1.35 | [-2.77;0.06] |
| globex_open | brownian_grid__all_math | W1 | 19.54% | 27.21% | 8.12% | [6.13%;10.12%] | -2.97 | [-4.58;-1.35] |
| globex_open | brownian_t4__all_math | W1 | 25.53% | 28.50% | 9.22% | [6.90%;11.54%] | -1.87 | [-3.35;-0.39] |
| globex_open | scaled_leaf_ewma94__vol_clock | W1 | 25.60% | 26.69% | 11.41% | [9.16%;13.73%] | 0.32 | [-1.03;1.68] |
| globex_open | scaled_leaf_gjr_sigma__vol_clock | W1 | 25.79% | 26.69% | 11.86% | [9.35%;14.44%] | 0.77 | [-0.58;2.13] |
| globex_open | scaled_leaf_har_range__vol_clock | W1 | 25.73% | 26.43% | 11.54% | [9.09%;14.12%] | 0.45 | [-0.97;1.87] |
| globex_open | scaled_leaf_mad20__vol_clock | W1 | 26.69% | 26.18% | 10.51% | [8.12%;12.96%] | -0.58 | [-1.93;0.84] |
| globex_open | leaf_forest__control | W2 | 11.48% | 12.19% | 2.64% | [1.87%;3.48%] | 0.00 | [0.00;0.00] |
| globex_open | leaf_forest__vol_math | W2 | 10.77% | 11.35% | 2.45% | [1.68%;3.29%] | -0.19 | [-0.77;0.39] |
| globex_open | leaf_forest__deviations | W2 | 11.80% | 11.15% | 2.32% | [1.55%;3.16%] | -0.32 | [-0.90;0.32] |
| globex_open | leaf_forest__clock | W2 | 12.38% | 11.93% | 2.71% | [1.93%;3.55%] | 0.06 | [-0.39;0.58] |
| globex_open | leaf_forest__calendar | W2 | 11.15% | 11.80% | 2.58% | [1.81%;3.42%] | -0.06 | [-0.58;0.52] |
| globex_open | leaf_forest__all_math | W2 | 10.57% | 12.12% | 2.64% | [1.87%;3.48%] | 0.00 | [-0.58;0.64] |
| globex_open | scale_neighbors__all_math | W2 | 12.12% | 10.96% | 2.19% | [1.42%;3.03%] | -0.45 | [-1.35;0.52] |
| globex_open | brownian_grid__all_math | W2 | 9.61% | 12.06% | 2.06% | [1.42%;2.84%] | -0.58 | [-1.55;0.39] |
| globex_open | brownian_t4__all_math | W2 | 12.31% | 14.76% | 1.68% | [1.03%;2.32%] | -0.97 | [-1.87;-0.06] |
| globex_open | scaled_leaf_ewma94__vol_clock | W2 | 11.03% | 12.77% | 2.45% | [1.68%;3.35%] | -0.19 | [-1.03;0.58] |
| globex_open | scaled_leaf_gjr_sigma__vol_clock | W2 | 12.89% | 11.15% | 2.84% | [2.00%;3.68%] | 0.19 | [-0.71;1.10] |
| globex_open | scaled_leaf_har_range__vol_clock | W2 | 11.48% | 12.19% | 2.45% | [1.74%;3.22%] | -0.19 | [-1.03;0.64] |
| globex_open | scaled_leaf_mad20__vol_clock | W2 | 11.54% | 12.25% | 2.32% | [1.61%;3.09%] | -0.32 | [-1.29;0.64] |
| midnight | leaf_forest__control | W1 | 34.30% | 42.62% | 17.09% | [13.93%;20.37%] | 0.00 | [0.00;0.00] |
| midnight | leaf_forest__vol_math | W1 | 34.04% | 43.39% | 17.15% | [13.86%;20.44%] | 0.06 | [-0.90;1.03] |
| midnight | leaf_forest__deviations | W1 | 34.56% | 43.46% | 17.99% | [14.83%;21.15%] | 0.90 | [-0.13;2.00] |
| midnight | leaf_forest__clock | W1 | 34.11% | 42.81% | 17.47% | [14.18%;20.70%] | 0.39 | [-0.52;1.29] |
| midnight | leaf_forest__calendar | W1 | 34.17% | 43.46% | 17.21% | [14.06%;20.50%] | 0.13 | [-0.90;1.23] |
| midnight | leaf_forest__all_math | W1 | 34.04% | 43.71% | 17.21% | [13.99%;20.50%] | 0.13 | [-0.90;1.16] |
| midnight | scale_neighbors__all_math | W1 | 29.14% | 43.91% | 14.83% | [11.80%;17.92%] | -2.26 | [-3.87;-0.71] |
| midnight | brownian_grid__all_math | W1 | 32.24% | 41.78% | 14.51% | [11.80%;17.21%] | -2.58 | [-4.45;-0.77] |
| midnight | brownian_t4__all_math | W1 | 39.52% | 46.74% | 16.70% | [13.41%;19.99%] | -0.39 | [-1.93;1.23] |
| midnight | scaled_leaf_ewma94__vol_clock | W1 | 33.14% | 43.91% | 16.31% | [13.22%;19.47%] | -0.77 | [-1.94;0.39] |
| midnight | scaled_leaf_gjr_sigma__vol_clock | W1 | 34.24% | 42.36% | 16.57% | [13.35%;19.86%] | -0.52 | [-2.13;1.10] |
| midnight | scaled_leaf_har_range__vol_clock | W1 | 34.88% | 42.81% | 16.63% | [13.48%;19.73%] | -0.45 | [-1.87;0.97] |
| midnight | scaled_leaf_mad20__vol_clock | W1 | 34.30% | 44.17% | 16.76% | [13.67%;19.92%] | -0.32 | [-1.87;1.16] |
| midnight | leaf_forest__control | W2 | 18.18% | 27.98% | 3.74% | [2.77%;4.84%] | 0.00 | [0.00;0.00] |
| midnight | leaf_forest__vol_math | W2 | 18.76% | 28.56% | 3.93% | [2.97%;5.03%] | 0.19 | [-0.58;0.97] |
| midnight | leaf_forest__deviations | W2 | 18.38% | 28.05% | 4.00% | [2.90%;5.16%] | 0.26 | [-0.52;1.10] |
| midnight | leaf_forest__clock | W2 | 17.54% | 28.37% | 3.68% | [2.64%;4.77%] | -0.06 | [-0.77;0.64] |
| midnight | leaf_forest__calendar | W2 | 17.92% | 27.85% | 3.16% | [2.26%;4.13%] | -0.58 | [-1.29;0.19] |
| midnight | leaf_forest__all_math | W2 | 18.38% | 29.21% | 3.68% | [2.71%;4.77%] | -0.06 | [-0.84;0.64] |
| midnight | scale_neighbors__all_math | W2 | 13.86% | 30.11% | 4.19% | [3.16%;5.29%] | 0.45 | [-0.77;1.61] |
| midnight | brownian_grid__all_math | W2 | 22.82% | 26.05% | 4.38% | [3.35%;5.54%] | 0.64 | [-0.58;1.93] |
| midnight | brownian_t4__all_math | W2 | 23.92% | 32.56% | 4.77% | [3.61%;6.13%] | 1.03 | [-0.26;2.39] |
| midnight | scaled_leaf_ewma94__vol_clock | W2 | 19.02% | 28.95% | 3.80% | [2.84%;4.84%] | 0.06 | [-0.97;1.16] |
| midnight | scaled_leaf_gjr_sigma__vol_clock | W2 | 18.57% | 27.98% | 4.00% | [3.03%;4.96%] | 0.26 | [-0.90;1.42] |
| midnight | scaled_leaf_har_range__vol_clock | W2 | 20.05% | 27.53% | 4.32% | [3.35%;5.35%] | 0.58 | [-0.58;1.74] |
| midnight | scaled_leaf_mad20__vol_clock | W2 | 17.73% | 30.37% | 4.71% | [3.55%;5.87%] | 0.97 | [-0.39;2.26] |

## Meilleurs scores du lot et meilleurs précédents

| Publication | Cap | Meilleur v8 | Joint v8 | Meilleur précédent | Joint précédent | Δ(pp) | IC95 Δ(pp) |
|---|---|---|---:|---|---:|---:|---|
| globex_open | W1 | scaled_leaf_gjr_sigma__vol_clock | 11.86% | EXP-20261124-012 / leaf_forest__path | 11.09% | 0.77 | [-0.58;2.13] |
| globex_open | W2 | scaled_leaf_gjr_sigma__vol_clock | 2.84% | EXP-20261124-012 / residual_forest__market | 2.97% | -0.13 | [-1.23;0.97] |
| midnight | W1 | leaf_forest__deviations | 17.99% | EXP-20261124-012 / leaf_forest__liquidity | 17.09% | 0.90 | [-0.13;2.00] |
| midnight | W2 | brownian_t4__all_math | 4.77% | EXP-20261124-009 / 007_base | 5.16% | -0.39 | [-1.81;1.03] |

## Détail W1 : globex_open / scaled_leaf_gjr_sigma__vol_clock

| Année | Séances | Prévisions | Joint |
|---|---:|---:|---:|
| 2019 | 258 | 258 | 35.66% |
| 2020 | 259 | 259 | 10.42% |
| 2021 | 259 | 259 | 8.11% |
| 2022 | 258 | 258 | 2.71% |
| 2023 | 258 | 258 | 7.75% |
| 2024 | 259 | 258 | 6.56% |

Régimes descriptifs σ20/ATR : seuils tertiles calculés en2017–2018 seulement.

| Régime | Séances | Joint |
|---|---:|---:|
| low | 470 | 13.62% |
| middle | 568 | 11.44% |
| high | 512 | 10.74% |
| unknown | 1 | 0.00% |

Séances avec annonce préprogrammée dans les années couvertes seulement ;
ces sous-groupes descriptifs ne mesurent pas à eux seuls l’apport causal du calendrier.

| Annonce prévue | Séances | Joint |
|---|---:|---:|
| CPI | 35 | 14.29% |
| NFP | 36 | 8.33% |
| PPI | 36 | 2.78% |
| FOMC | 40 | 5.00% |

## Détail W1 : midnight / leaf_forest__deviations

| Année | Séances | Prévisions | Joint |
|---|---:|---:|---:|
| 2019 | 258 | 257 | 48.45% |
| 2020 | 259 | 255 | 19.31% |
| 2021 | 259 | 259 | 15.44% |
| 2022 | 258 | 258 | 5.43% |
| 2023 | 258 | 258 | 11.63% |
| 2024 | 259 | 258 | 7.72% |

Régimes descriptifs σ20/ATR : seuils tertiles calculés en2017–2018 seulement.

| Régime | Séances | Joint |
|---|---:|---:|
| low | 471 | 18.90% |
| middle | 565 | 15.93% |
| high | 514 | 19.46% |
| unknown | 1 | 0.00% |

Séances avec annonce préprogrammée dans les années couvertes seulement ;
ces sous-groupes descriptifs ne mesurent pas à eux seuls l’apport causal du calendrier.

| Annonce prévue | Séances | Joint |
|---|---:|---:|
| CPI | 35 | 11.43% |
| NFP | 36 | 11.11% |
| PPI | 36 | 11.11% |
| FOMC | 40 | 7.50% |

| État réalisé après publication (évaluation seulement) | Séances | Joint |
|---|---:|---:|
| 0 | 6 | 16.67% |
| 1 | 353 | 25.78% |
| 2 | 240 | 14.58% |
| 3 | 929 | 16.36% |

Couverture des seuls extrêmes futurs (métrique distincte) : 9.86%.
Ces zones sont optimisées pour les extrêmes de toute la séance ; ce diagnostic
ne constitue pas un second modèle entraîné sur les seuls extrêmes futurs absolus.

## Limites et décision

**80% non atteints.**
Les IC appariés ne corrigent pas la sélection du meilleur parmi de nombreux essais.
Le complément014 a été gelé après les premiers scores013 à18h ; son caractère exploratoire reste explicite.
Le meilleur résultat ne justifie donc pas une promotion automatique.
1550 prévisions à18h et1545 àminuit sur1551 ;23 cibles non certifiables conservées comme échecs.
CPI/NFP/PPI couverts en2018/2020/2023/2024 seulement, FOMC en2019/2021/2022/2023/2024.
Les dates sont celles des calendriers originellement annoncés ; révisions et urgences non reconstituées.
Pas de confusion entre absence d’annonce et calendrier inconnu. Les vintagesIV et la latence restent non certifiés.
Le proxy ATR et le calendrier CME conservent les limites v7, sans nouvelle ouverture du test final.
Les baselines browniennes à18h ne modélisent pas le gap d’ouverture ; la réflexion suppose une diffusion sans jumps.
Aucune activation en production ni remplacement de l’indicateur TradingView historique.

## Vérifications

52 journaux / 80652 lignes audités ; 80470 prévisions vérifiées. Contrôles v7 identiques borne pour borne,
variables antérieures inchangées, hashes et métriques recalculés, aucune violation de cap/tick/cutoff.
85 tests Python réussis ; données brutes et journaux détaillés restent privés et hors Git.

## Sources et méthode

[GJR1993](https://onlinelibrary.wiley.com/doi/epdf/10.1111/j.1540-6261.1993.tb05128.x), [HAR de Corsi2009](https://statmath.wu.ac.at/~hauser/LVs/FinEtricsQF/References/Corsi2009JFinEtrics_LMmodelRealizedVola.pdf), [Parkinson1980](https://www.cmegroup.com/trading/fx/files/michael_parkinson.pdf).
Toutes les sources de calendriers sont conservées dans `configs/macro_schedules_v8.json`.
Définitions exactes et paramètres : `docs/MARKET_MATH_V8_PROTOCOL.md`.
