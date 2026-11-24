# Indicateurs et autres pistes — 24 novembre 2026

**60 variantes terminées**, protocole figé avant calcul. Validation chronologique 2019–2024,
**1 551 séances identiques, 23 cibles inconnues pénalisées, W1/W2 inchangés, aucun prix final >=2025 décodé.**

## Références réellement étudiées

Inspection du modèle 🧊 dans le navigateur intégré et des trois dépôts GitHub de référence.
Les blobs, réglages et limites sont enregistrés dans research/indicators/LAYOUT_AUDIT_V4.md.
Quant : VWAP/SD/sweeps 1m clôturés. Kestrel : rejets C8/C9 natifs 15s/5s et facteurs
GK/YZ/HAR décalés, sans VXN indisponible. Josh : port du cœur V36 confirmé 5m,
EX/EQ/delayed ; aucun signal provisoire ou ancré au passé avant sa confirmation.

**Le LIT manuel n’a pas d’historique d’ancres horodatées : son apport exact n’est pas mesuré.**
`lit_auto` est un challenger à ancre automatique ; ses résultats ne valident pas le LIT manuel.
Le code Refiner! est accessible mais l’instance affiche une erreur runtime ; elle n’a pas été modifiée.

Les ports utilisent des contrats réels non ajustés et réinitialisent les états au roll,
contrairement au continu B-ADJ du graphique. Pas de certification de parité numérique Pine.
Les versions de recherche 2026 sont rétrocalculées comme hypothèses, pas présentées comme
des indicateurs historiquement déployés. Les sources privées restent exclues de Git.

## Données et contrôles

28 284 993 barres natives 5s reconstruites depuis 88 883 458 lignes 1s du contrat
sélectionné causalement. Aucun groupe source chevauchant 2025 n’est lu. 4 130 instantanés
développement/validation ; 9 493 barres 5m réagrégées sur 35 séances concordent avec le cache précédent.
Ancres, labels, qualité et séances de validation identiques à 006 ; le contrôle 007 base
doit reproduire exactement les zones de 006 conditional_joint_mass.

Détections intermédiaires 2017–2024 : 59 936 Kestrel15s, 40 368 Kestrel5s,
1 281 Josh confirmé. Ces comptes ne sont pas des couvertures HOD/LOD.
Sur les jours de roll, la nouvelle série primaire ne contient pas son ancien historique
natif : les distances sont manquantes et les comptes sont des comptes **observés** dans
la série retenue, pas une preuve d’absence d’événements dans les données non conservées.
Les facteurs manquants sont remplacés par la médiane du train, avec drapeaux de manque.

## Méthodes distinctes

007 : quart des voisins, minimum60, fenêtre504, distances normalisées par IQR passé,
paires d’extrêmes conservées, rectangle conjoint au tick de largeur plafonnée.
008 : boosting mensuel conditionnel, fit et calibration chronologiques séparés,
résidus appariés hors fit ; mêmes caps. Le groupe market utilise prix, volume,
volatilité et jour de semaine, pour tester une autre piste que les trois familles portées.
Aucun modèle ne s’entraîne sur le label de sa séance de publication.

## Toutes les variantes

