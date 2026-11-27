# NQ N04 — non-linéarité à information constante

Développement exploratoire réutilisé2017–2024. Cible de recherche50% conjointe ; résultats ci-dessous, aucun déploiement.

## Protocole

[Protocole gelé](NQ_N04_PROTOCOL.md) : deux HistGradientBoostingRegressor à paramètres fixes, mêmes11variables path,252labels passés et résidus préquentiels que N03. Un seul fit par cible/publication pour les deux décisions point/résidus ; égalité des prévisions brutes vérifiée sur toutes les lignes. Deux horaires indépendants18h/00h NY ; cibles Globex complètes et zones±20, jamais déplacées. Aucun ajout de donnée ni de Kestrel.
2065séances,1977cibles connues au total ; 2024=259séances dont247cibles connues. Les12inconnues2024 et abstentions échouent au taux global. 22comparaisons locales cumulées, quatre nouvelles ; registre parallèle lu jusqu’à056. Test désigné2025+ fermé. 2024 déjà consulté ne constitue pas une validation indépendante.

## Contrôle2024 — mêmes259séances

| Horaire | Variante | Joint prix | Joint anticipé, IC95 descriptif | H / L capturés | Prévisions | Contacts niveaux H / L futurs |
|---|---|---:|---:|---:|---:|---:|
| 18:00 | median | 9/259 (3.47%) | 9/259 (3.47% ; 1.54%–5.66%) | 33 / 38 | 259/259 | 121 / 130 |
| 18:00 | kde_global | 10/259 (3.86%) | 10/259 (3.86% ; 1.57%–6.18%) | 46 / 33 | 259/259 | 144 / 134 |
| 18:00 | ridge_path_residual | 11/259 (4.25%) | 11/259 (4.25% ; 1.98%–6.54%) | 42 / 40 | 259/259 | 145 / 146 |
| 18:00 | hgb_point | 4/259 (1.54%) | 4/259 (1.54% ; 0.00%–3.10%) | 38 / 45 | 259/259 | 105 / 99 |
| 18:00 | hgb_residual (retenu N04) | 9/259 (3.47%) | 9/259 (3.47% ; 1.60%–5.28%) | 43 / 40 | 259/259 | 161 / 136 |
| 00:00 | median | 7/259 (2.70%) | 6/259 (2.32% ; 0.75%–4.31%) | 43 / 51 | 258/259 | 115 / 133 |
| 00:00 | kde_context | 5/259 (1.93%) | 4/259 (1.54% ; 0.38%–3.11%) | 75 / 82 | 258/259 | 175 / 181 |
| 00:00 | ridge_path_residual | 8/259 (3.09%) | 4/259 (1.54% ; 0.00%–3.41%) | 58 / 56 | 258/259 | 134 / 142 |
| 00:00 | hgb_point | 4/259 (1.54%) | 3/259 (1.16% ; 0.00%–2.40%) | 44 / 31 | 258/259 | 106 / 100 |
| 00:00 | hgb_residual (retenu N04) | 11/259 (4.25%) | 5/259 (1.93% ; 0.76%–3.24%) | 59 / 63 | 258/259 | 133 / 141 |

Contrôle principal : hgb_residual versus ridge_path_residual, information constante. N01/N02 changent aussi la représentation du modèle ; ce sont des repères historiques. Les marges H/L ne sont pas le taux conjoint. Les contacts OHLC5min après la bougie frontière ne garantissent aucun parcours exact de transactions.

## Validation, précision conditionnelle et géométrie

| Variante / heure | Validation strict /775 | Conditionnel prix / anticipé | Fréquence | Abstentions | C MAE / médiane | R MAE / médiane | Zones futures H / L |
|---|---:|---:|---:|---:|---:|---:|---:|
| 18:00/hgb_point | 27/775 | 1.54% / 1.54% | 100.00% | 0 | 96.57 / 68.50 | 102.14 / 76.50 | 130 / 126 |
| 18:00/hgb_residual | 28/775 | 3.47% / 3.47% | 100.00% | 0 | 99.36 / 68.50 | 130.65 / 87.00 | 180 / 160 |
| 00:00/hgb_point | 24/775 | 1.55% / 1.16% | 99.61% | 1 | 81.98 / 65.75 | 103.50 / 82.75 | 126 / 115 |
| 00:00/hgb_residual | 25/775 | 4.26% / 1.94% | 99.61% | 1 | 91.31 / 76.50 | 114.44 / 83.75 | 149 / 161 |

