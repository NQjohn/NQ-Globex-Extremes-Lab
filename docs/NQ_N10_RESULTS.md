# N10 — événement de close contre placebo

Protocole676280d, code1f08edf, choix validationa712b5c avant agrégation2024. Deux nouvelles règles àminuit, cumul34 ; contrôle Q01 rejoué exactement, pas de nouvelle régression. Toutes2017–2024 sont du développement réutilisé.

Événement = premier close disponible s’écartant d’au moins D20/20 du dernier close événement, un seul par bougie sans interpolation ;12 derniers signes, minimum4. Distance d’édition, kernel exp(−d/2), moitié masse uniforme sur tous les résidus, moitié sur donneurs admissibles. Même banque252, scénarios physiques et candidats que Q01. Placebo permute les signes par date avec seed fixe ; conserve compte et longueur. Ce n’est pas un test de permutation donnant une p-value.

Choix gelé sur775 séances2021–2023 : **placebo**. Prix conjoints contrôle=46, placebo=49, event=45. Toutes variantes rapportées ; aucun remplacement du choix après2024.

| Méthode00h | Prix conjoints2024, IC95 | Strict | H / L | Prévisions | Contextes actifs | Contacts futurs H / L | C / R MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| control | 11/259 (4.25%, 1.92–6.82%) | 5 | 59 / 63 | 258/259 | 0 | 133 / 141 | 91.31 / 114.44 |
| placebo | 7/259 (2.70%, 0.79–4.63%) | 4 | 52 / 63 | 258/259 | 169 | 126 / 143 | 93.43 / 115.43 |
| event | 7/259 (2.70%, 1.14–4.56%) | 3 | 50 / 65 | 258/259 | 169 | 124 / 146 | 93.21 / 114.46 |

247 cibles connues,12 inconnues conservées en échec. Fréquence/conditionnel et tous effectifs détaillés dans evaluation.json. Aucun niveau déplacé après publication. D20 médiane de ranges, pas ATR ; les masses ne sont pas une confiance calibrée.

Contrastes appariés de prix, blocs4semaines/2000/seed26011, sans correction de sélection adaptative :
- event-placebo : +0/259, +0.00pp, IC95[-1.61;+1.56].
- event-control : -4/259, -1.54pp, IC95[-3.15;+0.00].
- placebo-control : -4/259, -1.54pp, IC95[-3.15;+0.00].

Déduplication : EXP023 horaire, EXP040 aligné/DTW, EXP057 blocs OHLC, N03/path et N07 sont des antécédents distincts. Ici le contraste vise seulement l’ordre des événements de closes et ses poids sur les mêmes résidus. Le placebo garde information de déséquilibre/longueur ; un contraste nul ne prouve pas que tout trajet est inutile. Aucun seuil, pas, longueur, seed ou poids ajusté après scores.18h reste le contrôle Q01 :9/259 en2024, protocole conservé séparément.

Le diagnostic C/R Q01 porte sur le placement FINAL après optimisation de masse. Le biais négatif d’amplitude n’est pas directement un défaut de la régression HGB brute ; une perte0/1 peut privilégier un mode étroit. Aucune grille d’offsets ajoutée.

Limites : bar-end nominal, latence de réception inconnue, calendriers partiellement certifiés, quarantaine fournisseur conservatrice sans preuve de correction locale. Pas d’ordre high/low intrabougie inventé. Test final2025+ fermé, aucun cap/production/R2 modifié. Aucun50% ni indicateur fiable démontré.

Audit indépendant terminé :2065 contextes sources et4130 sorties reconstruites,2916 sorties actives toutes cohortes, erreur maximale poids=0 et masse=0. Solveur rectangulaire et projection physique partagés, autres reconstructions indépendantes.54 tests passent.

Temporalité2024 (prix= strict +au moins un extrême passé) : {'00:00/control': (11, 5, 6), '00:00/placebo': (7, 4, 3), '00:00/event': (7, 3, 4)}
