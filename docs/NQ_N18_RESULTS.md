# N18 : cible complète contre première occurrence future

Même classifieur contexte×prix candidat,mêmesgrilles/poids/jours/paramètres ; seul change le label. Cette famille existe déjàEXP018/020, le contraste est limité au label temporel marginal. Deux nouvelles méthodes,47évaluations locales exécutées. Aucun N16S,aucune nouvelle lecture2026.

Validation2021–2023 : reference11=269côtésfuturs, full_label=168côtésfuturs, future_label=148côtésfuturs ; choix gelé **reference11**.

|2024réutilisé|H|L|Joint|Union|Hfuture|Lfuture|Unionfuture|
|---|---:|---:|---:|---:|---:|---:|---:|
|reference11|72/259|73/259|9/259|136/259|45/259|37/259|78/259|
|full_label|63/259|47/259|7/259|103/259|32/259|36/259|63/259|
|future_label|65/259|32/259|7/259|90/259|41/259|28/259|63/259|

- future_label moinsfull_label/H :+2/259,+0.77,IC[-2.37;+4.72].
- future_label moinsfull_label/L :-15/259,-5.79,IC[-9.43;-1.97].
- future_label moinsfull_label/joint :+0/259,+0.00,IC[-1.58;+1.89].
- future_label moinsfull_label/union :-13/259,-5.02,IC[-9.38;-0.39].
- future_label moinsfull_label/future_sum :+1/259,+0.39,IC[-5.28;+6.30].
- future_label moinsfull_label/future_union :+0/259,+0.00,IC[-4.69;+5.10].
- future_label moinsfull_label/strict_joint :+1/259,+0.39,IC[-1.16;+1.97].
- future_label moinsreference11/H :-7/259,-2.70,IC[-7.48;+1.99].
- future_label moinsreference11/L :-41/259,-15.83,IC[-21.13;-10.28].
- future_label moinsreference11/joint :-2/259,-0.77,IC[-3.85;+2.33].
- future_label moinsreference11/union :-46/259,-17.76,IC[-24.62;-10.59].
- future_label moinsreference11/future_sum :-13/259,-5.02,IC[-11.97;+2.65].
- future_label moinsreference11/future_union :-15/259,-5.79,IC[-11.74;+0.79].
- future_label moinsreference11/strict_joint :+2/259,+0.77,IC[-1.52;+3.02].

Unité future_sum=côtés/100séances, autres différences=points de pourcentage. Scores non calibrés et sommes non probabilités d’union/joint. Toutes les dates restent au dénominateur ; inconnues/absences échouent. Support structurel séparé :

{
  "initial": {
    "sessions": 1031,
    "grid_available": 1009,
    "unknown_targets": 63,
    "representable": {
      "H": 948,
      "L": 946,
      "joint": 946,
      "future_union": 945,
      "strict_joint": 519
    },
    "median_side_grid": [
      22.0,
      22.0
    ],
    "median_pairs": 484.0,
    "max_pairs": 7569
  },
  "validation": {
    "sessions": 775,
    "grid_available": 775,
    "unknown_targets": 26,
    "representable": {
      "H": 749,
      "L": 749,
      "joint": 749,
      "future_union": 748,
      "strict_joint": 499
    },
    "median_side_grid": [
      52.0,
      52.0
    ],
    "median_pairs": 2704.0,
    "max_pairs": 10609
  },
  "evaluation": {
    "sessions": 259,
    "grid_available": 258,
    "unknown_targets": 12,
    "representable": {
      "H": 247,
      "L": 247,
      "joint": 247,
      "future_union": 247,
      "strict_joint": 167
    },
    "median_side_grid": [
      54.0,
      54.0
    ],
    "median_pairs": 2916.0,
    "max_pairs": 10816
  }
}

La représentabilité utilise le futur, ne prédit rien et n’est pas une borne de la méthode complète avec repli N14. Aucun élargissement de grille après observation. Les prix cibles restent HOD/LOD Globex complets, le premier instant futur est un label supplémentaire et les bougies frontière sont distinctes.

reference11 : publications258/259,inconnues12,replis communs0,passé-seul58,mixte5,frontière0,MAE H87.94,L101.71pts,n=247.

full_label : publications258/259,inconnues12,replis communs1,passé-seul40,mixte2,frontière0,MAE H106.39,L97.21pts,n=247.

future_label : publications258/259,inconnues12,replis communs1,passé-seul27,mixte1,frontière0,MAE H101.80,L100.59pts,n=247.

## Verdict et audit

Aucun gain démontré. Le contrôleN14 a été retenu en validation et reste retenu ; ne pas assembler après coup les meilleurs côtés. En2024unionfuture63/259=24,32%pour les deux nouvelles branches contre78/259=30,12%N14. L’entraînement future-label améliore le côtéHfutur par rapport àfull-label mais dégradeL ; sa somme future69contre68ne constitue pas un progrès robuste et reste sous82N14. La somme est un nombre de côtés, pas une probabilité.

La grille représente les deux extrêmes à±20sur247/247séances2024àcibleconnue (247/259au total), mais ce constat utilise les vérités futures et ne sélectionne pas les bons candidats. Le support ne manque donc pas les vrais prix sur ces journées ; cela ne démontre ni information suffisante ni impossibilité universelle. Pas de grille étendue ni de changement de paramètres après les scores.

Audit :96pools mensuels et poids/labels de journées vérifiés,4130décisions et replis,88mois prêts/352modèles binaires de recherche. Reproduction indépendante de32modèles sur8mois (premier mois prêt de chaque année),écart maximal des scores0. RéférenceN14exacte,contacts futurs et premières occurrences séparés. Source locale commune, pas certification fournisseur ni preuve d’indépendance confirmatoire.

Erreurs signées/absoluesH/L/C/R par cohorte dans signed_errors.json ; effectifs connus explicités. Contacts2024 :

reference11 : niveaux futurs H/L174/163,zones199/186. Ce sont des contacts, pas des captures d’extrême.

full_label : niveaux futurs H/L209/121,zones231/143. Ce sont des contacts, pas des captures d’extrême.

future_label : niveaux futurs H/L196/98,zones222/115. Ce sont des contacts, pas des captures d’extrême.

Les6tests synthétiques N18 et21tests ciblés du lot passent. Les5écarts indépendants historiquesR15 restent documentés ; pas de refonteR2.47évaluations de niveaux exécutées. Aucun2025/2026relu ici,aucune activation,aucun seuil de confiance. Les sept coefficientsSTDV de John restent en attente de sa convention ;C04ne les invalide pas.

Prochaine décision scientifique : fermer ce contraste de label sans retuning. Le changement de cible seul n’améliore pas les prix. Une autre expérience devra isoler une information ou une représentation distincte, avec protocole préalable ; aucun nouveau fit automatique ou retest2026 n’est préparé par cette clôture.