C/R en points, uniquement sur les cibles connues prévues (effectif geometry.n dans JSON). La précision conditionnelle utilise toutes les prévisions comme dénominateur. minuit garde la cible complète ; prix déjà réalisé, futur segment et première occurrence après publication sont séparés dans evaluation.json. Toutes les identités C/R sont vérifiées.

## Contrastes appariés du conjoint anticipé

- 18:00/hgb_point_minus_ridge_path_residual : -7cas/259, -2.70pp, IC95 [-5.79 ; +0.39].
- 18:00/hgb_point_minus_median : -5cas/259, -1.93pp, IC95 [-4.31 ; +0.38].
- 18:00/hgb_point_minus_kde_global : -6cas/259, -2.32pp, IC95 [-4.63 ; +0.00].
- 18:00/hgb_residual_minus_ridge_path_residual : -2cas/259, -0.77pp, IC95 [-3.08 ; +1.57].
- 18:00/hgb_residual_minus_median : +0cas/259, +0.00pp, IC95 [-2.33 ; +2.32].
- 18:00/hgb_residual_minus_kde_global : -1cas/259, -0.39pp, IC95 [-3.10 ; +2.34].
- 18:00/hgb_residual_minus_hgb_point : +5cas/259, +1.93pp, IC95 [-0.79 ; +4.60].
- 00:00/hgb_point_minus_ridge_path_residual : -1cas/259, -0.39pp, IC95 [-2.65 ; +1.61].
- 00:00/hgb_point_minus_median : -3cas/259, -1.16pp, IC95 [-3.49 ; +1.15].
- 00:00/hgb_point_minus_kde_context : -1cas/259, -0.39pp, IC95 [-2.33 ; +1.56].
- 00:00/hgb_residual_minus_ridge_path_residual : +1cas/259, +0.39pp, IC95 [-1.17 ; +1.98].
- 00:00/hgb_residual_minus_median : -1cas/259, -0.39pp, IC95 [-2.75 ; +1.89].
- 00:00/hgb_residual_minus_kde_context : +1cas/259, +0.39pp, IC95 [-1.18 ; +1.97].
- 00:00/hgb_residual_minus_hgb_point : +2cas/259, +0.77pp, IC95 [-0.77 ; +2.33].

IC descriptifs par blocs circulaires de quatre semaines,2000réplicats,seed26011 ; pas de correction pour multiplicité ou réutilisation du développement. Aucun nouveau réglage N04 après ces scores.

## Limites et suite

Les70exceptions calendaires restent non certifiées ;19séances ont des slots manquants, sans imputation. Trois barres pré18h atypiques et la latence réelle restent à résoudre. Contrats/rolls et conversions epoch identiques à N03, sans mélange de rendement entre contrats. L’audit de l’intactitude globale2025+ demeure incomplet, mais aucune ligne du test désigné n’a été décodée dans ces lots.
Voir [audit de disponibilité de l’ouverture](NQ_OPEN_AVAILABILITY_2026-11-26.md). ts_event OHLCV désigne le début d’un intervalle ; first_event ne prouve pas le premier tick reçu. Aucun remplacement de l’ancreclose ni encadrement artificiel de celle-ci. Les concentrations des résidus ne sont pas des probabilités live.
Suite : calibration chronologique sur prévisions archivées, fiabilité/fréquence sans soustraire les abstentions du taux global. Si N04 ne gagne pas, la prochaine hypothèse à auditer est une distribution jointe conditionnelle avec dispersion/asymétrie dépendant du contexte, au lieu d’une moyenne non linéaire plus banque de résidus globale. Dédupliquer les familles parallèles047/051 avant gel ; leurs résultats ne sont pas transposables directement. Pas de nouvelle grille d’arbres N04, ni recyclage aveugle du calendrier macro déjà testé sous052.

21tests N01–N04 passent ; contrôle projet reproductible ; cinq écarts R15 historiques toujours présents. Empreintes R2/alertes inchangées. Aucun indicateur activé.

## Confiance distincte des niveaux

[Diagnostic C01](NQ_C01_CALIBRATION_RESULTS.md) et [protocole de calibration](NQ_C01_CALIBRATION_PROTOCOL.md) enregistrés : prévisions antérieures clôturées seulement, courbes fiabilité/fréquence, aucun seuil sélectionné. Les deux niveaux diagnostiques ne portent aucune confiance live validée.

Conclusion du lot : N04 résiduel perd deux anticipations à18h face à N03 path, et en gagne une àminuit. Les deux IC appariés comprennent zéro ; aucun gain robuste établi. Cible50% non atteinte. Quatre essais N04 conservés, sans nouvelle grille. Les24tests N01–N04/C01 passent.
