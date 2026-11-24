# Audit résiduel et recherche conjointe — 24 novembre 2026

Validation chronologique 2019–2024 : **1 551 séances, dénominateur inchangé**.
**Aucun prix >=2025 décodé ou évalué. W1/W2 et contraintes de largeur inchangés.**

Les 32 variantes nouvelles terminées sont exploratoires. Aucun résultat ne valide une couverture de 80 %,
aucune promotion en production. Les expériences 001/002 restent conservées.

005, interrompue pour coût de calcul après une variante, est conservée comme lot partiel.
006 reprend les mêmes règles avec un calcul exact plus rapide, sans changement statistique.

## Ce que l’audit a réellement corrigé

Cinq des 18 cibles initiales sont réadmises : 2019-03-01, 2019-11-07,
2020-03-30/31 et 2020-04-01. La grille est complète et inclure ou exclure
les imprimés supplémentaires laisse exactement les mêmes extrema.
Le sixième cas invariant, 2020-06-30, reste sous embargo fournisseur.
Aucune barre fictive, interpolation, substitution de contrat ou translation de timestamp.

Les avis fournisseur ajoutent dix séances à la quarantaine : le total passe de **18 à 23**,
soit **1 528 cibles utilisables**. La qualité future des cibles ne décide pas de la publication.
Les dates en quarantaine restent des échecs dans les métriques globales conservatrices.

2019-02-27 : interruption Globex corroborée par les minutes TMPG de la Fed de New York
(7 mars 2019, note 3), avec reprise à 22h45. Le créneau sans imprimés coïncide ;
sans journal de statut NQ précis, les bornes du trou ne sont pas transformées en calendrier certifié.
Les trous de mars 2020 restent ambigus. Les 30/31 décembre 2024 restent partiels
à cause du groupe Parquet frontière volontairement non lu.

## Disponibilité et politique de volatilité

| Expérience | Politique | Prévisions 18h | Prévisions minuit | Cibles inconnues |
|---|---|---:|---:|---:|
| EXP-20261124-003 | ATR strict, reset si TR inconnu | 1451 | 1451 | 23 |
| EXP-20261124-004 | Proxy Wilder, maintien borné à 14 TR manquants | 1550 | 1545 | 23 |
| EXP-20261124-006 | Proxy Wilder, maintien borné à 14 TR manquants | 1550 | 1545 | 23 |

004 restaure des publications en conservant temporairement une échelle de volatilité connue.
**Ce proxy n’est pas l’ATR14 quotidien exact et ne répare aucune cible.**
003 est le contrôle strict ; 006 reprend les entrées de 004 avec deux modèles conjoints.
Le compteur d’âge est enregistré ; les ancres et le préfixe minuit restent contrôlés.

## Tous les résultats

