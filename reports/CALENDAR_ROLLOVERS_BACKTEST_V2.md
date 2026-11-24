# Audit CME/rollovers et backtests relancés — 24 novembre 2026

Développement2017–2018 ; validation2019–2024. **Aucun prix2025+ décodé ou évalué.**
Expérience `EXP-20261124-002`, code `31b6b40c31647e69c8d470ce4ac1616d14b00266`. Aucun paramètre de modèle ou cap optimisé.

## Disponibilité réellement restaurée

| Mesure | Étude initiale | Après audit |
|---|---:|---:|
| Journées au dénominateur | 1566 dates de semaine nominales | 1551 séances ouvertes |
| Prévisions18h | 319 | 1474 |
| Prévisionsminuit | 323 | 1473 |
| Prévisions18h manquantes | 1247 | 77 |
| Prévisionsminuit manquantes | 1243 | 78 |
| Cibles non certifiables | Confondues avec absences | 18, séparées et pénalisées |

15dates de fermeture complète ont été retirées avant scoring. Sur les1551séances
communes au calendrier corrigé, les absences passent de1232à77à18h et de1228à78àminuit.
Disponibilité :95,04%à18h et94,97%àminuit. Cela mesure la restauration des entrées,
pas une multiplication comparable de la qualité prédictive du modèle.

## Douze résultats, toutes les séances incluses

| Heure | Modèle | Cap | Prévisions | HOD | LOD | Joint | IC95joint |
|---|---|---|---:|---:|---:|---:|---|
| globex_open | atr_half | W1 | 1474/1551 | 19.54% | 18.25% | 5.29% | [3.74%, 6.83%] |
| globex_open | atr_half | W2 | 1474/1551 | 8.45% | 9.22% | 0.97% | [0.52%, 1.48%] |
| globex_open | atr_median | W1 | 1474/1551 | 23.66% | 21.08% | 8.38% | [6.64%, 10.32%] |
| globex_open | atr_median | W2 | 1474/1551 | 12.12% | 9.54% | 2.51% | [1.74%, 3.35%] |
| globex_open | empirical_mass | W1 | 1474/1551 | 26.89% | 26.43% | 7.61% | [5.54%, 9.67%] |
| globex_open | empirical_mass | W2 | 1474/1551 | 12.51% | 12.25% | 1.29% | [0.71%, 1.93%] |
| midnight | atr_half | W1 | 1473/1551 | 21.60% | 20.95% | 4.84% | [3.48%, 6.19%] |
| midnight | atr_half | W2 | 1473/1551 | 10.51% | 10.64% | 0.84% | [0.39%, 1.29%] |
| midnight | atr_median | W1 | 1473/1551 | 25.40% | 26.95% | 9.93% | [7.67%, 12.12%] |
| midnight | atr_median | W2 | 1473/1551 | 12.70% | 12.83% | 1.87% | [1.23%, 2.58%] |
| midnight | empirical_mass | W1 | 1473/1551 | 35.07% | 36.88% | 10.06% | [7.74%, 12.57%] |
| midnight | empirical_mass | W2 | 1473/1551 | 20.76% | 22.82% | 2.64% | [1.87%, 3.48%] |

Les journées sans prévision et les cibles inconnues restent des échecs dans ce
score conservateur global ; aucune séance défavorable n’est retirée. Les probabilités
ne sont pas calibrées. W1reste50points ; W2reste50×prix/27000, arrondi sans dépassement.
Le classement est celui de la validation, **pas celui du test final**.

## Comparaison appariée minuit moins18h

| Modèle | Cap | Différence joint | IC95différence |
|---|---|---:|---|
| atr_half | W1 | -0.45% | [-1.74%, +0.84%] |
| atr_half | W2 | -0.13% | [-0.77%, +0.52%] |
| atr_median | W1 | +1.55% | [-0.19%, +3.22%] |
| atr_median | W2 | -0.64% | [-1.55%, +0.19%] |
| empirical_mass | W1 | +2.45% | [+0.90%, +4.06%] |
| empirical_mass | W2 | +1.35% | [+0.45%, +2.32%] |

Bootstrap circulaire, blocs10séances,2000tirages, graine271828. Intervalles
conditionnels au protocole et sans correction des comparaisons multiples.
Ne pas confondre le meilleur de douze essais avec une supériorité robuste prouvée.

## Corrections et données utilisées

