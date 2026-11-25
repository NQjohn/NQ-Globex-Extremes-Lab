# Extrêmes déjà formés, extensions et niveaux connus — bilan v7

Protocole gelé le24novembre2026 ; vérification et bilan finalisés le25novembre2026.

**48 variantes**, mêmes 1 551 séances de validation 2019–2024. Réserve finale NQ >=2025 fermée.
**W1=50 points totaux par zone et W2=50×ancre/27000 inchangés ; tick0,25 sans dépassement.**

## Ce que la distinction demandée révèle

Sur 1 528 séances avec cibles mesurables à minuit :

| État réalisé après minuit | Séances | Part |
|---|---:|---:|
| Les deux extrêmes étaient déjà formés | 6 | 0.39 % |
| Seul le HOD s’étend ensuite | 353 | 23.10 % |
| Seul le LOD s’étend ensuite | 240 | 15.71 % |
| Les deux s’étendent ensuite | 929 | 60.80 % |

Un extrême déjà formé peut être égalé plus tard. Le modèle ne connaît pas cet état
au cutoff : il en prédit la distribution. Les états réalisés servent seulement à évaluer.
À18h, la séance entière est future ; les distances restent signées, y compris un HOD
qui pourrait être sous la clôture précédente après un gap baissier.

## Variables et modèles effectivement testés

Variables de marché antérieures, forme du parcours fermé, âge des hauts/bas, volatilité
réalisée et semi-volatilités, efficacité, retours récents, occupation près des extrêmes.
Niveaux de jour/semaine/mois terminés et parties déjà connues des périodes en cours,
déviationsVWAP et distances de confluence. Périodes incertaines ou mélangeant des
contrats non ajustés : niveaux manquants, pas de saut de roll traité comme information.
À18h le parcours est celui de la dernière séance terminée ; àminuit celui18h–00h.

La capture Λ_σ(MD) inspire uniquement ces variables testables. Elle ne contient pas
de formule opérationnelle suffisante pour reproduire son algorithme. Son taux95%
d’exécution annoncé n’est pas une mesure vérifiée de couverture conjointe HOD/LOD.
Aucune hypothèse de ciblage institutionnel n’est présumée démontrée.

011 : contrôle de distances à l’ancre versus distributions d’extensions non négatives.
012 : forêts de distribution par feuilles, forêt avec résidus calibrés à18h, puis àminuit
mélanges explicites à4états par classifierboosting ou logit et sévérités conditionnelles.
Les probabilités sont corrigées sur une calibration chronologique séparée du fit du
classifier. La calibration marginale n’assure pas une calibration conditionnelle parfaite.

Les probabilités, sévérités, imputation et normalisation utilisent uniquement le passé terminé.
Le vrai état courant est attaché après la prédiction. La masse du rectangle prédictif
n’est pas une garantie de couverture réelle. Protocoles et paramètres gelés avant les scores.

## Meilleurs scores par contrainte de largeur

| Heure | Cap | Modèle | Joint |
|---|---|---|---:|
| globex_open | W1 | leaf_forest__path | 11.09 % |
| globex_open | W2 | residual_forest__market | 2.97 % |
| midnight | W1 | leaf_forest__liquidity | 17.09 % |
| midnight | W2 | anchor_neighbors__path | 4.45 % |

## Toutes les performances globales

