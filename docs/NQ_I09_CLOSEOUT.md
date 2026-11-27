# I09 clos : objectif futur sans gain robuste

Sur 775 séances 2021–2023, F obtient 27 doubles anticipations strictes minute (3,48 %), contre 23 (2,97 %) pour C. Écart +4/775, soit +0,52 point ; IC95 apparié [−0,65 ; +1,81]. La porte préfixée échoue. Aucun score 2026, aucun changement de quantile, de fenêtre, de perte ou de largeur après ces résultats.

| Politique | H/L complets | Joint complet | Au moins un complet | H/L futurs | Joint futur | Au moins un futur |
|---|---:|---:|---:|---:|---:|---:|
| C, récompense complète | 137/203 | 42/775 | 298/775 | 96/107 | 23/775 | 180/775 |
| F, récompense future | 163/148 | 35/775 | 276/775 | 118/112 | 27/775 | 203/775 |

1401 signaux pour chaque méthode, 149 absences de côté sur 1550 possibilités, aucun repli en validation. Les deux horloges strictes donnent ici les mêmes comptes ; cela ne change pas leur définition. Les horaires H/L ont été appris mensuellement sur des premières occurrences 5m déjà closes, identiques pour C/F. Les nouveaux horaires et la perte sont donc deux changements par rapport à I08 : seul C/F isole l'objectif. Ne pas attribuer à lui seul un écart à I08 à la nouvelle perte.

Le score F retire le profit des donneurs passés ; les donneurs à horloge non certifiée ont un payoff conservateur nul, sans affirmer que leur extrême physique était passé. Les masses restent divisées par le pool commun. Aucun accès au futur du jour courant pour émettre, aucun choix de meilleur événement de fin de journée. Deux signaux maximum, un par côté, prix figés et zones ±20.

Les sorties `clocks.json`, les métadonnées privées d'actions et `descriptive_closeout.json` gardent respectivement offsets mensuels et jours sources, tailles de pool/nombre récompensable, erreurs avec effectifs, fréquences conditionnelles et globales, distance au prix, temps restant, retard de reconnaissance et avance stricte. Les journaux individuels restent privés. L'absence L tardive ne modifie pas l'émission H antérieure : test builder et driver avec poison réel.

Audit PASS : quantile des horloges recalculé indépendamment par tri, pools et comptes des actions vérifiés, payloads/ticks/largeur et métriques rejoués. L'émission utilise le même noyau que le calcul ; l'optimum modal n'est pas résolu à nouveau indépendamment dans cet audit, et la certification minute reste celle d'I07. Pas de certification fournisseur ou de réception live. Cinq tests synthétiques PASS. Aucun processus actif à la clôture.

Les données 2021–2023 sont réutilisées : résultats exploratoires, pas confirmation indépendante. Les 50 % conjoints ne sont pas atteints. Aucun gain robuste de prévision revendiqué, ni promotion de C après lecture. La comparaison modifie l'incitation mais n'ajoute aucune information de marché ; ces résultats ne démontrent pas une impossibilité universelle. Aucun nouveau modèle lancé après ce lot. R2/alertes/caps et production inchangés ; aucun trade, achat ou push.