| Exp. | Heure NY | Variables | Cap | Prévisions | HOD | LOD | Joint | IC95 joint |
|---|---|---|---|---:|---:|---:|---:|---|
| 007 | 18h | base | W1 | 1550 | 25.34 % | 25.47 % | 9.74 % | [7.41 % ; 12.12 %] |
| 007 | 18h | base | W2 | 1550 | 11.28 % | 9.09 % | 1.03 % | [0.58 % ; 1.61 %] |
| 007 | 18h | quant | W1 | 1550 | 25.47 % | 25.60 % | 10.51 % | [8.25 % ; 12.70 %] |
| 007 | 18h | quant | W2 | 1550 | 10.96 % | 9.35 % | 1.55 % | [0.90 % ; 2.26 %] |
| 007 | 18h | kestrel | W1 | 1550 | 26.11 % | 25.40 % | 10.19 % | [7.93 % ; 12.38 %] |
| 007 | 18h | kestrel | W2 | 1550 | 11.41 % | 11.03 % | 2.32 % | [1.61 % ; 3.10 %] |
| 007 | 18h | josh | W1 | 1550 | 25.60 % | 26.69 % | 10.12 % | [7.93 % ; 12.38 %] |
| 007 | 18h | josh | W2 | 1550 | 11.61 % | 11.22 % | 1.87 % | [1.16 % ; 2.64 %] |
| 007 | 18h | lit_auto | W1 | 1550 | 25.21 % | 25.08 % | 9.48 % | [7.22 % ; 11.73 %] |
| 007 | 18h | lit_auto | W2 | 1550 | 11.93 % | 10.19 % | 2.19 % | [1.55 % ; 2.90 %] |
| 007 | 18h | all | W1 | 1550 | 24.44 % | 26.50 % | 10.06 % | [7.87 % ; 12.31 %] |
| 007 | 18h | all | W2 | 1550 | 9.99 % | 11.03 % | 1.61 % | [0.90 % ; 2.32 %] |
| 007 | 18h | minus_quant | W1 | 1550 | 25.40 % | 26.43 % | 9.67 % | [7.48 % ; 11.93 %] |
| 007 | 18h | minus_quant | W2 | 1550 | 11.28 % | 11.22 % | 1.87 % | [1.22 % ; 2.58 %] |
| 007 | 18h | minus_kestrel | W1 | 1550 | 25.21 % | 25.34 % | 10.06 % | [7.87 % ; 12.25 %] |
| 007 | 18h | minus_kestrel | W2 | 1550 | 10.51 % | 10.44 % | 1.87 % | [1.16 % ; 2.64 %] |
| 007 | 18h | minus_josh | W1 | 1550 | 26.18 % | 24.89 % | 10.32 % | [8.06 % ; 12.57 %] |
| 007 | 18h | minus_josh | W2 | 1550 | 12.44 % | 10.38 % | 2.19 % | [1.48 % ; 2.97 %] |
| 007 | 18h | minus_lit_auto | W1 | 1550 | 24.50 % | 26.56 % | 10.38 % | [8.12 % ; 12.70 %] |
| 007 | 18h | minus_lit_auto | W2 | 1550 | 10.70 % | 11.09 % | 1.87 % | [1.16 % ; 2.64 %] |
| 007 | 18h | market | W1 | 1550 | 24.50 % | 25.60 % | 9.74 % | [7.48 % ; 11.93 %] |
| 007 | 18h | market | W2 | 1550 | 11.67 % | 10.70 % | 1.93 % | [1.23 % ; 2.71 %] |
| 007 | 18h | all_market | W1 | 1550 | 24.95 % | 26.43 % | 10.12 % | [7.87 % ; 12.38 %] |
| 007 | 18h | all_market | W2 | 1550 | 10.64 % | 10.70 % | 1.81 % | [1.10 % ; 2.52 %] |
| 007 | 00h | base | W1 | 1545 | 35.59 % | 39.39 % | 15.41 % | [12.51 % ; 18.25 %] |
| 007 | 00h | base | W2 | 1545 | 19.41 % | 26.43 % | 4.84 % | [3.61 % ; 6.06 %] |
| 007 | 00h | quant | W1 | 1545 | 34.56 % | 39.14 % | 14.51 % | [11.61 % ; 17.54 %] |
| 007 | 00h | quant | W2 | 1545 | 18.83 % | 27.21 % | 3.87 % | [2.71 % ; 5.09 %] |
| 007 | 00h | kestrel | W1 | 1545 | 38.75 % | 39.52 % | 15.99 % | [12.96 % ; 19.15 %] |
| 007 | 00h | kestrel | W2 | 1545 | 21.47 % | 24.63 % | 4.51 % | [3.35 % ; 5.80 %] |
| 007 | 00h | josh | W1 | 1545 | 36.62 % | 41.26 % | 14.89 % | [12.06 % ; 17.86 %] |
| 007 | 00h | josh | W2 | 1545 | 20.18 % | 26.76 % | 3.48 % | [2.58 % ; 4.39 %] |
| 007 | 00h | lit_auto | W1 | 1545 | 35.40 % | 39.97 % | 14.70 % | [11.80 % ; 17.60 %] |
| 007 | 00h | lit_auto | W2 | 1545 | 19.99 % | 25.60 % | 3.61 % | [2.58 % ; 4.64 %] |
| 007 | 00h | all | W1 | 1545 | 37.52 % | 40.23 % | 14.83 % | [11.73 % ; 17.86 %] |
| 007 | 00h | all | W2 | 1545 | 22.37 % | 25.08 % | 4.71 % | [3.61 % ; 5.87 %] |
| 007 | 00h | minus_quant | W1 | 1545 | 36.94 % | 39.91 % | 14.57 % | [11.60 % ; 17.67 %] |
| 007 | 00h | minus_quant | W2 | 1545 | 22.11 % | 25.60 % | 4.32 % | [3.16 % ; 5.54 %] |
| 007 | 00h | minus_kestrel | W1 | 1545 | 37.59 % | 40.43 % | 15.09 % | [12.12 % ; 18.12 %] |
| 007 | 00h | minus_kestrel | W2 | 1545 | 20.37 % | 25.73 % | 3.29 % | [2.45 % ; 4.26 %] |
| 007 | 00h | minus_josh | W1 | 1545 | 38.04 % | 39.59 % | 16.05 % | [12.96 % ; 19.28 %] |
| 007 | 00h | minus_josh | W2 | 1545 | 21.08 % | 25.27 % | 3.93 % | [2.84 % ; 5.09 %] |
| 007 | 00h | minus_lit_auto | W1 | 1545 | 37.27 % | 39.59 % | 14.96 % | [12.06 % ; 18.05 %] |
| 007 | 00h | minus_lit_auto | W2 | 1545 | 22.37 % | 25.15 % | 4.32 % | [3.22 % ; 5.48 %] |
| 007 | 00h | market | W1 | 1545 | 35.59 % | 40.81 % | 15.34 % | [12.25 % ; 18.57 %] |
| 007 | 00h | market | W2 | 1545 | 20.25 % | 26.76 % | 4.13 % | [3.09 % ; 5.22 %] |
| 007 | 00h | all_market | W1 | 1545 | 37.27 % | 39.59 % | 14.57 % | [11.54 % ; 17.67 %] |
| 007 | 00h | all_market | W2 | 1545 | 21.92 % | 24.69 % | 4.19 % | [3.09 % ; 5.42 %] |
| 008 | 18h | base | W1 | 1550 | 25.27 % | 24.18 % | 9.35 % | [7.09 % ; 11.61 %] |
| 008 | 18h | base | W2 | 1550 | 11.54 % | 9.86 % | 1.29 % | [0.71 % ; 1.93 %] |
| 008 | 18h | market | W1 | 1550 | 25.73 % | 25.34 % | 9.93 % | [7.67 % ; 12.31 %] |
| 008 | 18h | market | W2 | 1550 | 11.86 % | 9.99 % | 2.13 % | [1.42 % ; 2.90 %] |
| 008 | 18h | all_market | W1 | 1550 | 24.44 % | 26.24 % | 9.80 % | [7.54 % ; 11.99 %] |
| 008 | 18h | all_market | W2 | 1550 | 12.19 % | 11.86 % | 1.61 % | [0.90 % ; 2.45 %] |
| 008 | 00h | base | W1 | 1545 | 36.23 % | 38.75 % | 15.80 % | [12.96 % ; 18.83 %] |
| 008 | 00h | base | W2 | 1545 | 19.79 % | 26.37 % | 4.84 % | [3.74 % ; 6.00 %] |
| 008 | 00h | market | W1 | 1545 | 35.65 % | 39.20 % | 15.99 % | [12.89 % ; 19.08 %] |
| 008 | 00h | market | W2 | 1545 | 18.83 % | 26.69 % | 4.19 % | [3.16 % ; 5.16 %] |
| 008 | 00h | all_market | W1 | 1545 | 34.69 % | 39.14 % | 15.86 % | [12.89 % ; 18.89 %] |
| 008 | 00h | all_market | W2 | 1545 | 19.21 % | 25.60 % | 4.32 % | [3.35 % ; 5.29 %] |

