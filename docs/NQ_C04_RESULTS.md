# C04 — projection de jambes confirmées avant minuit

Deux décisions sans nouveau fit, coefficient propre−3,5 ;45évaluations locales cumulées. Tous les jours restent présents ; N14 inchangé comme contrôle/repli. Aucun2025/2026lu.

Validation2021–2023,775jours, côtés futurs capturés : {'baseline': 269, 'placebo': 252, 'projection': 270}. Choix gelé projection; projection admissible comme candidate exploratoire : True.

|2024réutilisé,259jours|H|L|Joint|Union|Hfutur|Lfutur|Unionfuture|
|---|---:|---:|---:|---:|---:|---:|---:|
|baseline|72|73|9|136|45|37|78|
|placebo|55|60|9|106|37|31|64|
|projection|70|71|8|133|45|36|76|

Les erreurs,contacts,caspassés/frontière,IC de chaque taux et contrastes appariés sont dans evaluation.json. Une somme future est un nombre de côtés par séance(0..2), pas une probabilité.

baseline : fréquence258/259,inconnues12,sélection0/1/2côtés{'0': 259, '1': 0, '2': 0},changements réels{'0': 259, '1': 0, '2': 0},replis invalides communs0. Erreurs{'H': {'n': 247, 'MAE': 87.93522267206478, 'signed_mean': -68.29757085020243}, 'L': {'n': 247, 'MAE': 101.71052631578948, 'signed_mean': 80.37044534412955}}.

placebo : fréquence258/259,inconnues12,sélection0/1/2côtés{'0': 88, '1': 171, '2': 0},changements réels{'0': 88, '1': 171, '2': 0},replis invalides communs0. Erreurs{'H': {'n': 247, 'MAE': 92.48987854251013, 'signed_mean': -44.86234817813765}, 'L': {'n': 247, 'MAE': 104.41497975708502, 'signed_mean': 58.29554655870445}}.

projection : fréquence258/259,inconnues12,sélection0/1/2côtés{'0': 112, '1': 147, '2': 0},changements réels{'0': 112, '1': 147, '2': 0},replis invalides communs0. Erreurs{'H': {'n': 247, 'MAE': 88.59817813765183, 'signed_mean': -71.47672064777328}, 'L': {'n': 247, 'MAE': 103.99392712550608, 'signed_mean': 84.74898785425101}}.

Projection moinsbaseline/joint :-1/259,-0.39points de pourcentage,IC95%[-1.89;+0.80].

Projection moinsbaseline/future_sum :-1/259,-0.39côtés/100séances,IC95%[-4.20;+3.17].

Projection moinsbaseline/future_union :-2/259,-0.77points de pourcentage,IC95%[-4.56;+2.79].

Projection moinsplacebo/joint :-1/259,-0.39points de pourcentage,IC95%[-2.30;+1.18].

Projection moinsplacebo/future_sum :+13/259,+5.02côtés/100séances,IC95%[+0.00;+9.85].

Projection moinsplacebo/future_union :+12/259,+4.63points de pourcentage,IC95%[-0.38;+9.45].

Le contraste ne prouve pas que toutes les projections échouent. Pas de réglage après résultats, pas de sélection des jambes gagnantes, pas de confiance calibrée ni de50%joint annoncé. Les effets de support et de participation sont distingués ; les deux méthodes peuvent largement copier N14.

## Clôture et portée

Aucun gain contreN14 :76/259=29,34%unionfuture contre78/259=30,12%; joint8/259=3,09%contre9/259=3,47%. Les IC des contrastes contreN14 incluent zéro. Le choix projection était gelé sur270contre269côtés futurs en validation ; cette avance infime ne devient pas une preuve. Ne pas promouvoir la règle ni optimiser un coefficient après ces résultats.

Audit indépendant en mode batch :2065préfixes/pivots,4130décisions et6195lignes de niveaux, contrôleN14 exact, flags de captures et de temporalité reconstruits depuis les cibles communes. Ce n’est pas une certification indépendante du fournisseur. Empreintes du gel vérifiées inchangées. Support détaillé par cohorte dans support_summary.json ;2024projection147jours avec un côté sélectionné,112sans, jamais deux ; placebo171/88. Les jours de repli restent dans tous les taux.

21tests ciblés PASS ; contrôle projet reproductible, banc exactR15 toujours5écarts historiques. Aucun2025/2026relu, aucune activationR2, aucune modification des zones±20points.45évaluations locales de niveaux exécutées ;N18ne compte pas car sans fit/score. Aucun workeractif. GitHub non retenté après refus automatique.
