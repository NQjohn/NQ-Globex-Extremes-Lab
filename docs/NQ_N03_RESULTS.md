# NQ N03 — centre/amplitude et résidus préquentiels

Recherche exploratoire uniquement. Cible 50 % conjointe non présumée ; aucun déploiement.
2017–2024 réutilisé, 2024 ne constitue pas un test indépendant. Test désigné 2025+ fermé.

## Protocole et données

Voir [gel N03](NQ_N03_PROTOCOL.md). Deux protocoles indépendants 18h/00h NY, deux niveaux fixes, ±20 points chacun. Cible Globex complète aux deux horaires. Chaque abstention ou cible inconnue échoue au taux global.
2065 séances prévues, 1977 cibles connues ; 2024 : 259 séances dont 247 cibles connues. Calendrier, sélection des contrats et disponibilités identiques à N01, contrôlés séance par séance. Pas de prix 2025+ décodé.
Banques de résidus issues de prévisions antérieures, fit/standardisation sur labels déjà clôturés. Aucun LOO, aucune probabilité calibrée revendiquée. 18 comparaisons locales cumulées (8+4+6), registre parallèle consulté jusqu’à 055 ; leurs caps/périodes empêchent de comparer les taux bruts.

## Contrôle 2024 — mêmes 259 séances par ligne

| Heure | Variante | Conjoint prix | Conjoint anticipé (IC95 descriptif) | H / L | Prévisions | Contacts niveau H / L après publication |
|---|---|---:|---:|---:|---:|---:|
| 18:00 | median | 9/259 (3.47%) | 9/259 (3.47% ; 1.54%–5.66%) | 33 / 38 | 259/259 | 121 / 130 |
| 18:00 | kde_global | 10/259 (3.86%) | 10/259 (3.86% ; 1.57%–6.18%) | 46 / 33 | 259/259 | 144 / 134 |
| 18:00 | kde_context | 5/259 (1.93%) | 5/259 (1.93% ; 0.40%–3.46%) | 36 / 34 | 259/259 | 127 / 139 |
| 18:00 | ridge_point | 4/259 (1.54%) | 4/259 (1.54% ; 0.38%–3.08%) | 31 / 37 | 259/259 | 105 / 101 |
| 18:00 | ridge_residual | 7/259 (2.70%) | 7/259 (2.70% ; 1.15%–4.26%) | 42 / 32 | 259/259 | 156 / 134 |
| 18:00 | ridge_path_residual (retenu N03) | 11/259 (4.25%) | 11/259 (4.25% ; 1.98%–6.54%) | 42 / 40 | 259/259 | 145 / 146 |
| 00:00 | median | 7/259 (2.70%) | 6/259 (2.32% ; 0.75%–4.31%) | 43 / 51 | 258/259 | 115 / 133 |
| 00:00 | kde_global | 8/259 (3.09%) | 6/259 (2.32% ; 0.38%–4.60%) | 74 / 77 | 258/259 | 160 / 176 |
| 00:00 | kde_context | 5/259 (1.93%) | 4/259 (1.54% ; 0.38%–3.11%) | 75 / 82 | 258/259 | 175 / 181 |
| 00:00 | ridge_point | 4/259 (1.54%) | 4/259 (1.54% ; 0.38%–3.10%) | 30 / 37 | 258/259 | 104 / 103 |
| 00:00 | ridge_residual (retenu N03) | 6/259 (2.32%) | 4/259 (1.54% ; 0.00%–3.47%) | 59 / 60 | 258/259 | 140 / 134 |
| 00:00 | ridge_path_residual | 8/259 (3.09%) | 4/259 (1.54% ; 0.00%–3.41%) | 58 / 56 | 258/259 | 134 / 142 |

Les contacts sont compatibles avec les OHLC 5 min strictement après la bougie frontière ; ils ne prouvent pas le chemin exact des transactions. Capture des prix, première occurrence future et contact futur sont des métriques distinctes. À minuit, aucun crédit anticipatif pour un extrême déjà réalisé.

## Sélection chronologique et erreurs C/R