## Apport individuel et retrait de groupes — W1

Δ exprimés en points de pourcentage du score conjoint global. Les IC95 par blocs de10
ne corrigent pas les60 essais ; interprétation exploratoire seulement.

| Heure | Comparaison | Groupe/modèle | Δ joint (pp) | IC95 (pp) |
|---|---|---|---:|---|
| globex_open | 007 versus_base | quant | 0.77 | [-0.77 ; 2.26] |
| globex_open | 007 versus_base | kestrel | 0.45 | [-1.03 ; 1.93] |
| globex_open | 007 versus_base | josh | 0.39 | [-0.84 ; 1.68] |
| globex_open | 007 versus_base | lit_auto | -0.26 | [-1.61 ; 1.03] |
| globex_open | 007 versus_base | all | 0.32 | [-1.03 ; 1.68] |
| globex_open | 007 versus_base | market | 0.00 | [-1.42 ; 1.35] |
| globex_open | 007 all_minus_ablation | quant | 0.39 | [-0.77 ; 1.55] |
| globex_open | 007 all_minus_ablation | kestrel | 0.00 | [-0.97 ; 1.03] |
| globex_open | 007 all_minus_ablation | josh | -0.26 | [-1.48 ; 0.97] |
| globex_open | 007 all_minus_ablation | lit_auto | -0.32 | [-1.23 ; 0.58] |
| midnight | 007 versus_base | quant | -0.90 | [-2.13 ; 0.39] |
| midnight | 007 versus_base | kestrel | 0.58 | [-1.03 ; 2.06] |
| midnight | 007 versus_base | josh | -0.52 | [-1.87 ; 0.90] |
| midnight | 007 versus_base | lit_auto | -0.71 | [-2.00 ; 0.58] |
| midnight | 007 versus_base | all | -0.58 | [-2.13 ; 0.97] |
| midnight | 007 versus_base | market | -0.06 | [-1.48 ; 1.48] |
| midnight | 007 all_minus_ablation | quant | 0.26 | [-0.45 ; 0.97] |
| midnight | 007 all_minus_ablation | kestrel | -0.26 | [-1.42 ; 0.97] |
| midnight | 007 all_minus_ablation | josh | -1.23 | [-2.58 ; 0.06] |
| midnight | 007 all_minus_ablation | lit_auto | -0.13 | [-0.90 ; 0.71] |
| globex_open | 008 versus_base | market | 0.58 | [-0.84 ; 2.00] |
| midnight | 008 versus_base | market | 0.19 | [-1.42 ; 1.81] |

