# Signed forecast-error diagnosis — v22

Diagnostic après clôture sur toutes les1551séances2019–2024. Aucune nouvelle prévision, zone déplacée ou largeur modifiée.
Seuils de régime : quartiles du seul log(ATR/prix) connu sur les séances closes avant2019.
Résidu signé = extrême réalisé moins centre publié, divisé par ATR disponible à publication.
Positif H signifie HOD au-dessus du centre ; négatif L signifie LOD en-dessous.
Les cohortes ne remplacent pas le taux global sur1551séances ; la classe0 ne contient que3séances.

## W1 — régimes observables à publication

| Cap | Régime connu | Séances | Joint % | Médiane résidu H/ATR | Médiane résidu L/ATR |
|---|---|---:|---:|---:|---:|
| W1 | 0 | 3 | 33.33 | -0.206 | -0.083 |
| W1 | 1 | 121 | 42.15 | +0.030 | +0.019 |
| W1 | 2 | 661 | 21.48 | +0.003 | -0.034 |
| W1 | 3 | 765 | 12.68 | -0.010 | -0.061 |
| W1 | unknown | 1 | 0.00 | n/a | n/a |

## W1 — catégories exhaustives

{'success': 291, 'high_only_miss': 421, 'low_only_miss': 301, 'both_miss': 515, 'missing_prediction': 6, 'uncertifiable_with_prediction': 17}

Directions des extrêmes manqués : {'high_below': 364, 'high_above': 572, 'low_below': 649, 'low_above': 167}.
Quantiles25/50/75/90 de la plus grande distance hors zone parmi les échecs mesurables, points : 40.50, 83.00, 151.25, 231.95.


## W2 — régimes observables à publication

| Cap | Régime connu | Séances | Joint % | Médiane résidu H/ATR | Médiane résidu L/ATR |
|---|---|---:|---:|---:|---:|
| W2 | 0 | 3 | 0.00 | -0.151 | -0.308 |
| W2 | 1 | 121 | 9.92 | +0.040 | -0.092 |
| W2 | 2 | 661 | 6.96 | +0.009 | -0.046 |
| W2 | 3 | 765 | 3.66 | -0.028 | -0.084 |
| W2 | unknown | 1 | 0.00 | n/a | n/a |

## W2 — catégories exhaustives

{'success': 86, 'high_only_miss': 424, 'low_only_miss': 254, 'both_miss': 764, 'missing_prediction': 6, 'uncertifiable_with_prediction': 17}

Directions des extrêmes manqués : {'high_below': 534, 'high_above': 654, 'low_below': 785, 'low_above': 233}.
Quantiles25/50/75/90 de la plus grande distance hors zone parmi les échecs mesurables, points : 39.75, 86.62, 154.31, 235.25.

Les directions et distances utilisent les résultats réalisés : elles ne sont pas disponibles pour choisir la prévision courante.
Les catégories sont disjointes : une cible non certifiable sans prévision est comptée dans missing_prediction.
Les23cibles inconnues et toutes absences restent pénalisées dans les métriques globales.
Aucune performance de correction rétrospective ni oracle n’est calculée. Validation déjà consultée ; aucun résultat indépendant.
La référence W2 conserve son hypothèse de délai natif60s sans réception historique certifiée.
