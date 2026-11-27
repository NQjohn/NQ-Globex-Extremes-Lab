# N14 — somme marginale sur scénarios Q01 inchangés

Choix gelés sur somme H+L2021–2023 :18h=control, minuit=marginal_sum. Aucun nouveau fit/source/feature : prévisions brutes, banques et paires Q01 exactement reproduites. Deux nouvelles évaluations, une par horaire, cumul40 (pas40études indépendantes).

| Heure/méthode2024 | HOD | LOD | Somme H+L | Au moinsun | Joint | Aucun | Strict conjoint | Prévisions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 18:00/control | 43/259 | 40/259 | 83 | 74/259 | 9/259 | 185/259 | 9/259 | 259/259 |
| 18:00/marginal_sum | 33/259 | 38/259 | 71 | 64/259 | 7/259 | 195/259 | 7/259 | 259/259 |
| 00:00/control | 59/259 | 63/259 | 122 | 111/259 | 11/259 | 148/259 | 5/259 | 258/259 |
| 00:00/marginal_sum | 72/259 | 73/259 | 145 | 136/259 | 9/259 | 123/259 | 4/259 | 258/259 |

Toutes259 séances conservées,247 cibles connues et12 inconnues échouant aux captures. Somme H+L =nombre de côtés capturés (0..2par jour), pas une probabilité ; au moinsun=H+L−joint. Aucun assemblage posthoc de meilleurs côtés2024. Les masses internes ne sont pas calibrées.

| Heure/méthode/côté | MAE / erreur signée moyenne | n erreur / manquants | Capture future / déjàformée / frontière |
|---|---:|---:|---:|
| 18:00/control/H | 102.17 / -55.28 | 247 / 12 | 43 / 0 / 0 |
| 18:00/control/L | 117.40 / 57.48 | 247 / 12 | 39 / 0 / 1 |
| 18:00/marginal_sum/H | 99.39 / -47.69 | 247 / 12 | 33 / 0 / 0 |
| 18:00/marginal_sum/L | 114.25 / 55.12 | 247 / 12 | 38 / 0 / 0 |
| 00:00/control/H | 91.33 / -26.40 | 247 / 12 | 39 / 20 / 0 |
| 00:00/control/L | 102.61 / 55.26 | 247 / 12 | 32 / 31 / 0 |
| 00:00/marginal_sum/H | 87.94 / -68.30 | 247 / 12 | 45 / 27 / 0 |
| 00:00/marginal_sum/L | 101.71 / 80.37 | 247 / 12 | 37 / 36 / 0 |

Erreurs en points sur cibles connues avec prévision. Contact du niveau et capture de l’extrême ne sont pas équivalents ; le gain d’un extrême déjàformé est reconnaissance, pas anticipation.

N14−Q01 apparié2024, IC blocs4semaines/2000/seed26011, sans correction adaptativité :
- 18:00/joint : -2/259 ; -0.77 pp, IC95[-2.79;+1.20].
- 18:00/strict : -2/259 ; -0.77 pp, IC95[-2.79;+1.20].
- 18:00/H : -10/259 ; -3.86 pp, IC95[-8.75;+0.38].
- 18:00/L : -2/259 ; -0.77 pp, IC95[-4.91;+3.45].
- 18:00/union : -10/259 ; -3.86 pp, IC95[-10.73;+2.29].
- 18:00/side_sum : -12/259 ; -4.63 côtés/100séances, IC95[-12.50;+2.33].
- 00:00/joint : -2/259 ; -0.77 pp, IC95[-4.17;+2.33].
- 00:00/strict : -1/259 ; -0.39 pp, IC95[-2.68;+1.92].
- 00:00/H : +13/259 ; +5.02 pp, IC95[+0.00;+9.85].
- 00:00/L : +10/259 ; +3.86 pp, IC95[-0.77;+8.11].
- 00:00/union : +25/259 ; +9.65 pp, IC95[+3.47;+16.22].
- 00:00/side_sum : +23/259 ; +8.88 côtés/100séances, IC95[+1.16;+16.54].

Objectif : maximiser la SOMME des masses marginales sous H>=L et bornes connues, sans supposer indépendance. Les probabilités d’intersection/union restent différentes. Q01 clamp le préfixe APRÈS son optimiseur conjoint ; N14 impose les bornes AVANT et emploie l’union de candidats des deux axes pour son départage exact. Même support/scénarios mais différence de domaine/tie/traitement physique divulguée, pas une attribution abstraite au seulobjectif.

Tests indépendants sur grille complète ticks et cas pondérés ; replay Q01, archives causalement clôturées et audit des nouveaux niveaux. Pas de nouveau modèle de densité, zéro fit, tolérance±20/tick.25 figées. Tous2017–2024 déjà consultés, pas de confiance live/activation/R2/caps modifiés. Test2025+ fermé. Le50%joint reste un cap ; un progrès d’un côté est nommé comme tel et doit garder son incertitude et sa temporalité.

Candidat00h conservé FIGÉ pour validation, contrôle18h conservé selon le choix sur2021–2023. Gain exploratoire sur union complète :136/259=52.51%vs111/259=42.86%, +9.65pp IC[+3.47;+16.22]. Somme :+23 captures de côtés, IC[+1.16;+16.54] côtés/100séances. Le joint baisse à9/259, contre11 : ceci ne constitue PAS50% conjoint. HOD72vs59, LOD73vs63 ; leurs IC individuels touchent/incluent0.

Premières occurrences futures vérifiées depuis chaque ligne : unionfuture78/259vs66/259, +4.63pp IC[−0.38;+9.34], donc aucun gain anticipatif robuste établi. Hfuture45vs39 et Lfuture37vs32. Seulement des captures déjàpassées :58vs45 ; jours mixtes (un côtépassé, un futur) :5vs6 ; deux côtésfuturs :4vs5. Ces effectifs ne confondent ni contact ni reconnaissance et anticipation.

Audit indépendant complet :4130 cas,3829 nouvelles sorties actives, replayQ01exact ; scénarios/donneurs/décisions/masses/captures reconstruits, écart maximal2.23e-16.71 tests passent. Les vérifications ne sont pas des gains de prévision et2024 n’est pas indépendant. Aucun nouveau réglage prévu avant l’étape de validation.
