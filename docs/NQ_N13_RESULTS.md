# N13 — objectif direct de split, mêmes feuilles modales continues

Choix gelé conjoint sur775 séances2021–2023 : **control**. Joint : contrôle=46, MSE/modal=39, couverture/modal=26.2024 est du développement réutilisé, aucune validation indépendante.

| Méthode00h | Joint2024, IC95 | HOD | LOD | Au moinsun | Aucun | Strict conjoint | Prévisions |
|---|---:|---:|---:|---:|---:|---:|---:|
| control | 11/259 (4.25%, 1.92–6.82%) | 59 | 63 | 111 | 148 | 5 | 258/259 |
| l2_modal | 4/259 (1.54%, 0.38–2.73%) | 38 | 49 | 83 | 176 | 1 | 258/259 |
| coverage_modal | 8/259 (3.09%, 0.76–6.04%) | 32 | 59 | 83 | 176 | 3 | 258/259 |

247 cibles connues,12inconnues en échec ; abstentions également, aucune date supprimée. Le cap50%joint n’efface pas un éventuel progrès d’un côté. Métriques H/L supplémentaires demandées après gel : purement descriptives, aucune re-sélection/assemblage des meilleurs côtés2024.

| Méthode/côté2024 | n erreur / manquants | Erreur signée moyenne | MAE | Captures àpremière occurrence future / déjàformées / frontière |
|---|---:|---:|---:|---:|
| control/H | 247 / 12 | -26.40 | 91.33 | 39 / 20 / 0 |
| control/L | 247 / 12 | 55.26 | 102.61 | 32 / 31 / 0 |
| l2_modal/H | 247 / 12 | -13.99 | 103.61 | 26 / 12 / 0 |
| l2_modal/L | 247 / 12 | 56.55 | 109.33 | 25 / 24 / 0 |
| coverage_modal/H | 247 / 12 | -17.24 | 94.79 | 24 / 8 / 0 |
| coverage_modal/L | 247 / 12 | 68.13 | 103.89 | 34 / 25 / 0 |

Les erreurs sont en points seulement sur cibles connues avec prévision. Réduire une MAE n’est pas identique àplus de captures±20 ; contact du niveau n’est pas capture de l’extrême. Fréquences, quantiles et toutes cohortes dans evaluation.json.

Contrastes2024 appariés, blocs4semaines/2000/seed26011 ; non corrigés pour adaptativité :
- coverage_modal-l2_modal/price : +4/259, +1.54pp, IC95[-0.40;+3.95].
- coverage_modal-l2_modal/H : -6/259, -2.32pp, IC95[-6.23;+1.89].
- coverage_modal-l2_modal/L : +10/259, +3.86pp, IC95[-2.71;+10.55].
- coverage_modal-control/price : -3/259, -1.16pp, IC95[-3.82;+1.18].
- coverage_modal-control/H : -27/259, -10.42pp, IC95[-16.29;-5.10].
- coverage_modal-control/L : -4/259, -1.54pp, IC95[-8.27;+6.59].
- l2_modal-control/price : -7/259, -2.70pp, IC95[-5.14;-0.38].
- l2_modal-control/H : -21/259, -8.11pp, IC95[-15.33;-1.54].
- l2_modal-control/L : -14/259, -5.41pp, IC95[-11.03;+0.78].

Deux arbres, profondeur3/minfeuille40/pool252/fit mensuel, mêmes11features Q01 et mêmes représentants modaux CONTINUS. Seule la perte de split change : SSE des extensions normalisées contre gain du meilleur recouvrement conjoint. Un seuil médian par feature, pas de recherche supplémentaire. L’antécédent043 emploie un menu64 ;038 est L1, explicitement sans cette perte directe. Aucun apport de nouvelle information de marché revendiqué.

Chaque ligne admet sa propre tolérance20/D20_i ; pas de bande normalisée constante. Le représentant continu maximise exactement les rectangles d’apprentissage>=0, puis niveaux courants arrondis .25. Une capture continue est conservée par arrondi avec bornes sur ticks ; l’arrondi peut ajouter des captures, donc objectif continu conservateur pas argmax tick exact. Comptes de feuilles non calibrés.

Deux nouvelles méthodes, cumul38 ; Q01 contrôle historique et deux replays de qualité séparés. Tests mathématiques avant scores ; audit chrono/optima/splits/levels ensuite. Sources primaires et liens : NQ_PRIMARY_LITERATURE_REVIEW_2026-11-26.md. Aucun paramètre modifié après scores.18h reste Q01,9/259 en2024. Pas de50% acquis, test2025+fermé, R2/caps/production inchangés.

Audit indépendant :92 fits mensuels,1240 noeuds/712feuilles,4130 requêtes ; optima continus reconstruits par comptes triés de bornes, sans réutiliser le solveur de recouvrement. Splits/labels clos/contrôle Q01/niveaux/captures reproduits.66 tests passent. Aucun gain de prévision démontré par ces vérifications.

Bilan performance : coverage_modal reste sous Q01 sur joint,HOD,LOD et au moinsun. HOD MAE94.79vs91.33, LOD103.89vs102.61 : pas non plus de réduction moyenne d’erreur àretenir ici. Q01 au moinsun111/259 inclut reconnaissance du passé ; au moinsun àpremière occurrence future66/259 (39H+32L−5deuxfuturs), métrique descriptive déjà consultée.
