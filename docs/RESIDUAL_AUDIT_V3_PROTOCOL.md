# Audit résiduel v3 — protocole avant nouveaux scores

Périmètre inchangé : développement 2017–2018, validation 2019–2024,
1 551 séances conservées. Test final >=2025 fermé, groupe frontière non décodé.
W1/W2, caps, ticks, trois modèles, fenêtres et bootstrap inchangés.

## Deux expériences distinctes

EXP-20261124-003 : correction de qualité des cibles, ATR strict conservé.
Une grille complète avec imprimés hors grille peut fournir des extrema robustes
si et seulement si TOUS les imprimés supplémentaires sont contenus entre le
minimum et le maximum de la grille. Inclure ou exclure ces imprimés donne alors
exactement les mêmes extrema. Ceci ne certifie pas leur horaire ni leur volume.
Aucun trou ne devient une transaction fictive ; aucun nouvel extrême n'est ignoré.
La règle est générale, appliquée à toutes les années avant calcul des scores.

Le fournisseur publie des dates de captures dégradées : 2017-11-13,
2019-01-15, 2019-02-22, 2019-03-13, 2019-03-26, 2020-02-27/28,
2020-06-30 et 2020-07-01. Sans identifiant de capture ni certificat de correction
du fichier local, embargo conservateur de toute cible dont la session intersecte
ces journées UTC, même si la grille est complète. Ce choix peut AUGMENTER le nombre
de cibles inconnues. Les dates restent au dénominateur et ne fournissent pas de
labels ni de TR. Ces avis sont des métadonnées rétrospectives de qualité, pas des
signaux prédictifs disponibles historiquement en direct.

EXP-20261124-004 : même correction, sensibilité opérationnelle séparée.
Au lieu de détruire tout l'état de volatilité après un TR inconnu, conserver
l'état précédent pendant au plus 14 séances consécutives sans TR valide,
puis invalider. À la reprise, incorporer seulement les TR valides, sans remplacer
les TR inconnus par zéro. C'est un **proxy Wilder sur observations valides**,
pas l'ATR14 quotidien exact. Âge et politique sont inscrits dans chaque journal.
Cette variante peut restaurer des publications ; elle ne répare aucune cible.
La limite 14 reprend la période déjà fixée, sans optimisation sur les scores.
L'ancre doit toujours être disponible et le préfixe minuit complet.

## Audit des 18 cas initiaux

Six cas sans trou mais avec imprimés hors grille ont des extrema invariants :
2019-03-01, 2019-11-07, 2020-03-30/31, 2020-04-01, 2020-06-30.
Le dernier reste sous embargo fournisseur. Les cinq autres peuvent être admis
sous réserve des limites générales de qualité et de calendrier déjà documentées.
2019-02-27 : trou compatible avec l'incident Globex, sans journal de statut
NQ primaire complet ; non réparé. Huit dates de mars 2020 avec trous restent
ambiguës entre absence de transaction, limite et perte de capture. Aucune
interpolation. 2020-07-01 : incident de capture fournisseur corroboré, non réparé.
2024-12-30/31 : cache tronqué par protection du test, non réparé.

## Sources primaires consultées le 24 novembre 2026

- Databento OHLCV : agrégation basée sur ts_recv, pas d'enregistrement sans trade.
  https://databento.com/docs/schemas/ohlcv
- Databento D-8743 : ts_recv avant ts_event jusqu'à 14 ms du 29 mars au 3 avril 2020.
  https://issues.databento.com/roadmap/glbxmdp3-ts-recv-earlier-than-ts-event-from-20200329-to-20200403
- Databento : anomalie d'environ 2,1 s le 30 juin 2020.
  https://issues.databento.com/roadmap/glbxmdp3-ts-recv-about-21-s-earlier-than-ts-event-on-2020-06-30
- Liste fournisseur de captures dégradées, notice Tessa Hollinger du 14 septembre 2023,
  retrouvée dans l'index du fournisseur (l'interface publique renvoie parfois au tableau général).
  https://issues.databento.com/b/6vrl98vl/feature-ideas/glbxmdp3-degraded-dates-prior-to-2024-12-09-can-have-stuck-orders
- CME règles historiques de limites et halts, sans journal exhaustif de statut NQ.
  https://www.cmegroup.com/notices/ser/2020/09/SER-8661.pdf

Aucune causalité de timestamp n'est affirmée à partir du seul rapprochement
des dates. Les extrema invariants sont une preuve arithmétique limitée aux
imprimés présents, pas une preuve d'absence de capture manquante dans un intervalle.
L'objectif 80 % ne justifie ni changement de dénominateur, ni élargissement,
ni arrêt sélectif d'expériences défavorables. Les résultats négatifs seront conservés.

Les colonnes du cache `first_event`/`last_event` sont les premiers/derniers
timestamps des barres OHLCV 1s sources, pas des timestamps de transactions
individuelles. Sans messages trades ts_event/ts_recv, aucun déplacement de 14 ms
ou 2,1 s ne peut être appliqué correctement ; le rapprochement fournisseur
explique une possibilité, pas une réparation certaine. L'activité d'autres
contrats du même fournisseur pendant les trous est un diagnostic, jamais une
preuve indépendante ni une permission de substituer leurs prix au contrat choisi.
