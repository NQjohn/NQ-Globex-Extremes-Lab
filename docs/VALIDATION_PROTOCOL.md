# Protocole v1, enregistré avant nouveaux scores

## Expériences 011/012 — extrêmes formés et extensions

Protocole EXTENSION_MODELS_V7_PROTOCOL.md, modèle statistique gelé dans 7772e13
avant scores. Reprise d'export e3be522 et optimisation de gestion d'un thread
885e128 : aucune modification des paramètres statistiques. Journaux terminés
conservés et contrôlés par leurs hashes ; incidents tracés séparément.
Mêmes 1 551 séances, 23 cibles inconnues, caps W1/W2 et réserve finale fermée.
À minuit les quatre états réalisés sont joints après prédiction pour évaluation,
jamais comme variables. À 18h les deux distances futures restent signées.
Formation et sévérité sont mesurées séparément ; les cohortes d'état et les
probabilités de formation ne remplacent pas la couverture conjointe globale.
Les périodes jour/semaine/mois sont limitées aux données connues et au même
contrat pour les niveaux ; les niveaux de périodes incertaines restent manquants.
Les écarts aux anciens meilleurs scores sont descriptifs, sélection sur validation
déjà consultée et IC non corrigés des essais multiples. Vérification finale : 25 novembre 2026.

## Expériences007–010

007/008 : protocole INDICATOR_ABLATION_V4_PROTOCOL.md, commit a1195b7 avant scores.
009 : FEASIBLE_SUPPORT_V5_PROTOCOL.md, commit dbccd69 avant transformation/scoring.
010 : IMPLIED_VOLATILITY_V6_PROTOCOL.md, commit87b080c avant scores.
Toutes conservent1 551séances,23cibles inconnues pénalisées,W1/W2 inchangés.
Les anciens journaux ne sont jamais remplacés. La traduction des zones009 est
une nouvelle règle de publication connue au cutoff, pas un déplacement des
anciennes prévisions après publication. Aucun label futur dans la transformation.
Le contrôle007 reproduit exactement006conditional. Les102variantes comprennent
des transformations de prévisions corrélées : pas102études indépendantes.
Les facteurs de recherche hérités et les historiques FRED révisables gardent
leurs limites de provenance. Aucun test final NQ>=2025 libéré ou décodé.

## Amendements 003–005

Voir docs/RESIDUAL_AUDIT_V3_PROTOCOL.md (003/004, commit 51c21e7) et
docs/JOINT_MASS_V1_PROTOCOL.md (005, commit 228f60e), enregistrés avant leurs scores.
Les 1 551 séances et caps sont conservés. Les captures dégradées sont mises en
quarantaine rétrospective, sans suppression au dénominateur. Distinguer le contrôle
ATR strict du proxy à TR manquants ; aucun changement de largeur ni lecture finale.
005 utilise exclusivement le train passé pour les rectangles et le voisinage.

## Amendement v2, EXP-20261124-002

Le protocole v1 ci-dessous est conservé comme historique. Pour la relance v2,
`configs/calendar_rollovers_v2.json` et le calendrier ont été enregistrés dans le
commit `31b6b40` avant calcul des scores. Développement 2017–2018, validation
2019–2024, fenêtre passée de 504 exemples, minimum 60 ; mêmes trois baselines,
W1/W2 et caps inchangés. ATR14 continu entre rollovers, TR calculé sur le même
contrat, sélection du contrat par volume de la séance terminée précédente.
Les 1 551 séances sont fixées par calendrier avant scoring ; prévisions absentes
et cibles inconnues sont des échecs conservateurs au score global. La qualité
future de la cible ne décide jamais de la publication d'une prévision.
Les comparaisons appariées et leurs IC ne corrigent pas les essais multiples.
Aucune ligne de prix >=2025 décodée ; groupe parquet chevauchant la frontière
mis en quarantaine, avec pénalisation des données ainsi absentes fin 2024.
Voir le rapport v2 pour les limites du calendrier historique et les résultats.

Développement <=2018, validation chronologique 2019–2024, réserve finale >=2025.
La commande stricte interdit d'évaluer la réserve ; sa libération sera une étape
séparée après gel écrit du modèle. L'historique a été utilisé par d'autres projets :
la réserve n'est pas prétendue vierge au niveau de toutes les recherches du propriétaire.

Walk-forward expanding ; minimum 60 exemples train, sensibilité rolling 252/504 plus tard.
Même calendrier et mêmes sessions pour A/B et chaque baseline ; warmup et données
invalides ne sont jamais supprimés après le début d'évaluation enregistré.
Jour manquant = échec global ; vérité manquante = non mesurable et score conservateur
séparé, jamais succès. Documenter explicitement les exclusions techniques préannoncées.
HOD, LOD, joint, erreurs, largeurs et incidents ; bootstrap circulaire par blocs de
10 séances, graine 271828 ; sensibilité 5/20 à prévoir. CI95 non fourni si n<20.
Les IC conditionnels ne corrigent pas les essais multiples ni la mauvaise qualité des données.
Couverture 80% observée n'établit pas que la vraie couverture >=80%.

Expérience exploratoire initiale : données locales dérivées, calendrier nominal
18h–17h, jours ouvrés uniquement ; couvertures incomplètes pénalisées.
Ce calendrier est une hypothèse de diagnostic, PAS un calendrier CME vérifié.
Résultats exploratoires interdits dans le classement des modèles validés.
W1/W2 seulement ; aucune optimisation, aucune variation des caps pour chercher 80%.
ATR14 réinitialisé au rollover ; baselines .5ATR, médiane ATR, masse marginale.
Comparaison future minuit séparée, jamais substituée à la cible session complète.
