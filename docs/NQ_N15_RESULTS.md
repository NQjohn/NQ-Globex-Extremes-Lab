# N15 : préférence pour les extensions de scénarios

Une seule nouvelle décision àminuit, sans nouveau fit/source. 41comparaisons locales cumulées ; contrôles rejoués. Même support Q01, mêmes poids et niveaux ±20points. Les atomes au préfixe donnent zéro payoff, sans renormalisation. Les prix2026 ne sont pas lus/retestés. La piste est adaptative après2024 et le testN14 2026 connu.

Sélection2021–2023,775séances, nombre de côtés capturés dont première occurrence strictementfuture : control=241, marginal_sum=269, extension_sum=287. Choix gelé **extension_sum**.

| Minuit,2024réutilisé | HOD | LOD | Joint | Union complète | Hfuture | Lfuture | Unionfuture |
|---|---:|---:|---:|---:|---:|---:|---:|
| control | 59/259 | 63/259 | 11/259 | 111/259 | 39/259 | 32/259 | 66/259 |
| marginal_sum | 72/259 | 73/259 | 9/259 | 136/259 | 45/259 | 37/259 | 78/259 |
| extension_sum | 45/259 | 37/259 | 7/259 | 75/259 | 40/259 | 36/259 | 70/259 |

Abstentions et cibles inconnues en échec, mêmes259séances. Les scénarios dépassant le préfixe ne connaissent pas le vrai futur ; une extension peut tomber dans la bougie frontière, distincte de la première occurrence strictement après publication. Masse interne non calibrée. Aucun réglage ultérieur ni activation.

- N15 moins control/H : -14/259, -5.41 pp, IC descriptif [-12.02;+1.14] pp.
- N15 moins control/L : -26/259, -10.04 pp, IC descriptif [-15.00;-5.43] pp.
- N15 moins control/joint : -4/259, -1.54 pp, IC descriptif [-4.38;+1.20] pp.
- N15 moins control/union : -36/259, -13.90 pp, IC descriptif [-20.45;-7.17] pp.
- N15 moins control/future_sum : +5/259, +1.93 pp, IC descriptif [-4.62;+8.46] pp.
- N15 moins control/future_union : +4/259, +1.54 pp, IC descriptif [-3.82;+7.09] pp.
- N15 moins control/strict_joint : +1/259, +0.39 pp, IC descriptif [-1.89;+2.66] pp.
- N15 moins marginal_sum/H : -27/259, -10.42 pp, IC descriptif [-14.77;-6.54] pp.
- N15 moins marginal_sum/L : -36/259, -13.90 pp, IC descriptif [-18.61;-9.41] pp.
- N15 moins marginal_sum/joint : -2/259, -0.77 pp, IC descriptif [-2.64;+0.78] pp.
- N15 moins marginal_sum/union : -61/259, -23.55 pp, IC descriptif [-27.56;-19.45] pp.
- N15 moins marginal_sum/future_sum : -6/259, -2.32 pp, IC descriptif [-5.88;+1.89] pp.
- N15 moins marginal_sum/future_union : -8/259, -3.09 pp, IC descriptif [-6.23;+0.38] pp.
- N15 moins marginal_sum/strict_joint : +2/259, +0.77 pp, IC descriptif [-0.40;+2.33] pp.

control : publications258/259,inconnues12,passé-seul45,mixte6,frontière0. MAE H91.33,L102.61pts,n=247. Contacts futurs H/L niveau133/141,zone149/161 ; ne sont pas des captures d’extrême.

marginal_sum : publications258/259,inconnues12,passé-seul58,mixte5,frontière0. MAE H87.94,L101.71pts,n=247. Contacts futurs H/L niveau174/163,zone199/186 ; ne sont pas des captures d’extrême.

extension_sum : publications258/259,inconnues12,passé-seul5,mixte1,frontière0. MAE H86.58,L99.67pts,n=247. Contacts futurs H/L niveau160/158,zone184/177 ; ne sont pas des captures d’extrême.

Audit indépendant :2065cas, 1914décisions maximisées par matrices de comptage directes ; écart maximal de payoff0, banques originales reconstituées et captures/premièresoccurrences vérifiées. Les bornes du préfixe rendent H>=L automatique, permettant un contrôle indépendant des deux maxima. Les lignes future_sum expriment des côtés capturés pour100séances, pas une probabilité ni des points de probabilité. Une utilité nulle conserve la règle de départage sur la grille compacte N14 ; aucun minimum lexicographique sur un axe non borné n’est revendiqué.

## Décision du lot

**Aucun progrès anticipatif établi.** Le choix N15 gelé sur2021–2023 est conservé comme fait historique, mais en2024réutilisé il atteint70/259=27,03 % d’unionfuture contre78/259=30,12 % pourN14 ; différence−8jours, IC[−6,23;+0,38]pp. Joint complet7/259=2,70 %. Aucun nouveau score2026, aucun ajustement de seuil ou scénario. N15 est clos négatif sans remplacer N14.

Initial2017–2020,control,n=1031 : unionfuture428,somme de côtés futurs564,joint238. En2024,C_MAE91.31,R_MAE114.44,biaisH-26.40,L+55.26pts,n=247.

Initial2017–2020,marginal_sum,n=1031 : unionfuture460,somme de côtés futurs600,joint236. En2024,C_MAE82.09,R_MAE151.78,biaisH-68.30,L+80.37pts,n=247.

Initial2017–2020,extension_sum,n=1031 : unionfuture448,somme de côtés futurs584,joint178. En2024,C_MAE82.93,R_MAE136.36,biaisH-57.64,L+70.97pts,n=247.

3tests mathématiques passent,500petits cas vérifiés par grille de ticks indépendante,1914décisions auditées par comptage matriciel indépendant sur2065cas,erreur de payoff0. Replays Q01/N14exacts,poison des labels courants passé. R2/alertes/MTF intacts. Avant/après,retouches et erreurs détaillés dans errors_and_contacts.json ; prix et journaux privés exclus deGit. Un nouveau modèle choisi après ce lot ne peut pas présenter2026 comme test indépendant. Prochaine décision : ne pas retuner la préférence d’extension ; une autre piste devra apporter une hypothèse prédictive distincte et son protocole propre.