- Reconstruction indépendante de94680203imprimés1s NQ outrights ;873000barres5m, tous contrats.
- Calendrier : pause16h15–16h30NY avant28juin2021, supprimée après ; DST et horaires courts.
- TR calculé avec clôture précédente du même contrat ; état Wilder conservé lors du roll.
- Sélection du contrat au volume de la séance terminée précédente, gelée pour la journée.
-32rollovers audités2017–2024, dont24en validation ;30/32sans remise à zéro ATR.
- Aucun remplissage synthétique, aucun déplacement rétroactif des zones.
- Disponibilité des features indépendante de la complétude future de la cible.

## Absences résiduelles, sans masquage

Les18dates ci-dessous ont des cibles insuffisamment certifiées. Elles restent au
dénominateur. Le JSON RESIDUAL_CASES contient tous les horodatages des trous, sans prix bruts.

| Date | Slots absents | Imprimés hors segments | Classification |
|---|---:|---:|---|
| 2019-02-27 | 36 | 0 | unexplained_gap_requires_independent_feed_or_archive_metadata |
| 2019-03-01 | 0 | 1 | timestamp_boundary_records_require_market_status_audit |
| 2019-11-07 | 0 | 1 | timestamp_boundary_records_require_market_status_audit |
| 2020-03-09 | 4 | 0 | limit_state_or_MWCB_period_not_proven_vendor_loss |
| 2020-03-12 | 4 | 0 | limit_state_or_MWCB_period_not_proven_vendor_loss |
| 2020-03-13 | 1 | 0 | limit_state_or_MWCB_period_not_proven_vendor_loss |
| 2020-03-16 | 101 | 0 | limit_state_or_MWCB_period_not_proven_vendor_loss |
| 2020-03-17 | 26 | 0 | limit_state_or_MWCB_period_not_proven_vendor_loss |
| 2020-03-18 | 44 | 0 | limit_state_or_MWCB_period_not_proven_vendor_loss |
| 2020-03-20 | 1 | 0 | limit_state_or_MWCB_period_not_proven_vendor_loss |
| 2020-03-23 | 1 | 0 | limit_state_or_MWCB_period_not_proven_vendor_loss |
| 2020-03-30 | 0 | 1 | timestamp_boundary_records_require_market_status_audit |
| 2020-03-31 | 0 | 2 | timestamp_boundary_records_require_market_status_audit |
| 2020-04-01 | 0 | 1 | timestamp_boundary_records_require_market_status_audit |
| 2020-06-30 | 0 | 2 | timestamp_boundary_records_require_market_status_audit |
| 2020-07-01 | 24 | 0 | unexplained_gap_requires_independent_feed_or_archive_metadata |
| 2024-12-30 | 149 | 0 | preholdout_boundary_group_deliberately_unread |
| 2024-12-31 | 276 | 0 | preholdout_boundary_group_deliberately_unread |

Plusieurs absences de mars2020 correspondent à des états limite/circuit breakers connus ;
les seuls OHLCV ne distinguent pas une période sans transaction d’une perte fournisseur.
Les imprimés hors segments sont proches des bornes de pause/clôture. Ils ne sont ni
déplacés ni effacés de la source. Les TR incomplets réinitialisent encore l’échauffement
de14séances, ce qui explique l’essentiel des77/78absences de features restantes.

Le groupe Parquet1317chevauche2025 : il est laissé entièrement non lu. Les deux dernières
séances2024sont donc conservatrices et partielles. Ce choix garantit zéro décodage du test final.

## Limites et suites

Les règles régulières sont corroborées par CME ; les exceptions de fêtes n’ont pas toutes
leur archive annuelle officielle. Elles sont marquées non certifiées et font l’objet d’un
cohort reporting séparé dans le JSON. Pas de calendrier déclaré prêt pour la production.
Le volume passé et la clôture passée sont des baselines documentées ; le tick d’ouverture
n’est pas reconstruit à partir d’une bougie future. La période de développement est désormais
2017–2018 ; les historiques initiaux2010–2016ne sont pas exploités par ce nouveau cache.

**80%joint non atteint.** Aucun modèle activé. Prochaine étape : états de marché historiques
et métadonnées d’intégrité pour les cas résiduels ; toute admission moins conservatrice
sera une expérience séparée, préenregistrée. Aucun réglage ne sera choisi sur le test final.

## Tests et sauvegarde

32tests passent : ATR/rollover, sélection causale, DST, changement2021, fêtes, séparation
features/cibles et quarantaine du groupe Parquet chevauchant le holdout. Les journaux
de chaque prévision sont locaux, avec SHA256 versionnés. Les résultats001et ses incidents
restent inchangés. Les nouveaux résultats sont sauvegardés dans un commit distinct.

Méthode et sources : [auditv2](../docs/CALENDAR_ROLLOVER_AUDIT_V2.md).
Registre : `results/EXPERIMENT_REGISTRY.csv`.
