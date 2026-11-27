# NQ N07 — loi jointe directe, minuit uniquement

Recherche exploratoire sur2017–2024 déjà réutilisé ; aucun test indépendant, aucune confiance live ou production. Deux nouvelles méthodes àminuit, cumul28comparaisons locales. Le protocole18h historique demeure conservé.

## Protocole et antécédents

[Gel N07](NQ_N07_PROTOCOL.md) : mêmes11variables N04, contrats/ancreclose et D20 réel, médiane20des ranges, pas un ATR. Excursions historiques complètes au-delà des extrêmes connus àminuit, zéros exacts conservés comme atomes. Pool252au fit, minimum60,92supports/fits mensuels figés ; pas de voisinage sous180, de nouvelle source ou d’IV/Kestrel/Quant/Josh.
Source explicitement EXP-20261125-022 (smooth_v12), gel0806399ff065a3000aca66bdce4927931abfd9c0, pas density_pool_v21(EXP030). Sources/config/protocole lus au commit et empreintes archivées. Leurs caps W1/W2 et cohortes ne sont pas les résultats de notre largeur40. Aucune nouveauté universelle revendiquée.
Uniforme et forêt utilisent les mêmes paires/supports et candidats. Poids=proportions de partage de feuille ExtraTrees128 ; noyaux tronqués>=0, exact zéro atomique, Scott2D pondéré et floor0,25/D20. Masse=sum_i w_i*mH_i*mL_i, jamais produit des marginales. Les poids modifient aussi la bande ; contraste poids+Scott, pas poids seuls. Candidats=union préfixée de leurs quantiles24 ; l’uniforme bénéficie aussi de cette grille commune. Recherche approchée, pas optimum continu garanti.
Une zone40par côté, bords et centres aux ticks0,25, niveaux immuables, H>=L. Choix2021–2023 sur joint DE PRIX Globex complet, gel avant agrégation2024. Les captures d’extrêmes déjà formés sont séparées des anticipations strictes et retouches.

## Toutes les259séances2024

| Méthode minuit | Joint prix, IC95 descriptif | Joint strict | H / L capturés | Prévisions | Contacts niveaux H / L futurs |
|---|---:|---:|---:|---:|---:|
| N04 historique | 11/259 (4.25% ; 1.92%–6.82%) | 5/259 (1.93%) | 59 / 63 | 258/259 | 133 / 141 |
| uniform | 5/259 (1.93% ; 0.38%–3.88%) | 2/259 (0.77%) | 19 / 83 | 258/259 | 79 / 184 |
| leaf_forest (retenu N07) | 5/259 (1.93% ; 0.76%–3.54%) | 1/259 (0.39%) | 42 / 75 | 258/259 | 100 / 159 |

247cibles connues,12inconnues2024 ; une abstention de contexte manquant. Toutes les dates sont conservées. Reconnaître un prix complet déjà formé n’est pas anticiper son prix ou garantir un retour au centre du niveau.

## Validation, erreurs et paramètres de distribution

| Méthode | Validation prix /775 | Conditionnel prix / strict | Fréquence | C MAE / médiane | R MAE / médiane | neff médian | Bande D20 médiane H / L |
|---|---:|---:|---:|---:|---:|---:|---:|
| uniform | 36/775 | 1.94% / 0.78% | 99.61% | 101.05 / 78.88 | 115.04 / 84.00 | 252.00 | 0.15634 / 0.16713 |
| leaf_forest | 41/775 | 1.94% / 0.39% | 99.61% | 98.32 / 85.38 | 113.24 / 85.50 | 135.45 | 0.17592 / 0.19190 |

C/R en points sur cibles connues avec prévision, effectifs geometry.n. Les masses de noyaux ne sont pas des probabilités calibrées. Supports et bandes détaillés dans les agrégats ; échauffement commun, aucune date retirée. C01 ciblait strict_joint d’autres modèles et ne valide rien ici.

## Contrastes appariés2024

- forest_minus_uniform, price : +0cas/259, +0.00pp, IC95[-1.92;+1.95].
- forest_minus_uniform, strict : -1cas/259, -0.39pp, IC95[-1.57;+0.80].
- uniform_minus_N04, price : -6cas/259, -2.32pp, IC95[-4.62;-0.38].
- uniform_minus_N04, strict : -3cas/259, -1.16pp, IC95[-2.72;+0.39].
- leaf_forest_minus_N04, price : -6cas/259, -2.32pp, IC95[-4.65;+0.00].
- leaf_forest_minus_N04, strict : -4cas/259, -1.54pp, IC95[-2.76;-0.38].