| Expérience | Heure NY | Modèle | Cap | HOD | LOD | Joint | IC95 joint |
|---|---|---|---|---:|---:|---:|---|
| 003 | 18h | atr_half | W1 | 18.96 % | 18.05 % | 5.16 % | [3.61 % ; 6.64 %] |
| 003 | 18h | atr_half | W2 | 8.38 % | 9.41 % | 1.16 % | [0.64 % ; 1.74 %] |
| 003 | 18h | atr_median | W1 | 23.21 % | 21.08 % | 7.93 % | [6.13 % ; 9.80 %] |
| 003 | 18h | atr_median | W2 | 11.99 % | 9.54 % | 2.32 % | [1.55 % ; 3.16 %] |
| 003 | 18h | empirical_mass | W1 | 26.24 % | 25.98 % | 7.35 % | [5.16 % ; 9.54 %] |
| 003 | 18h | empirical_mass | W2 | 12.70 % | 11.99 % | 1.35 % | [0.77 % ; 2.00 %] |
| 003 | 00h | atr_half | W1 | 21.08 % | 20.76 % | 5.03 % | [3.48 % ; 6.58 %] |
| 003 | 00h | atr_half | W2 | 9.99 % | 10.19 % | 0.77 % | [0.32 % ; 1.23 %] |
| 003 | 00h | atr_median | W1 | 25.34 % | 26.24 % | 9.80 % | [7.54 % ; 11.99 %] |
| 003 | 00h | atr_median | W2 | 12.89 % | 12.51 % | 1.87 % | [1.23 % ; 2.58 %] |
| 003 | 00h | empirical_mass | W1 | 34.11 % | 35.98 % | 9.54 % | [7.35 % ; 11.86 %] |
| 003 | 00h | empirical_mass | W2 | 19.47 % | 21.60 % | 2.32 % | [1.55 % ; 3.09 %] |
| 004 | 18h | atr_half | W1 | 20.89 % | 19.54 % | 5.54 % | [4.00 % ; 7.09 %] |
| 004 | 18h | atr_half | W2 | 9.03 % | 9.74 % | 1.03 % | [0.52 % ; 1.55 %] |
| 004 | 18h | atr_median | W1 | 25.08 % | 22.95 % | 9.61 % | [7.61 % ; 11.54 %] |
| 004 | 18h | atr_median | W2 | 12.70 % | 10.57 % | 2.64 % | [1.81 % ; 3.48 %] |
| 004 | 18h | empirical_mass | W1 | 27.79 % | 27.92 % | 7.99 % | [5.80 % ; 10.32 %] |
| 004 | 18h | empirical_mass | W2 | 13.02 % | 12.70 % | 1.74 % | [1.03 % ; 2.51 %] |
| 004 | 00h | atr_half | W1 | 23.15 % | 22.50 % | 5.80 % | [4.19 % ; 7.42 %] |
| 004 | 00h | atr_half | W2 | 10.77 % | 11.09 % | 0.84 % | [0.39 % ; 1.35 %] |
| 004 | 00h | atr_median | W1 | 27.79 % | 29.34 % | 11.67 % | [9.03 % ; 14.25 %] |
| 004 | 00h | atr_median | W2 | 13.60 % | 14.25 % | 1.93 % | [1.23 % ; 2.65 %] |
| 004 | 00h | empirical_mass | W1 | 37.20 % | 39.52 % | 11.41 % | [8.77 % ; 14.12 %] |
| 004 | 00h | empirical_mass | W2 | 21.41 % | 24.18 % | 2.97 % | [2.06 % ; 3.87 %] |
| 006 | 18h | joint_clipped_mass | W1 | 23.60 % | 26.11 % | 9.99 % | [7.74 % ; 12.12 %] |
| 006 | 18h | joint_clipped_mass | W2 | 11.93 % | 10.83 % | 2.32 % | [1.55 % ; 3.10 %] |
| 006 | 18h | conditional_joint_mass | W1 | 25.34 % | 25.47 % | 9.74 % | [7.41 % ; 12.12 %] |
| 006 | 18h | conditional_joint_mass | W2 | 11.28 % | 9.09 % | 1.03 % | [0.58 % ; 1.61 %] |
| 006 | 00h | joint_clipped_mass | W1 | 35.78 % | 42.49 % | 15.80 % | [12.96 % ; 18.83 %] |
| 006 | 00h | joint_clipped_mass | W2 | 20.50 % | 28.88 % | 4.58 % | [3.48 % ; 5.80 %] |
| 006 | 00h | conditional_joint_mass | W1 | 35.59 % | 39.39 % | 15.41 % | [12.51 % ; 18.25 %] |
| 006 | 00h | conditional_joint_mass | W2 | 19.41 % | 26.43 % | 4.84 % | [3.61 % ; 6.06 %] |

## Comparaisons appariées

003→004 isole la politique de volatilité ; 004→006 compare les modèles sur les mêmes cibles.
Bootstrap circulaire par blocs de 10 séances, 2 000 répétitions. IC non corrigés pour essais multiples.