| Heure | Méthode | Variables | Cap | HOD | LOD | Joint | IC95joint |
|---|---|---|---|---:|---:|---:|---|
| globex_open | extension_neighbors | market | W1 | 24.50 % | 25.47 % | 10.38 % | [8.19 % ; 12.51 %] |
| globex_open | extension_neighbors | market | W2 | 11.09 % | 11.93 % | 2.00 % | [1.29 % ; 2.77 %] |
| globex_open | extension_neighbors | path | W1 | 24.05 % | 25.34 % | 9.41 % | [7.22 % ; 11.67 %] |
| globex_open | extension_neighbors | path | W2 | 12.06 % | 11.15 % | 2.00 % | [1.35 % ; 2.77 %] |
| globex_open | extension_neighbors | liquidity | W1 | 22.89 % | 26.69 % | 9.16 % | [6.96 % ; 11.35 %] |
| globex_open | extension_neighbors | liquidity | W2 | 11.28 % | 12.06 % | 2.13 % | [1.42 % ; 2.90 %] |
| midnight | anchor_neighbors | market | W1 | 37.59 % | 40.04 % | 15.67 % | [12.64 % ; 18.76 %] |
| midnight | anchor_neighbors | market | W2 | 22.57 % | 24.50 % | 4.26 % | [3.22 % ; 5.35 %] |
| midnight | anchor_neighbors | path | W1 | 36.36 % | 39.72 % | 15.54 % | [12.51 % ; 18.57 %] |
| midnight | anchor_neighbors | path | W2 | 22.11 % | 25.85 % | 4.45 % | [3.29 % ; 5.67 %] |
| midnight | anchor_neighbors | liquidity | W1 | 35.78 % | 40.49 % | 14.38 % | [11.48 % ; 17.41 %] |
| midnight | anchor_neighbors | liquidity | W2 | 21.79 % | 28.24 % | 4.32 % | [3.22 % ; 5.42 %] |
| midnight | extension_neighbors | market | W1 | 31.91 % | 41.72 % | 15.47 % | [12.38 % ; 18.57 %] |
| midnight | extension_neighbors | market | W2 | 14.89 % | 28.63 % | 3.42 % | [2.45 % ; 4.45 %] |
| midnight | extension_neighbors | path | W1 | 31.01 % | 40.62 % | 14.64 % | [11.48 % ; 17.73 %] |
| midnight | extension_neighbors | path | W2 | 14.83 % | 27.40 % | 3.48 % | [2.51 % ; 4.51 %] |
| midnight | extension_neighbors | liquidity | W1 | 30.30 % | 43.71 % | 15.80 % | [12.83 % ; 18.83 %] |
| midnight | extension_neighbors | liquidity | W2 | 12.77 % | 28.56 % | 3.68 % | [2.71 % ; 4.71 %] |
| globex_open | leaf_forest | market | W1 | 24.05 % | 25.34 % | 10.12 % | [7.87 % ; 12.38 %] |
| globex_open | leaf_forest | market | W2 | 12.19 % | 10.83 % | 2.58 % | [1.81 % ; 3.42 %] |
| globex_open | leaf_forest | path | W1 | 24.82 % | 26.56 % | 11.09 % | [8.51 % ; 13.48 %] |
| globex_open | leaf_forest | path | W2 | 11.48 % | 12.19 % | 2.64 % | [1.87 % ; 3.48 %] |
| globex_open | leaf_forest | liquidity | W1 | 25.47 % | 25.40 % | 10.19 % | [7.87 % ; 12.57 %] |
| globex_open | leaf_forest | liquidity | W2 | 11.15 % | 11.48 % | 2.06 % | [1.35 % ; 2.84 %] |
| globex_open | residual_forest | market | W1 | 25.73 % | 25.66 % | 10.90 % | [8.70 % ; 13.15 %] |
| globex_open | residual_forest | market | W2 | 12.25 % | 11.80 % | 2.97 % | [2.13 % ; 3.80 %] |
| globex_open | residual_forest | path | W1 | 25.53 % | 26.05 % | 10.06 % | [7.93 % ; 12.25 %] |
| globex_open | residual_forest | path | W2 | 11.54 % | 9.99 % | 1.74 % | [1.10 % ; 2.45 %] |
| globex_open | residual_forest | liquidity | W1 | 26.24 % | 25.47 % | 10.77 % | [8.45 % ; 13.09 %] |
| globex_open | residual_forest | liquidity | W2 | 12.19 % | 11.61 % | 2.00 % | [1.29 % ; 2.77 %] |
| midnight | leaf_forest | market | W1 | 33.85 % | 43.00 % | 16.76 % | [13.67 % ; 19.92 %] |
| midnight | leaf_forest | market | W2 | 17.86 % | 28.24 % | 4.19 % | [3.16 % ; 5.22 %] |
| midnight | leaf_forest | path | W1 | 34.11 % | 43.07 % | 16.83 % | [13.60 % ; 19.99 %] |
| midnight | leaf_forest | path | W2 | 18.44 % | 28.24 % | 3.80 % | [2.77 % ; 4.90 %] |
| midnight | leaf_forest | liquidity | W1 | 34.30 % | 42.62 % | 17.09 % | [13.93 % ; 20.37 %] |
| midnight | leaf_forest | liquidity | W2 | 18.18 % | 27.98 % | 3.74 % | [2.77 % ; 4.84 %] |
| midnight | hurdle_forest | market | W1 | 34.30 % | 40.43 % | 15.41 % | [12.38 % ; 18.31 %] |
| midnight | hurdle_forest | market | W2 | 18.18 % | 25.21 % | 3.16 % | [2.26 % ; 4.13 %] |
| midnight | hurdle_forest | path | W1 | 32.62 % | 39.72 % | 14.64 % | [11.73 % ; 17.67 %] |
| midnight | hurdle_forest | path | W2 | 17.86 % | 25.53 % | 3.09 % | [2.26 % ; 3.93 %] |
| midnight | hurdle_forest | liquidity | W1 | 33.46 % | 41.07 % | 15.86 % | [12.70 % ; 19.02 %] |
| midnight | hurdle_forest | liquidity | W2 | 17.92 % | 26.31 % | 3.42 % | [2.58 % ; 4.32 %] |
| midnight | hurdle_logit_neighbors | market | W1 | 35.14 % | 40.68 % | 15.22 % | [12.18 % ; 18.25 %] |
| midnight | hurdle_logit_neighbors | market | W2 | 17.47 % | 27.85 % | 3.03 % | [2.19 % ; 3.87 %] |
| midnight | hurdle_logit_neighbors | path | W1 | 34.43 % | 41.13 % | 15.54 % | [12.64 % ; 18.57 %] |
| midnight | hurdle_logit_neighbors | path | W2 | 18.44 % | 25.98 % | 3.29 % | [2.51 % ; 4.13 %] |
| midnight | hurdle_logit_neighbors | liquidity | W1 | 33.33 % | 42.23 % | 14.89 % | [12.06 % ; 17.99 %] |
| midnight | hurdle_logit_neighbors | liquidity | W2 | 17.79 % | 27.72 % | 3.48 % | [2.58 % ; 4.45 %] |

