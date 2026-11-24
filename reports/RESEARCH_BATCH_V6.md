# Indicateurs, autres sources et objectif de 80 % — bilan de recherche

Étude du 24 novembre 2026. **102 variantes terminées**, sur les mêmes **1 551 séances 2019–2024**.
**Réserve finale NQ>=2025 non décodée et non évaluée. Contraintes de largeur inchangées.**
W1=50 points totaux par zone ; W2=50×ancre/27000 ; tick0,25 sans dépassement.
Aucune zone ancienne réécrite. Toutes les nouvelles règles sont enregistrées avant leur scoring.

## Meilleurs résultats observés

| Heure NY | Cap | Expérience / modèle | Prévisions | HOD | LOD | Joint | IC95 joint |
|---|---|---|---:|---:|---:|---:|---|
| globex_open | W1 | 007 / quant | 1550 | 25.47 % | 25.60 % | **10.51 %** | [8.25 % ; 12.70 %] |
| globex_open | W2 | 007 / kestrel | 1550 | 11.41 % | 11.03 % | **2.32 %** | [1.61 % ; 3.10 %] |
| midnight | W1 | 007 / minus_josh | 1545 | 38.04 % | 39.59 % | **16.05 %** | [12.96 % ; 19.28 %] |
| midnight | W2 | 009 / 007_base | 1545 | 20.05 % | 26.43 % | **5.16 %** | [3.87 % ; 6.45 %] |

**Les80 % ne sont pas atteints. Aucun modèle de production validé.**

Le meilleur résultat est sélectionné sur une validation consultée ; son IC ne corrige pas
la sélection et les essais multiples. Il ne constitue pas une performance finale indépendante.

## Apport des familles de référence

Les quatre pistes ont été inspectées dans GitHub et le modèle 🧊, avec les identités et
paramètres réellement accessibles. Quant et Kestrel montrent de petits écarts positifs
dans certaines configurations, mais les IC des apports individuels W1 englobent zéro.
Josh et le challenger autoLIT ne démontrent pas de gain robuste. Réunir les groupes
n’apporte pas de progression nette vers80 %. Il ne s’agit pas d’une preuve d’inutilité universelle.

**LIT manuel : apport exact non mesurable sans journal historique des ancres.**
Le challenger autoLIT est identifié séparément. Les ports Kestrel/Josh sont des versions
de recherche sur contrats non ajustés, pas une certification de parité des originaux ou de B-ADJ.

## Autres pistes effectivement testées

- Prix/volume/volatilité/jour de semaine, avec voisinage conjoint et boosting mensuel.
- Fit et calibration des résidus séparés chronologiquement pour le boosting.
- Placement sur le support possible à minuit, avant publication ;34 variantes dont un modèle
  direct sans indicateur, basé seulement sur les extrêmes des six heures déjà réalisées.
- VXN/VIX CBOE via FRED, décalés de deux dates ouvrées à18hNY ; huit variantes externes.
  Les comparaisons ci-dessous isolent l’IV du changement de placement.

| Heure | Cap | Ajout IV à | Δ conjoint (pp) | IC95 (pp) |
|---|---|---|---:|---|
| globex_open | W1 | market | 0.64 | [-0.45 ; 1.74] |
| globex_open | W2 | market | 0.06 | [-0.64 ; 0.84] |
| globex_open | W1 | all_market | -1.48 | [-2.71 ; -0.39] |
| globex_open | W2 | all_market | 0.32 | [-0.32 ; 1.03] |
| midnight | W1 | 007_market | 0.06 | [-1.35 ; 1.42] |
| midnight | W2 | 007_market | -0.13 | [-1.23 ; 0.90] |
| midnight | W1 | 007_all_market | 0.39 | [-0.71 ; 1.55] |
| midnight | W2 | 007_all_market | 0.00 | [-0.84 ; 0.90] |

Les séries FRED sont historiques et sujettes à révision : le délai conservateur ne
remplace pas des vintages et des horodatages historiques de diffusion certifiés.
Le serveur a ignoré la borne de dates demandée ; seules les lignes2016–2024 ont été
conservées avant parsing numérique, sans intégrer les autres valeurs au modèle.

## Qualité des données et limite de la réparation seule

Disponibilité1550/1551 à 18h et1545/1551 à minuit, avec proxy de volatilité explicite
distinct de l’ATR14 quotidien exact. Les23 cibles incertaines restent pénalisées.
Le manque de labels n’explique donc qu’une petite partie de l’écart à80 %.

À globex_open, si les 23 cas inconnus/absents du journal fixe devenaient tous des succès, le maximum serait 11.99 %.
À midnight, si les 23 cas inconnus/absents du journal fixe devenaient tous des succès, le maximum serait 17.54 %.
Ce calcul est un diagnostic contrefactuel des journaux fixes, pas une nouvelle performance
mesurée ni une borne sur tous les futurs modèles. Une nouvelle méthode réentraînée peut
changer d’autres prédictions ; la réparation des seuls cas ouverts ne suffit pas au modèle actuel.

## Vérification

102 journaux, 158202 lignes et 157760 publications vérifiées.
Hashes et recomputation des métriques réussis ; zéro dépassement de cap, zéro erreur de tick.
Contrôle007 identique aux zones006conditional, aucune perte de succès compatible par
le placement009. Les53 tests passent, dont disponibilité, confirmation retardée, causalité,
agrégation, calendrier, frontière finale et distinction fit/calibration.

## Suites de recherche justifiées

Les versions testées ne valident pas80 %. Il reste à rechercher une information prédictive
supplémentaire : distributions conditionnelles et modèles séparant extrêmes déjà formés
et extensions futures, données externes avec disponibilité historique certifiée, événements
macro annoncés et validation prospective. Ces pistes ne justifient aucun élargissement de
zone ni ouverture anticipée du test final. La mission de performance reste ouverte.

Rapports détaillés : [ablations](INDICATOR_ABLATIONS_V4.md), [support possible](FEASIBLE_SUPPORT_V5.md).
Protocoles : docs/INDICATOR_ABLATION_V4_PROTOCOL.md, docs/FEASIBLE_SUPPORT_V5_PROTOCOL.md,
docs/IMPLIED_VOLATILITY_V6_PROTOCOL.md. Tous les essais négatifs restent dans le registre.

Sources : [indicators_TV](https://github.com/NQjohn/indicators_TV), [Kestrel](https://github.com/NQjohn/Kestrel),
[Josh](https://github.com/NQjohn/josh_hod_lod), [layout 🧊](https://www.tradingview.com/chart/XnoIZcf0/),
[CBOE VXN via FRED](https://fred.stlouisfed.org/series/VXNCLS),
[CBOE VIX via FRED](https://fred.stlouisfed.org/series/VIXCLS). Données brutes privées non redistribuées.