IC descriptifs4semaines/2000réplicats/seed26011, sans correction de sélection, multiplicité ou développement réutilisé. Forêt−uniforme est le contraste interne ; N04 est un repère changeant aussi la représentation et le lissage.

## Audit et limites

Audit de1957labels et1978requêtes :92fits reconstruits sur le seul passé clôturé ; accumulation manuelle des poids de feuilles, intégrales par différences de survie erfc, et somme des produits appariés. Erreur maximale poids0, masse6.66e-16, gap d’optimum sur grille commune0. L’estimateur ExtraTrees lui-même est partagé, pas réimplémenté indépendamment. Supports/chronologie/calcul des poids et intégrales sont contrôlés séparément.
38tests N01–N07/C01 passent, dont poison des labels finaux courants, zéro/quad, dépendance appariée, support/ticks/immutabilité. Contrôle projet reproductible ; cinq écarts R15 historiques persistent. R2/alertes identiques par empreintes, aucun cap modifié ni source du laboratoire écrasée.
1977cibles connues/2065séances prévues, calendrier partiellement certifié (70exceptions),19séances à slots manquants, trois barres pré18h atypiques et réception réelle non mesurée. Le périmètre d’intégrité du holdout reste à auditer avant tout futur usage ; aucun prix2025+ décodé ici. Atomes et forêt n’ajoutent aucune information nouvelle, la forme de lissage et la grille restent des approximations ; pas d’impossibilité universelle déduite d’un échec de ce lot.

## Captures déjà formées et retouches

| Règle minuit | Prix conjoints | Deux premières occurrences futures | Au moins un extrême déjà formé | Frontière sans passé |
|---|---:|---:|---:|---:|
| 00:00/uniform | 5 | 2 | 3 | 0 |
| 00:00/leaf_forest | 5 | 1 | 4 | 0 |

| Règle | Centres des niveaux déjà visités H / L | Centres contactés après publication H / L | Zones déjà visitées H / L | Zones avant ET retouchées après H / L | Zones sans compatibilité ultérieure, frontière incluse, séance certifiable H / L |
|---|---:|---:|---:|---:|---:|
| 00:00/uniform | 0 / 0 | 79 / 184 | 0 / 258 | 0 / 205 | 0 / 48 |
| 00:00/leaf_forest | 0 / 0 | 100 / 159 | 51 / 208 | 37 / 158 | 14 / 45 |

Contacts compatibles avec les OHLC5min, pas preuve d’un trade au prix exact. Le post strict exclut la bougie de publication. Une zone peut toucher un extrême déjà connu sur son bord alors que son centre20points plus loin n’est jamais atteint. Les atomes ne transforment donc pas une reconnaissance en anticipation ou probabilité de retour. Absences certifiables seulement sur séances connues, sans contact compatible dans la frontière.

## Conclusion et prochaine décision

La forêt a été retenue sur2021–2023 avant lecture2024. Les deux méthodes obtiennent5/259captures conjointes de prix (1,93%) ; la forêt1/259anticipation stricte, l’uniforme2/259. Le contraste interne de prix est nul, IC95environ[-1,92;+1,95]pp. Le repère N04àminuit reste11/259captures complètes. Aucun gain démontré de cette représentation ; aucun50%ou filtre exploitable obtenu.

L’audit reconstruit92fits et1978requêtes, avec poids identiques, erreur maximale de masse6,7e-16 et gap d’optimum sur la grille commune nul. Ce négatif ne provient pas d’un produit des marginales, de zéro lissé à tort ou d’un label courant dans les poids. Il reste limité à cette forêt, ces11variables, ce lissage et ces candidats : pas de rejet universel des lois jointes. Aucun nouveau réglage de bande, feuille, cadence ou candidat sous N07.

Prochaine hypothèse à auditer : information de calendrier connue à publication, plutôt qu’un nouveau rendu des mêmes prix. Les variables déterministes et macro ont des antécédents au laboratoire market_math/v8 et052 ; dédupliquer précisément et prouver les vintages avant tout nouveau fit. Ne pas introduire silencieusement une annonce connue seulement après coup. Les limites de calendrier produit, réception réelle et périmètre d’intégrité du test final restent ouvertes. Les niveaux nouveaux et le joint complet n’héritent d’aucune confiance C01.
