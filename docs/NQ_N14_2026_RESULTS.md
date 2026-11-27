# N14 figé : test historique 2026 autorisé

Période : **2 janvier–6 août 2026**, 155 séances. Zones ±20 points par côté, ticks 0,25. Aucun réglage sur ces scores. 2025 lu uniquement pour initialiser chronologiquement les modèles et résidus ; plus une réserve jamais lue. Test historique autorisé, indépendance antérieure non certifiée.

| Heure / décision | HOD | LOD | Deux | Au moins un | Au moins un dont première occurrence future |
|---|---:|---:|---:|---:|---:|
| 18:00/control | 8/155 (5.16 %) | 7/155 (4.52 %) | 0/155 (0.00 %) | 15/155 (9.68 %) | 15/155 (9.68 %) |
| 00:00/control | 26/155 (16.77 %) | 46/155 (29.68 %) | 6/155 (3.87 %) | 66/155 (42.58 %) | 17/155 (10.97 %) |
| 00:00/marginal_sum | 39/155 (25.16 %) | 50/155 (32.26 %) | 3/155 (1.94 %) | 86/155 (55.48 %) | 19/155 (12.26 %) |

Les captures complètes peuvent reconnaître un extrême déjà formé. La colonne future exige que la première bougie de cet extrême commence strictement après publication ; la bougie frontière ne suffit pas. Un contact de prix ne constitue pas une capture d’extrême.

- Minuit marginal moins contrôle, H : +13/155, +8.39 pp, IC descriptif [+3.31 ; +13.64] pp.
- Minuit marginal moins contrôle, L : +4/155, +2.58 pp, IC descriptif [-1.38 ; +7.50] pp.
- Minuit marginal moins contrôle, joint : -3/155, -1.94 pp, IC descriptif [-4.00 ; +0.00] pp.
- Minuit marginal moins contrôle, union : +20/155, +12.90 pp, IC descriptif [+5.81 ; +19.50] pp.
- Minuit marginal moins contrôle, future_union : +2/155, +1.29 pp, IC descriptif [-3.23 ; +6.54] pp.
- Minuit marginal moins contrôle, strict_joint : +0/155, +0.00 pp, IC descriptif [-1.37 ; +1.28] pp.

IC circulaires par blocs de quatre semaines, 2000 tirages, seed26011 ; faible échantillon et dépendance/adaptativité limitent leur portée. Aucun assemblage des meilleurs côtés ni choix du meilleur horaire a posteriori.

18:00/control : publications 155/155, cibles inconnues 5. Captures seulement passées (hors frontière) 0, mixtes 0, jours capturés avec frontière 0. H MAE 178.31 pts, biais -39.06, n=150. L MAE 222.59 pts, biais +120.79, n=150.

00:00/control : publications 155/155, cibles inconnues 5. Captures seulement passées (hors frontière) 49, mixtes 4, jours capturés avec frontière 0. H MAE 150.64 pts, biais -3.78, n=150. L MAE 161.69 pts, biais +103.30, n=150.

00:00/marginal_sum : publications 155/155, cibles inconnues 5. Captures seulement passées (hors frontière) 67, mixtes 1, jours capturés avec frontière 0. H MAE 143.02 pts, biais -116.95, n=150. L MAE 170.36 pts, biais +135.02, n=150.

Volatilité descriptive (séances certifiées uniquement) :

{
  "2024": {
    "known_ranges_n": 247,
    "range_median": 269.75,
    "range_mean": 311.62348178137654,
    "D20_n": 259,
    "D20_median": 261.75
  },
  "2026": {
    "known_ranges_n": 150,
    "range_median": 510.0,
    "range_mean": 566.1333333333333,
    "D20_n": 155,
    "D20_median": 471.125
  }
}

Inconnues maintenues au dénominateur : 2026-01-19, 2026-02-16, 2026-05-25, 2026-06-19, 2026-07-03. Voir data_audit.json : exceptions calendaires non certifiées et éventuels trous distincts ; aucune imputation. Le préfixe du 7 août est hors fenêtre préenregistrée complète. Les calendriers/règles historiques restent intacts.

Audit : 465 décisions reconstruites, 6 refits indépendants, banques et horodatages contrôlés. Résultats détaillés/IC/contacts avant-après dans research/kestrel/nq_n14_2026_authorized/evaluation.json. Sources privées jamais commitées. Aucun indicateur activé, aucune garantie de prévision ni 50 % conjoint présumé.

## Lecture prioritaire et contrôles finaux

Anticipation d’au moins un côté : **19/155 =12,26 %**, IC descriptif [8.75 ; 15.97] %. Union complète :86/155=55,48 %, IC [48.39 ; 62.75] %, dont67jours avec captures uniquement déjà passées. Le gain anticipatif apparié de2jours a un IC comprenant zéro. La première occurrence future avait atteint78/259=30,12 % en2024réutilisé ; elle ne se maintient pas sur cette période2026. Cela ne prouve pas que la seule volatilité explique la baisse.

La comparaison de volatilité porte sur2024complet versus2026partiel ; périodes, niveaux de prix et saisonnalité diffèrent. Médianes510vs269,75points, largeur fixe inchangée. Un bootstrap empirique d’un événement jamais observé peut donner[0;0] : ce n’est pas la preuve d’une probabilité réelle nulle.

8tests passent (gel/DST/calendrier, abstention, poison des barres futures, optimiseur N14). Intégrité projet PASS et60références de développement. Le banc historique R15 `--require-exact` échoue toujours avec ses5écarts déjà connus ; sans lien avec ces prévisions d’extrêmes. Empreintes R2/alertes/MTF inchangées. Métadonnées et constructeur d’extraction versionnés ; aucun parquet ni journal de prix privé publié. Reproduction locale : `nq_n14_2026 setup`, puis `prepare`, puis `report_nq_n14_2026` ; sorties exclusives, choisir une nouvelle destination de reprise pour ne pas écraser les archives. Pack prospectif sauvegardé et mis en attente. Aucun nouveau modèle lancé après ce test.