Absences et 23cibles inconnues restent des échecs au score global.
Disponibilité attendue inchangée :1550/1551à18h,1545/1551àminuit ; proxy de volatilité signalé.

## Probabilités d’état à minuit — W1

Brier multiclasses et log-loss : plus bas est meilleur. Climatologie : fréquences
passées de chaque publication, pas fréquences calculées sur toute la validation.
Ces diagnostics utilisent les1 528cibles connues ; les23inconnues restent pénalisées au score global.
Les lignes W2 ont les mêmes probabilités et ne sont pas dupliquées dans ce tableau.

| Méthode | Variables | Brier | Brier climatologie | Log-loss | Exactitude de l’état |
|---|---|---:|---:|---:|---:|
| anchor_neighbors | market | 0.5235 | 0.5501 | 1.0802 | 62.37 % |
| anchor_neighbors | path | 0.5249 | 0.5501 | 1.1111 | 62.70 % |
| anchor_neighbors | liquidity | 0.5220 | 0.5501 | 1.1450 | 63.02 % |
| extension_neighbors | market | 0.5230 | 0.5501 | 0.9238 | 61.19 % |
| extension_neighbors | path | 0.5235 | 0.5501 | 0.9250 | 61.06 % |
| extension_neighbors | liquidity | 0.5344 | 0.5501 | 0.9640 | 60.86 % |
| leaf_forest | market | 0.5142 | 0.5501 | 0.8876 | 62.11 % |
| leaf_forest | path | 0.5133 | 0.5501 | 0.8869 | 62.11 % |
| leaf_forest | liquidity | 0.5164 | 0.5501 | 0.8908 | 61.91 % |
| hurdle_forest | market | 0.5372 | 0.5501 | 0.9308 | 59.69 % |
| hurdle_forest | path | 0.5501 | 0.5501 | 0.9480 | 58.38 % |
| hurdle_forest | liquidity | 0.5463 | 0.5501 | 0.9463 | 58.44 % |
| hurdle_logit_neighbors | market | 0.5131 | 0.5501 | 0.8927 | 61.78 % |
| hurdle_logit_neighbors | path | 0.5187 | 0.5501 | 0.9051 | 61.98 % |
| hurdle_logit_neighbors | liquidity | 0.5405 | 0.5501 | 0.9528 | 60.54 % |

## Comparaisons appariées — W1

Δ en points de pourcentage de couverture conjointe. IC par blocs10,2000répétitions ;
pas de correction de la sélection ou des essais multiples.