| Référence | Candidat | Heure | Cap | Δ joint en points de % | IC95 en points de % |
|---|---|---|---|---:|---|
| 003 atr_half | 004 atr_half | globex_open | W1 | 0.39 | [0.00 ; 0.90] |
| 003 atr_half | 004 atr_half | globex_open | W2 | -0.13 | [-0.39 ; 0.00] |
| 003 atr_median | 004 atr_median | globex_open | W1 | 1.68 | [0.64 ; 2.84] |
| 003 atr_median | 004 atr_median | globex_open | W2 | 0.32 | [0.06 ; 0.64] |
| 003 empirical_mass | 004 empirical_mass | globex_open | W1 | 0.64 | [-0.13 ; 1.68] |
| 003 empirical_mass | 004 empirical_mass | globex_open | W2 | 0.39 | [-0.06 ; 0.90] |
| 003 atr_half | 004 atr_half | midnight | W1 | 0.77 | [0.06 ; 1.68] |
| 003 atr_half | 004 atr_half | midnight | W2 | 0.06 | [0.00 ; 0.19] |
| 003 atr_median | 004 atr_median | midnight | W1 | 1.87 | [0.45 ; 3.68] |
| 003 atr_median | 004 atr_median | midnight | W2 | 0.06 | [-0.19 ; 0.32] |
| 003 empirical_mass | 004 empirical_mass | midnight | W1 | 1.87 | [0.58 ; 3.55] |
| 003 empirical_mass | 004 empirical_mass | midnight | W2 | 0.64 | [0.06 ; 1.29] |
| 004 empirical_mass | 006 joint_clipped_mass | globex_open | W1 | 2.00 | [0.32 ; 3.61] |
| 004 empirical_mass | 006 joint_clipped_mass | globex_open | W2 | 0.58 | [-0.39 ; 1.55] |
| 004 empirical_mass | 006 conditional_joint_mass | globex_open | W1 | 1.74 | [0.26 ; 3.22] |
| 004 empirical_mass | 006 conditional_joint_mass | globex_open | W2 | -0.71 | [-1.55 ; 0.06] |
| 004 empirical_mass | 006 joint_clipped_mass | midnight | W1 | 4.38 | [2.51 ; 6.25] |
| 004 empirical_mass | 006 joint_clipped_mass | midnight | W2 | 1.61 | [0.39 ; 2.90] |
| 004 empirical_mass | 006 conditional_joint_mass | midnight | W1 | 4.00 | [2.26 ; 5.67] |
| 004 empirical_mass | 006 conditional_joint_mass | midnight | W2 | 1.87 | [0.71 ; 3.03] |

## Incidents restant ouverts

Cibles en quarantaine : 2019-01-15, 2019-01-16, 2019-02-22, 2019-02-27, 2019-03-13, 2019-03-14, 2019-03-26, 2019-03-27, 2020-02-27, 2020-02-28, 2020-03-09, 2020-03-12, 2020-03-13, 2020-03-16, 2020-03-17, 2020-03-18, 2020-03-20, 2020-03-23, 2020-06-30, 2020-07-01, 2020-07-02, 2024-12-30, 2024-12-31.

Prévisions absentes globex_open : 2024-12-31.
Motifs : {"no_fresh_prior_same_contract_close": 1}.
Prévisions absentes midnight : 2019-02-27, 2020-03-16, 2020-03-17, 2020-03-23, 2020-07-01, 2024-12-31.
Motifs : {"midnight_prefix_incomplete": 6}.

Pour les trous restants, il manque des messages `status`/trades horodatés ou une
capture indépendante avant 2025. Les autres contrats du même fournisseur ne suffisent
pas à certifier l’absence de transactions du contrat choisi. Aucun téléchargement payant
ni réparation arbitraire n’a été effectué.

## Traçabilité et limites

La variante partielle 005 est reproduite exactement par 006 : mêmes 1 551 lignes,
mêmes zones et métadonnées après optimisation du calcul.
Protocoles : docs/RESIDUAL_AUDIT_V3_PROTOCOL.md et docs/JOINT_MASS_V1_PROTOCOL.md.
Les manifests portent les hashes des entrées et des journaux privés ; les prix ne sont pas redistribués.
Calendrier des jours fériés encore partiellement certifié ; ces résultats restent de recherche.
Les résultats de validation ont été vus : les meilleurs modèles ne constituent pas un test final indépendant.
Atteindre 80 % n’est ni garanti, ni un motif de modifier les zones ou de relâcher la qualité.

Sources : [Databento OHLCV](https://databento.com/docs/schemas/ohlcv),
[avis fournisseur](https://issues.databento.com/roadmap),
[minutes TMPG, 7 mars 2019](https://www.newyorkfed.org/medialibrary/Microsites/tmpg/files/Mar-2019-TMPG-Meeting-Minutes.pdf).