| Heure / variante | Validation 2021–2023 anticipé / 775 | 2024 C MAE / médiane | 2024 R MAE / médiane | Conditionnel prix / anticipé | Abstentions | Zones futures H / L |
|---|---:|---:|---:|---:|---:|---:|
| 18:00/ridge_point | 27/775 | 92.81 / 72.00 | 109.67 / 77.75 | 1.54% / 1.54% | 0 | 124 / 124 |
| 18:00/ridge_residual | 26/775 | 98.03 / 74.25 | 127.25 / 82.75 | 2.70% / 2.70% | 0 | 178 / 149 |
| 18:00/ridge_path_residual | 33/775 | 94.52 / 72.25 | 119.20 / 73.25 | 4.25% / 4.25% | 0 | 167 / 161 |
| 00:00/ridge_point | 21/775 | 81.58 / 67.25 | 99.15 / 75.75 | 1.55% / 1.55% | 1 | 116 / 121 |
| 00:00/ridge_residual | 24/775 | 94.68 / 81.12 | 120.60 / 82.00 | 2.33% / 1.55% | 1 | 162 / 153 |
| 00:00/ridge_path_residual | 23/775 | 94.60 / 83.25 | 123.87 / 89.25 | 3.10% / 1.55% | 1 | 160 / 159 |

Les erreurs sont en points et concernent les seules cibles connues avec prévision. La précision conditionnelle divise par les prévisions, pas par les seuls succès ni par les seules cibles connues. La fréquence est prévisions/259. Les IC par blocs circulaires de quatre semaines ne corrigent pas la multiplicité ou la réutilisation du développement.

## Diagnostic rétrospectif et limites

L’identité max(|erreur H|,|erreur L|)=|erreur C|+|erreur R|/2 est vérifiée sur toutes les sorties connues. Les contrefactuels « centre réel » / « amplitude réelle » du diagnostic N01/N02 utilisent le futur et ne sont pas des modèles accessibles.
Les niveaux ne sont pas forcés à encadrer une ancienne clôture à 18h : un gap peut placer toute la séance d’un côté. Le nombre de paires encadrant cette ancre figure dans evaluation.json. Pas de remplacement de l’ancre par open18h sans preuve de disponibilité du premier tick. Le parquet agrégé ne fournit ici qu’une disponibilité conservatrice bar_end pour chaque ligne ; la disponibilité composant par composant reste à auditer séparément.
Restent 70 exceptions calendaires non certifiées, trois barres pré18h atypiques, latence de réception réelle inconnue et audit d’intégrité du futur holdout à préciser. Ces limites ne sont ni imputées ni masquées. L’absence d’amélioration ne prouve aucune impossibilité universelle.

## Vérifications et suite

19 tests N01–N03 passent ; contrôle projet reproductible. Banc indépendant R15 : cinq écarts historiques toujours présents (trois manquants, deux supplémentaires). R2 et alertes inchangés, aucune activation.
Suite recommandée : auditer la disponibilité démontrable du premier prix de séance avant un protocole distinct à 18h. Puis étudier une représentation conditionnelle mieux informée, sans retuner N03 après ses scores, sans élargir les zones ni consommer le test final. Les trois variantes restent archivées, y compris les négatifs.

## Contrastes appariés et audit de l’ouverture

- N03 retenu moins 18:00/median : +0.77 point(s) de pourcentage, IC95 [-2.00 ; +3.80], différence de +2 cas sur259.
- N03 retenu moins 18:00/kde_global : +0.39 point(s) de pourcentage, IC95 [-3.49 ; +4.17], différence de +1 cas sur259.
- N03 retenu moins 00:00/median : -0.77 point(s) de pourcentage, IC95 [-3.80 ; +1.97], différence de -2 cas sur259.
- N03 retenu moins 00:00/kde_context : +0.00 point(s) de pourcentage, IC95 [-2.32 ; +2.39], différence de +0 cas sur259.

Tous ces intervalles comprennent zéro : aucun gain robuste établi. La ridge ponctuelle ne suffit pas ; le transport préquentiel et les quatre variables de trajet ne rapprochent pas le résultat de 50 %. Pas de nouvelle grille N03.

Audit du constructeur de données : open est le premier open d’un enregistrement OHLCV1s, first_event son horodatage minimal ; available_at reste bar_end et aucune réception composant par composant n’est enregistrée. Cela ne prouve pas la disponibilité du premier tick à18h. Aucun remplacement de l’ancreclose ; il faut une source de transactions/réceptions documentée pour ce protocole distinct. Empreinte du constructeur dans opening_availability_audit.json. R2/alertes vérifiés par empreintes, identiques au protocole protégé.
