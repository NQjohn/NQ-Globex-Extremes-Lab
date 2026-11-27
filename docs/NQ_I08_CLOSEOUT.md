# I08 clos : amélioration des prix complets, pas de double anticipation

Sur les 775 séances 2021–2023, M capture les deux prix finaux dans 74 cas (9,55 %), contre 20 (2,58 %) pour U. L'écart apparié est +6,97 points, IC95 [4,13 ; 9,83]. Mais le joint strict minute passe de 20 à 18 : le critère de poursuite échoue. Aucun calcul 2026 de cette méthode, aucun ajustement après résultat.

| Politique à 09:25 NY | Joint complet | Au moins un complet | Joint strict minute | Au moins un strict minute |
|---|---:|---:|---:|---:|
| R, records observés | 47/775 | 567/775 | 7/775 | 113/775 |
| U, moyenne log | 20/775 | 200/775 | 20/775 | 200/775 |
| M, placement modal conjoint | 74/775 | 419/775 | 18/775 | 175/775 |

Les 74 joints M se décomposent en 7 avec les deux extrêmes déjà passés, 49 mixtes et 18 avec les deux premières occurrences futures (recomptage pilote depuis les cases et prévisions). U a 20 joints tous futurs. Le changement de perte améliore donc surtout la reconnaissance du passé. L'écart strict M−U est −2/775, IC95 [−1,67 ; +1,16] points : aucune amélioration anticipative démontrée.

697 journées émises par politique, soit 1394 signaux ; 78 absences conservées, aucun repli commun en validation. Toutes les séances restent au dénominateur. 2021–2023 est du développement réutilisé, pas un test indépendant. Le plafond temporel de 09:25 documenté dans I07 concerne cette heure seulement.

Audit terminé : 1034 cases, 48 pools mensuels, 41 actions modales disponibles vérifiées par recouvrement exhaustif indépendant et départage, 3102 prévisions rejouées ; U/R exacts, ticks et deux horloges contrôlés. Trois tests synthétiques PASS. Cela audite le calcul sur les sources utilisées, pas une certification indépendante du fournisseur ou de réception en direct. Aucun processus actif.

La géométrie modale réutilise N13 ; ce n'est pas une nouvelle information de marché. R2, alertes et largeur de production inchangés. Aucun push retenté : refus automatique antérieur sur l'export GitHub de résultats dérivés privés, autorisation directe toujours attendue.