## Meilleurs résultats observés et robustesse annuelle

globex_open : EXP-20261124-007 / quant, joint **10.51 %**, IC95 [8.25 % ; 12.70 %].
Meilleur résultat006 : 9.99 % ; comparaison descriptive après sélection, pas preuve confirmatoire.

| Année | Séances | Prévisions | Joint |
|---|---:|---:|---:|
| 2019 | 258 | 258 | 31.01 % |
| 2020 | 259 | 259 | 9.27 % |
| 2021 | 259 | 259 | 7.34 % |
| 2022 | 258 | 258 | 3.49 % |
| 2023 | 258 | 258 | 7.75 % |
| 2024 | 259 | 258 | 4.25 % |

midnight : EXP-20261124-007 / minus_josh, joint **16.05 %**, IC95 [12.96 % ; 19.28 %].
Meilleur résultat006 : 15.80 % ; comparaison descriptive après sélection, pas preuve confirmatoire.

| Année | Séances | Prévisions | Joint |
|---|---:|---:|---:|
| 2019 | 258 | 257 | 46.12 % |
| 2020 | 259 | 255 | 17.37 % |
| 2021 | 259 | 259 | 11.97 % |
| 2022 | 258 | 258 | 1.94 % |
| 2023 | 258 | 258 | 13.18 % |
| 2024 | 259 | 258 | 5.79 % |

## Interprétation et travail restant

Le meilleur score est sélectionné sur une validation déjà consultée : il ne remplace pas
un test final indépendant. Aucun résultat de cette étape ne doit être annoncé comme une
réussite80% sans que sa métrique globale et son incertitude l’établissent effectivement.
Les journaux conservent les échecs, absences, labels inconnus, cutoffs des données,
dernière fin de train, dates de fit et taille de calibration. Test final toujours fermé.
La disponibilité reste 1550/1551 à18h et1545/1551 àminuit avec le proxy explicitement signalé.
Les23 cibles en quarantaine ne sont pas réparées par le machine learning.
Les60 essais et les ablations sont conservés ; les résultats moins bons ne sont pas masqués.
Les contraintes de largeur ne sont pas élargies pour rapprocher le score de80%.

Protocoles : docs/INDICATOR_ABLATION_V4_PROTOCOL.md ; manifests007/008 et indicator_features_v4.
Sources : [layout 🧊](https://www.tradingview.com/chart/XnoIZcf0/),
[indicators_TV](https://github.com/NQjohn/indicators_TV), [Kestrel](https://github.com/NQjohn/Kestrel),
[Josh](https://github.com/NQjohn/josh_hod_lod),
[Pine repainting](https://www.tradingview.com/pine-script-docs/concepts/repainting/),
[boosting officiel](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html).
