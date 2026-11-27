# NQ N06 — information sur plusieurs séances clôturées

Développement exploratoire2017–2024 réutilisé ; 2024 ne constitue pas un test indépendant. Test désigné2025+ fermé, aucune production. Deux nouveaux modèles distincts, deux replays de contrôle non comptés ; cumul26comparaisons de niveaux.

## Contraste gelé

[Protocole N06](NQ_N06_PROTOCOL.md) : ajouter exactement trois variables aux11N04 — médiane range5/D20, sommes des close-open5/D20 et20/D20. Chaque open/close est intra-contrat sélectionné ce jour-là. Aucun close-to-close inter-contrats, TR de roll ou ajout des résultats du jour entre18h et00h. D20 reproduit exactement celui des cas gelés.
HGB N04 et ses paramètres inchangés, mêmes252labels, banque résiduelle préquentielle252, modèle C/logR et optimiseur conjoint. Une seule sortie résiduelle14variables, pas de dispersion N05 ou variante point. Modules historiques non modifiés. Repli préfixé = copie N04 si information/pool indisponible, aucun zéro inventé ni séance retirée.
Même NQ, contrats/ancreclose, deux horaires18h/00h NY indépendants et deux niveaux fixes±20, ticks0,25. Cible principale : joint des PRIX Globex complets. Sélection2021–2023, égalité contrôle prioritaire, gel avant agrégation2024. strict_joint et retouches sont des diagnostics distincts.
Antécédents : registre parallèle jusqu’à056, moyennes/régimes5/20 dans extension_context/liquidity et RV/HAR dans market_math/v8. Pas de nouveauté universelle ni de comparaison de taux bruts entre protocoles ; aucun doublon exact du contraste14contre11 trouvé.

## Toutes les259séances2024

| Heure | Règle | Joint prix, IC95 descriptif | Joint strict | H / L capturés | Prévisions | Contacts niveaux H / L futurs |
|---|---|---:|---:|---:|---:|---:|
| 18:00 | hgb_control11 (retenu) | 9/259 (3.47% ; 1.60%–5.28%) | 9/259 (3.47%) | 43 / 40 | 259/259 | 161 / 136 |
| 18:00 | hgb_multiday14 | 9/259 (3.47% ; 1.16%–6.42%) | 9/259 (3.47%) | 40 / 32 | 259/259 | 141 / 150 |
| 00:00 | hgb_control11 (retenu) | 11/259 (4.25% ; 1.92%–6.82%) | 5/259 (1.93%) | 59 / 63 | 258/259 | 133 / 141 |
| 00:00 | hgb_multiday14 | 10/259 (3.86% ; 1.61%–6.15%) | 4/259 (1.54%) | 55 / 67 | 258/259 | 133 / 139 |

247cibles connues2024,12inconnues. Les inconnues/abstentions échouent au taux global, sans suppression des dates. Une capture d’un prix déjà réalisé n’est pas appelée anticipation.

## Erreurs et disponibilité

| Heure / règle | Validation prix /775 | Conditionnel prix / strict | Fréquence | Disponibilité14 | Replis de prévisions émises | C MAE / médiane | R MAE / médiane |
|---|---:|---:|---:|---:|---:|---:|---:|
| 18:00/hgb_control11 | 30/775 | 3.47% / 3.47% | 100.00% | 259/259 | 0 | 99.36 / 68.50 | 130.65 / 87.00 |
| 18:00/hgb_multiday14 | 26/775 | 3.47% / 3.47% | 100.00% | 259/259 | 0 | 98.33 / 76.62 | 118.26 / 76.75 |
| 00:00/hgb_control11 | 46/775 | 4.26% / 1.94% | 99.61% | 258/259 | 0 | 91.31 / 76.50 | 114.44 / 83.75 |
| 00:00/hgb_multiday14 | 46/775 | 3.88% / 1.55% | 99.61% | 258/259 | 0 | 93.26 / 77.62 | 116.13 / 82.50 |

Erreurs en points sur cibles connues avec prévision ; effectifs dans geometry.n. Le mode fallback peut aussi apparaître avant toute prévision durant l’échauffement ou sur une abstention héritée ; il n’exclut aucune séance. Les différences de succès d’une ou deux dates restent faibles.

## Contrastes appariés2024

- 18:00/multiday_minus_N04, price : +0cas/259, +0.00pp, IC95[-3.12;+3.53].
- 18:00/multiday_minus_N04, strict : +0cas/259, +0.00pp, IC95[-3.12;+3.53].
- 18:00/multiday_minus_N03path, price : -2cas/259, -0.77pp, IC95[-4.53;+3.04].
- 18:00/multiday_minus_N03path, strict : -2cas/259, -0.77pp, IC95[-4.53;+3.04].
- 18:00/multiday_minus_N05conditional, price : +6cas/259, +2.32pp, IC95[-0.40;+5.77].
- 18:00/multiday_minus_N05conditional, strict : +6cas/259, +2.32pp, IC95[-0.40;+5.77].
- 00:00/multiday_minus_N04, price : -1cas/259, -0.39pp, IC95[-3.15;+2.29].
- 00:00/multiday_minus_N04, strict : -1cas/259, -0.39pp, IC95[-2.00;+1.52].
- 00:00/multiday_minus_N03path, price : +2cas/259, +0.77pp, IC95[-2.34;+3.80].
- 00:00/multiday_minus_N03path, strict : +0cas/259, +0.00pp, IC95[-2.28;+1.95].
- 00:00/multiday_minus_N05conditional, price : -8cas/259, -3.09pp, IC95[-6.43;+0.38].
- 00:00/multiday_minus_N05conditional, strict : -6cas/259, -2.32pp, IC95[-4.55;-0.38].

