# N12 r1 — ponts conditionnés par un état terminal latent

Deux nouvelles règles àminuit, cumul36. Prior empirique des252 états terminaux clôturés, variance médiane20 connue, trajets de ponts futurs engendrés avec mêmes innovations/scénarios pour prior et posterior. Contrairement àN10, aucun scénario C/logR ou résidu du contrôle ne construit les prix. N12 ne prétend pas inventer les modèles browniens : le conditionnement terminal et sa mise à jour sont le contraste avec la loi àdrift nul déjà étudiée dans H-v8-law.

Le contrôle prior tient DÉJÀ compte du dernier prix P par le point de départ des ponts et des extrema connus par le support. Le contraste mesure seulement la repondération des états terminaux via la vraisemblance du déplacement du préfixe ; pas l’apport de toute l’information du préfixe.

Choix gelé avant2024 : **control**, sur toutes775 séances2021–2023 : contrôle=46, prior=41, posterior=35.2024 et le reste sont du développement réutilisé, aucune preuve indépendante.

| Méthode00h | Prix conjoints2024, IC95 | Strict | H / L | Prévisions | Générateur actif | Contacts futurs H / L | C / R MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| control | 11/259 (4.25%, 1.92–6.82%) | 5 | 59 / 63 | 258/259 | 0 | 133 / 141 | 91.31 / 114.44 |
| bridge_prior | 3/259 (1.16%, 0.00–2.32%) | 2 | 43 / 73 | 258/259 | 258 | 125 / 164 | 92.41 / 129.37 |
| bridge_posterior | 6/259 (2.32%, 1.13–3.79%) | 5 | 50 / 74 | 258/259 | 258 | 126 / 158 | 90.27 / 125.02 |

247 cibles connues2024,12inconnues en échec ; aucune séance retirée. Conditionnel et fréquence dans evaluation.json. Pas de confiance calibrée. Deux niveaux fixés une fois àminuit, largeur40/ticks.25,18h Q01 conservé séparément. IC appariés par blocs4semaines sans correction d’adaptativité :
- bridge_posterior-bridge_prior : +3/259, +1.16pp, IC95[+0.00;+2.65].
- bridge_posterior-control : -5/259, -1.93pp, IC95[-5.36;+1.52].
- bridge_prior-control : -8/259, -3.09pp, IC95[-6.02;-0.38].

Incident de source préservé : worker initial6dad55f possédait la garde de dernière barre mais pas le filtrage explicite de TOUS les blocs actifs pour Q. Aucune sélection/agrégation des scores initiaux consultée. Sorties initiales conservées invalides, source inchangée ; r1 séparée31005fa vérifie grille active unique complète et terminal attendu, n’ajoute aucun label sinon. Paramètres/hypothèse inchangés, pas deux nouvelles variantes ajoutées au compte pour corriger ce défaut.

Q ignore les différences de closes àtravers trous/pauses, ne crée pas d’imprimés. Les deux sources de label Y/Q sont toujours dans leur propre contrat et disponibles seulement après clôture. D20 Q01 inchangé, pas ATR. Une variance en slots actifs n’est pas une mesure prouvée de la vraie horloge du marché.

Limites du modèle : Gaussianité et endpoint latent sont hypothèses ; prior historique non stationnaire, un seul pont par donneur, extrêmes sur grille de closes5m et non extrema continus exacts. Pas de grille de seed/budget/variance/horloge après scores. Les trajectoires simulées sont des prédictions, pas des parcours OHLC inventés. Le test final2025+ reste fermé ; calendrier/latence et provenance fournisseur restent partiellement certifiés, pas d’activation ni de modification R2/caps. Aucun50% démontré.

Audit indépendant terminé :2065 contextes et4130 sorties reconstruites,1944 labels terminaux,0 grille terminale rejetée parmi les candidats Q01 admissibles ;68 barres hors blocs explicitement exclues de Q. Erreur maximale poids2.23e-16 et masse3.34e-16. Solveur rectangle et cas Q01 partagés ; grille/Y/Q/vraisemblance scipy/ponts reconstruits indépendamment.62 tests passent. Seed et masses journalisés dans une archive auxiliaire privée.

Temporalité2024 (prix/strict/avec au moins un extrême passé) : {'00:00/control': (11, 5, 6), '00:00/bridge_prior': (3, 2, 1), '00:00/bridge_posterior': (6, 5, 1)}
