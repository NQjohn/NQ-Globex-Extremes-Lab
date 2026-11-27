# NQ N08 — information weekday contre contrôle de dimension

Recherche exploratoire2017–2024 réutilisée, pas de test indépendant. Quatre évaluations nouvelles préannoncées, cumul32 ; deux replays N04 non ajoutés au compte. Les duplications observées restent explicites, jamais des confirmations indépendantes.

## Contraste gelé et causalité

[Protocole N08](NQ_N08_PROTOCOL.md) : contrôle N04 HGB résiduel11variables, blank13avec deux zéros, weekday13avec sin/cos de2*pi*d/7 de la DATE DE SÉANCE cible, lundi0. Pas de substitution par la date de publication : dimanche18h vise lundi. Aucun facteur macro/férié/mensuel, IV, nouvelle source ou combinaison N07/N05.
Antécédents connus : market_math/v8 hérite de weekday_sin/cos via build_indicator_features.py, période5et date de séance. N08 a préfixé période7, sans chercher un meilleur encodage. Aucun doublon exact de l’ablation locale13contreblank13 retrouvé, pas de nouveauté universelle revendiquée.
Paramètres HGB N04 et version réelle archivés, pool252/min60, banques résiduelles252/min60 distinctes, mêmes labels/dates/supports. Toutes les branches aux deux horaires prédites avant ajout des labels du jour. Prédictions brutes, features, résidus et horodatages archivés localement ; pas de résidu d’ajustement ou LOO.
NQ seul, deux horaires18h/00h indépendants, mêmes contrats/ancreclose/D20 et11colonnes de base. Deux niveaux fixes±20, largeur40, ticks0,25. Joint DE PRIX Globex complet primaire ; strict et retouches distincts. Sélection2021–2023, prioritécontrol11/blank13/weekday13 en égalité, choix gelés avant2024 déjà réutilisé. Test désigné2025+fermé.

## Toutes les259séances2024

| Heure | Branche | Prix conjoints, IC95 | Joint strict | H / L capturés | Prévisions | Contacts niveaux H / L futurs |
|---|---|---:|---:|---:|---:|---:|
| 18:00 | control11 | 9/259 (3.47% ; 1.60%–5.28%) | 9/259 (3.47%) | 43 / 40 | 259/259 | 161 / 136 |
| 18:00 | blank13 | 9/259 (3.47% ; 1.60%–5.28%) | 9/259 (3.47%) | 43 / 40 | 259/259 | 161 / 136 |
| 18:00 | weekday13 (retenu) | 4/259 (1.54% ; 0.00%–3.80%) | 4/259 (1.54%) | 32 / 34 | 259/259 | 139 / 166 |
| 00:00 | control11 (retenu) | 11/259 (4.25% ; 1.92%–6.82%) | 5/259 (1.93%) | 59 / 63 | 258/259 | 133 / 141 |
| 00:00 | blank13 | 11/259 (4.25% ; 1.92%–6.82%) | 5/259 (1.93%) | 59 / 63 | 258/259 | 133 / 141 |
| 00:00 | weekday13 | 9/259 (3.47% ; 1.16%–6.15%) | 5/259 (1.93%) | 53 / 55 | 258/259 | 138 / 132 |

247cibles connues2024,12inconnues. Inconnues et abstentions échouent au taux global, aucune date retirée. Les contacts OHLC5min ne sont pas des succès HOD/LOD ni une preuve du parcours exact des transactions.

## Validation, fréquence et géométrie

| Heure / branche | Validation prix /775 | Conditionnel prix / strict | Fréquence | C MAE / médiane | R MAE / médiane |
|---|---:|---:|---:|---:|---:|
| 18:00/control11 | 30/775 | 3.47% / 3.47% | 100.00% | 99.36 / 68.50 | 130.65 / 87.00 |
| 18:00/blank13 | 30/775 | 3.47% / 3.47% | 100.00% | 99.36 / 68.50 | 130.65 / 87.00 |
| 18:00/weekday13 | 32/775 | 1.54% / 1.54% | 100.00% | 99.16 / 74.12 | 128.15 / 84.75 |
| 00:00/control11 | 46/775 | 4.26% / 1.94% | 99.61% | 91.31 / 76.50 | 114.44 / 83.75 |
| 00:00/blank13 | 46/775 | 4.26% / 1.94% | 99.61% | 91.31 / 76.50 | 114.44 / 83.75 |
| 00:00/weekday13 | 39/775 | 3.49% / 1.94% | 99.61% | 96.14 / 84.88 | 116.30 / 84.50 |