| Heure | Comparaison | Référence | Candidat | Δ(pp) | IC95(pp) |
|---|---|---|---|---:|---|
| globex_open | add_known_path | extension_neighbors__market | extension_neighbors__path | -0.97 | [-2.13 ; 0.19] |
| globex_open | add_known_period_levels | extension_neighbors__path | extension_neighbors__liquidity | -0.26 | [-1.55 ; 0.97] |
| midnight | add_known_path | anchor_neighbors__market | anchor_neighbors__path | -0.13 | [-1.29 ; 1.10] |
| midnight | add_known_period_levels | anchor_neighbors__path | anchor_neighbors__liquidity | -1.16 | [-2.71 ; 0.39] |
| midnight | extension_target_vs_anchor_target | anchor_neighbors__market | extension_neighbors__market | -0.19 | [-1.48 ; 1.16] |
| midnight | extension_target_vs_anchor_target | anchor_neighbors__path | extension_neighbors__path | -0.90 | [-2.32 ; 0.58] |
| midnight | add_known_path | extension_neighbors__market | extension_neighbors__path | -0.84 | [-2.00 ; 0.45] |
| midnight | extension_target_vs_anchor_target | anchor_neighbors__liquidity | extension_neighbors__liquidity | 1.42 | [-0.06 ; 2.97] |
| midnight | add_known_period_levels | extension_neighbors__path | extension_neighbors__liquidity | 1.16 | [-0.45 ; 2.77] |
| globex_open | model_vs_extension_neighbors | extension_neighbors__market | leaf_forest__market | -0.26 | [-1.61 ; 1.16] |
| globex_open | add_known_path | leaf_forest__market | leaf_forest__path | 0.97 | [-0.26 ; 2.19] |
| globex_open | model_vs_extension_neighbors | extension_neighbors__path | leaf_forest__path | 1.68 | [0.26 ; 3.09] |
| globex_open | add_known_period_levels | leaf_forest__path | leaf_forest__liquidity | -0.90 | [-1.87 ; 0.00] |
| globex_open | model_vs_extension_neighbors | extension_neighbors__liquidity | leaf_forest__liquidity | 1.03 | [-0.19 ; 2.19] |
| globex_open | model_vs_extension_neighbors | extension_neighbors__market | residual_forest__market | 0.52 | [-0.84 ; 1.87] |
| globex_open | add_known_path | residual_forest__market | residual_forest__path | -0.84 | [-2.19 ; 0.52] |
| globex_open | model_vs_extension_neighbors | extension_neighbors__path | residual_forest__path | 0.64 | [-0.90 ; 2.13] |
| globex_open | add_known_period_levels | residual_forest__path | residual_forest__liquidity | 0.71 | [-0.71 ; 2.19] |
| globex_open | model_vs_extension_neighbors | extension_neighbors__liquidity | residual_forest__liquidity | 1.61 | [0.06 ; 3.16] |
| midnight | model_vs_extension_neighbors | extension_neighbors__market | leaf_forest__market | 1.29 | [0.00 ; 2.65] |
| midnight | add_known_path | leaf_forest__market | leaf_forest__path | 0.06 | [-0.97 ; 1.16] |
| midnight | model_vs_extension_neighbors | extension_neighbors__path | leaf_forest__path | 2.19 | [0.39 ; 4.00] |
| midnight | add_known_period_levels | leaf_forest__path | leaf_forest__liquidity | 0.26 | [-0.84 ; 1.42] |
| midnight | model_vs_extension_neighbors | extension_neighbors__liquidity | leaf_forest__liquidity | 1.29 | [-0.32 ; 2.90] |
| midnight | model_vs_extension_neighbors | extension_neighbors__market | hurdle_forest__market | -0.06 | [-1.68 ; 1.48] |
| midnight | add_known_path | hurdle_forest__market | hurdle_forest__path | -0.77 | [-2.06 ; 0.39] |
| midnight | model_vs_extension_neighbors | extension_neighbors__path | hurdle_forest__path | 0.00 | [-1.61 ; 1.68] |
| midnight | add_known_period_levels | hurdle_forest__path | hurdle_forest__liquidity | 1.23 | [0.19 ; 2.32] |
| midnight | model_vs_extension_neighbors | extension_neighbors__liquidity | hurdle_forest__liquidity | 0.06 | [-1.55 ; 1.74] |
| midnight | model_vs_extension_neighbors | extension_neighbors__market | hurdle_logit_neighbors__market | -0.26 | [-1.74 ; 1.23] |
| midnight | add_known_path | hurdle_logit_neighbors__market | hurdle_logit_neighbors__path | 0.32 | [-0.84 ; 1.55] |
| midnight | model_vs_extension_neighbors | extension_neighbors__path | hurdle_logit_neighbors__path | 0.90 | [-0.84 ; 2.58] |
| midnight | add_known_period_levels | hurdle_logit_neighbors__path | hurdle_logit_neighbors__liquidity | -0.64 | [-2.26 ; 0.97] |
| midnight | model_vs_extension_neighbors | extension_neighbors__liquidity | hurdle_logit_neighbors__liquidity | -0.90 | [-2.32 ; 0.58] |
| globex_open | selected_previous_best_descriptive | quant | leaf_forest__path | 0.58 | [-0.90 ; 2.06] |
| midnight | selected_previous_best_descriptive | minus_josh | leaf_forest__liquidity | 1.03 | [-0.52 ; 2.58] |