N04 est le contrôle principal isolant l’information supplémentaire. Les repères N03/N05 changent aussi fonction de régression ou dispersion, pas seulement ces trois variables. IC descriptifs4semaines/2000réplicats/seed26011, sans correction de multiplicité ou développement réutilisé.

## Audit et limites

Reconstruction indépendante sur colonnes nommées du parquet : 1977séances sources, 4086requêtes agrégées ; écart maximal des3variables0. Contrats open/close identiques, D20 exact, sources terminées/disponibles avant CHAQUE publication, mêmes fenêtres aux deux horaires et jamais la séance courante. Replay N04 exact sur toutes les dates, statuts/labels/supports alignés, identités C/R et ticks vérifiés.
1977cibles connues sur2065séances prévues. Calendrier encore partiellement certifié (70exceptions),19séances à slots manquants, trois barres pré18h atypiques, latence réelle non mesurée et inventaire d’accès au futur holdout à préciser. Aucun prix2025+ décodé. first_event OHLCV n’est pas le premier tick reçu ; ancreclose conservée.
31tests N01–N06/C01 passent, contrôle projet reproductible. Les cinq écarts R15 historiques persistent. Empreintes R2/alertes inchangées. Aucun score C01 de strict_joint n’est appliqué comme confiance du prix complet ou de ce nouveau modèle. Aucun seuil ni indicateur activé.

## Temporalité des captures et retouches

[Clarification de la cible](NQ_METRIC_CLARIFICATION_2026-11-26.md) : les prix complets sont primaires ; une première occurrence déjà passée n’est pas une anticipation. Les choix N01–N04 sur strict_joint ne sont pas réécrits.

| Heure / règle | Prix conjoints | Deux premières occurrences futures | Au moins un extrême déjà formé | Frontière sans passé |
|---|---:|---:|---:|---:|
| 18:00/hgb_control11 | 9 | 9 | 0 | 0 |
| 18:00/hgb_multiday14 | 9 | 9 | 0 | 0 |
| 00:00/hgb_control11 | 11 | 5 | 6 | 0 |
| 00:00/hgb_multiday14 | 10 | 4 | 6 | 0 |

| Heure / règle | Niveaux déjà visités H / L | Retouchés strictement après H / L | Sans compatibilité ultérieure, frontière incluse, séance certifiable H / L |
|---|---:|---:|---:|
| 18:00/hgb_control11 | 0 / 0 | 0 / 0 | 0 / 0 |
| 18:00/hgb_multiday14 | 0 / 0 | 0 / 0 | 0 / 0 |
| 00:00/hgb_control11 | 1 / 0 | 0 / 0 | 1 / 0 |
| 00:00/hgb_multiday14 | 4 / 0 | 4 / 0 | 0 / 0 |

| Heure / règle | Zones déjà visitées H / L | Retouchées strictement après H / L | Sans compatibilité ultérieure, frontière incluse, séance certifiable H / L |
|---|---:|---:|---:|
| 18:00/hgb_control11 | 0 / 0 | 0 / 0 | 0 / 0 |
| 18:00/hgb_multiday14 | 0 / 0 | 0 / 0 | 0 / 0 |
| 00:00/hgb_control11 | 97 / 135 | 78 / 100 | 18 / 31 |
| 00:00/hgb_multiday14 | 119 / 131 | 96 / 96 | 22 / 32 |

Contacts compatibles avec les OHLC5min seulement, pas preuve d’un trade exact. Le post strict exclut la bougie de publication ; les compatibilités frontières sont isolées dans timing_audit.json. Une absence n’est présentée comme certifiable que si le prix manque aussi dans la frontière et que la séance est connue complète. Les contacts des niveaux diagnostiques ne sont pas des taux de réussite de prévision.

## Conclusion et décision suivante

- 18:00 : choix gelé hgb_control11, 9/259captures conjointes complètes (3.47%), 9anticipations strictes. Nouvelle information moins N04 : +0cas, IC95 du delta[-3.12;+3.53]pp.
- 00:00 : choix gelé hgb_control11, 11/259captures conjointes complètes (4.25%), 5anticipations strictes. Nouvelle information moins N04 : -1cas, IC95 du delta[-3.15;+2.29]pp.

Les trois variables ajoutées ne démontrent aucun gain : égalité9/259 à18h,10/259 contre11 àminuit, et les deux IC appariés de prix comprennent zéro. Aucun nouveau modèle n’a été retenu en validation. Aucun repli de prévision émise n’explique ces résultats2024 ; la disponibilité des variables ajoutées égale celle du contexte de base.

Aucun choix n’est remplacé après lecture de2024. Un petit écart ponctuel ne démontre pas une amélioration stable sur ce développement réutilisé. Aucun taux50% fiable n’est établi, aucune probabilité de confiance ni production activée. Famille close sans grille supplémentaire de fenêtres ou variables.

Prochaine décision recommandée : auditer une petite information de calendrier connue à publication plutôt que multiplier encore les horizons de prix. Dédupliquer les variables déterministes et macro déjà présentes au laboratoire market_math/v8 et052 ; prouver les vintages avant toute donnée d’annonce. Ce n’est pas une nouvelle source utilisable par défaut. Les calendriers exceptionnels, la réception réelle et l’intégrité du holdout restent à résoudre sans ouvrir le test ni élargir les zones. Une prochaine hypothèse devra être gelée séparément, avec N04/N06 conservés comme contrôles selon les choix historiques.