C/R en points sur cibles connues avec prévision, effectifs geometry.n. Toutes les branches ont les mêmes statuts/fréquences ; diagnostics quotidiens distincts de confiance, qui reste non validée. Aucun score C01 appliqué au joint complet ou à ces modèles.

## Contrastes appariés2024

Principal : weekday13−blank13. Blank−control mesure les effets de dimension/ties/randomisation. Weekday−control seul ne suffit pas à attribuer un effet au calendrier.

- 18:00/weekday_minus_blank, price : -5cas/259, -1.93pp, IC95[-3.91;+0.00].
- 18:00/weekday_minus_blank, strict : -5cas/259, -1.93pp, IC95[-3.91;+0.00].
- 18:00/blank_minus_control, price : +0cas/259, +0.00pp, IC95[+0.00;+0.00].
- 18:00/blank_minus_control, strict : +0cas/259, +0.00pp, IC95[+0.00;+0.00].
- 18:00/weekday_minus_control, price : -5cas/259, -1.93pp, IC95[-3.91;+0.00].
- 18:00/weekday_minus_control, strict : -5cas/259, -1.93pp, IC95[-3.91;+0.00].
- 00:00/weekday_minus_blank, price : -2cas/259, -0.77pp, IC95[-3.04;+1.51].
- 00:00/weekday_minus_blank, strict : +0cas/259, +0.00pp, IC95[-1.57;+1.57].
- 00:00/blank_minus_control, price : +0cas/259, +0.00pp, IC95[+0.00;+0.00].
- 00:00/blank_minus_control, strict : +0cas/259, +0.00pp, IC95[+0.00;+0.00].
- 00:00/weekday_minus_control, price : -2cas/259, -0.77pp, IC95[-3.04;+1.51].
- 00:00/weekday_minus_control, strict : +0cas/259, +0.00pp, IC95[-1.57;+1.57].

IC descriptifs circulaires4semaines,2000réplicats,seed26011 ; sans correction de multiplicité, sélection ou réutilisation.

## Contrôle de dimension et audit

- 18:00 : 1979prévisions brutes comparées ; exactitude numérique totale=True, différence brute maximale=0, paires publiées changées=0. Duplication observée des publications=True ; ce n’est pas une confirmation indépendante.
- 00:00 : 1978prévisions brutes comparées ; exactitude numérique totale=True, différence brute maximale=0, paires publiées changées=0. Duplication observée des publications=True ; ce n’est pas une confirmation indépendante.

Audit de4130snapshots et7588résidus :11colonnes exactes, blank0exact, erreur maximale d’encodage0, erreur de résidu archivé0. 411publications dimanche18h visent lundi ; deux offsets DST UTC22/23contrôlés. Dates et labels des banques alignés, tout fit/support antérieur à publication, aucun label courant dans les entrées.
42tests N01–N08/C01 passent ; contrôle projet reproductible, cinq écarts historiques R15 persistent. R2/alertes identiques par empreintes ; aucune activation ou changement de cap.
Limites héritées :1977cibles connues sur2065séances prévues,70exceptions calendaires non certifiées,19séances à slots manquants, trois barres pré18h atypiques, réception réelle non mesurée et intégrité du périmètre holdout à préciser avant usage. Aucun prix2025+ décodé. Aucun gain de quelques dates ne démontre une stabilité ou50% ; cette famille sera close sans encodage ou facteur supplémentaire choisi après scores.

## Ensemble des2065séances — descriptif avec échauffement

| Heure / branche | Séances | Joint prix | Joint strict | Prévisions | Inconnues |
|---|---:|---:|---:|---:|---:|
| 18:00/control11 | 2065 | 187 (9.06%) | 178 (8.62%) | 1915 | 88 |
| 18:00/blank13 | 2065 | 187 (9.06%) | 178 (8.62%) | 1915 | 88 |
| 18:00/weekday13 | 2065 | 181 (8.77%) | 174 (8.43%) | 1915 | 88 |
| 00:00/control11 | 2065 | 290 (14.04%) | 160 (7.75%) | 1914 | 88 |
| 00:00/blank13 | 2065 | 290 (14.04%) | 160 (7.75%) | 1914 | 88 |
| 00:00/weekday13 | 2065 | 282 (13.66%) | 155 (7.51%) | 1914 | 88 |