## Meilleurs résultats observés et détail des extensions

**globex_open : leaf_forest__path, joint 11.09 %.**

| Année | Séances | Publications | Joint |
|---|---:|---:|---:|
| 2019 | 258 | 258 | 32.56 % |
| 2020 | 259 | 259 | 9.65 % |
| 2021 | 259 | 259 | 8.88 % |
| 2022 | 258 | 258 | 2.71 % |
| 2023 | 258 | 258 | 7.36 % |
| 2024 | 259 | 258 | 5.41 % |

**midnight : leaf_forest__liquidity, joint 17.09 %.**

| Année | Séances | Publications | Joint |
|---|---:|---:|---:|
| 2019 | 258 | 257 | 48.45 % |
| 2020 | 259 | 255 | 16.60 % |
| 2021 | 259 | 259 | 13.90 % |
| 2022 | 258 | 258 | 4.26 % |
| 2023 | 258 | 258 | 13.18 % |
| 2024 | 259 | 258 | 6.18 % |

| État réel | Séances | Joint conditionnel |
|---|---:|---:|
| Les deux extrêmes étaient déjà formés | 6 | 16.67 % |
| Seul le HOD s’étend ensuite | 353 | 22.38 % |
| Seul le LOD s’étend ensuite | 240 | 13.33 % |
| Les deux s’étendent ensuite | 929 | 16.47 % |

Couverture des seuls extrêmes futurs entre00h et clôture, métrique séparée : 9.93 %.
Elle ne remplace jamais la cible principale de toute la séance.
Ces zones visent la séance complète ; aucun second modèle n’est ici entraîné sur les extrêmes absolus future-only.

## Conclusion et limites

**Objectif de80% non atteint dans ce lot.**
La sélection du meilleur essai se fait sur une validation déjà consultée, pas sur le test final.
Les écarts aux meilleurs résultats précédents sont modestes et leurs IC appariés incluent zéro.
Le meilleur modèle minuit W1 atteint48,45%en2019 mais6,18%en2024 : forte dépendance au régime.
Cette comparaison annuelle est descriptive ; elle ne préjuge pas des résultats du test fermé.
Le calendrier des horaires exceptionnels, les23labels incertains et les vintagesIV
conservent les limites précédentes. Les variables manquantes ne suppriment pas les séances.
Disponibilité des barres supposée à leur clôture ; latence historique de diffusion non certifiée.
Causalité signifie ici disponibilité temporelle, pas preuve d’un mécanisme institutionnel.
L’état0, très rare, peut être absent du fit de certaines fenêtres ; aucune sévérité fictive
n’est créée pour un état sans exemple. Les probabilités ne sont pas une promesse de taux de réussite.
Aucun élargissement, aucun ordre de trading, aucune activation de production.

Vérification : 48journaux, 74448lignes,
74250publications ; métriques et probabilités recalculées,
hashes vérifiés, zéro dépassement de cap/tick ou cutoff. Réserve finale NQ non décodée.
L’incident d’export NumPy est tracé ; les8journaux18h repris ont gardé leurs empreintes.
La reprise de performance conserve aussi les12journaux18h des forêts, avec test numérique
d’équivalence de l’exécution à un thread avant/après optimisation.
Sources : capture utilisateur privée (hypothèse non vérifiée), contrats Databento locaux
avant2025, VXN/VIX antérieurs avec retard conservateur, documentation officielle scikit-learn.
Protocole : docs/EXTENSION_MODELS_V7_PROTOCOL.md. Les essais négatifs sont conservés.