Tous les jours prévus2017–2024, y compris échauffement/absences, sont conservés ici ; ce tableau ne remplace pas la sélection2021–2023 ou le contrôle2024. Les agrégats de chaque cohorte sont aussi archivés dans cohort_summaries.json.

## Temporalité et retouches

| Heure / branche | Prix conjoints | Deux premières occurrences futures | Au moins un extrême déjà formé | Frontière sans passé |
|---|---:|---:|---:|---:|
| 18:00/control11 | 9 | 9 | 0 | 0 |
| 18:00/blank13 | 9 | 9 | 0 | 0 |
| 18:00/weekday13 | 4 | 4 | 0 | 0 |
| 00:00/control11 | 11 | 5 | 6 | 0 |
| 00:00/blank13 | 11 | 5 | 6 | 0 |
| 00:00/weekday13 | 9 | 5 | 4 | 0 |

| Heure / branche | Centres déjà visités H / L | Centres contactés après H / L | Zones déjà visitées H / L | Zones avant ET après H / L | Zones sans compatibilité ultérieure, frontière incluse, séance certifiable H / L |
|---|---:|---:|---:|---:|---:|
| 18:00/control11 | 0 / 0 | 161 / 136 | 0 / 0 | 0 / 0 | 0 / 0 |
| 18:00/blank13 | 0 / 0 | 161 / 136 | 0 / 0 | 0 / 0 | 0 / 0 |
| 18:00/weekday13 | 0 / 0 | 139 / 166 | 0 / 0 | 0 / 0 | 0 / 0 |
| 00:00/control11 | 1 / 0 | 133 / 141 | 97 / 135 | 78 / 100 | 18 / 31 |
| 00:00/blank13 | 1 / 0 | 133 / 141 | 97 / 135 | 78 / 100 | 18 / 31 |
| 00:00/weekday13 | 6 / 0 | 138 / 132 | 120 / 119 | 102 / 90 | 17 / 26 |

Contacts compatibles avec les OHLC5min, pas preuve de trade au centre exact. Le post strict exclut la bougie de publication ; les cas frontières restent isolés. Une capture de prix déjà formé n’est pas une anticipation ; une absence sur des données incomplètes n’est pas une preuve de non-retour. Ces métriques ne sélectionnent aucun sous-groupe après coup.

## Décision du lot

- 18:00 : contraste principal weekday−blank = -5cas/259 (-1.93pp), IC95[-3.91;+0.00]. Choix geléweekday13 : 4captures complètes et4anticipations strictes/259.
- 00:00 : contraste principal weekday−blank = -2cas/259 (-0.77pp), IC95[-3.04;+1.51]. Choix gelécontrol11 : 11captures complètes et5anticipations strictes/259.
- Contrôle de dimension 18:00 : raw_exact=True, paires publiées changées=0. Duplication observée, pas de confirmation indépendante.
- Contrôle de dimension 00:00 : raw_exact=True, paires publiées changées=0. Duplication observée, pas de confirmation indépendante.

Les32évaluations préannoncées sont conservées dans le registre, y compris d’éventuelles duplications. Aucun choix n’est remplacé après lecture2024. Ni une petite hausse ni un intervalle descriptif favorable sur du développement réutilisé ne démontrent une stabilité ou une probabilité live de50%. Aucun autre encodage, facteur calendaire, filtre de confiance ou nouvel horaire n’est testé sous N08.

## Prochaine hypothèse distincte à auditer

- Erreurs de weekday13 à18:00, médianes : C=74.12points, R=84.75points (n=247).
- Erreurs de weekday13 à00:00, médianes : C=84.88points, R=84.50points (n=247).

L’identité de succès exige |erreurC|+|erreurR|/2<=20. Avant tout score N09, départager deux informations candidates par un diagnostic borné sur erreurs préquentielles N04 initiales/validation : semivariances des variations de clôtures connues et âges des high/low OBSERVÉS du préfixe00h. Les secondes doivent être recalculées depuis available_at de la dernière barre clôturée atteignant le préfixe ; jamais depuis c[first], qui concerne les extrêmes finaux. Les path_up/down_rv et path_age_high/low du laboratoire v8 sont des antécédents, pas une nouveauté universelle. Ne retenir qu’une famille après ce diagnostic, sans consulter2024 pour la départager ni la combiner rétrospectivement avec weekday. Aucun gain n’est présumé. Aucun réglage supplémentaire N08, aucune confiance C01 transplantée, test final fermé et aucune production.
