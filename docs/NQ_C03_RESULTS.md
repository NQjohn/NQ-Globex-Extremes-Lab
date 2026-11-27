# C03 : sweeps H1/H4 et position face àl’open minuit

Comptage descriptif figé,NQ2017–2024,2065dates,deux côtés ; aucun modèle ou score2026. C1=A1confirméETBsursonpropre sweep,C4idem,C=C1OUC4. O00_bar n’est connu qu’à00:05 ; cette confluence n’est donc pas une feature de prévision fixe à00:00. Les événements tardifs peuvent reconnaître l’extrême.

## Tableau1 — par extrême/journée

|Cohorte/côté|Dates|Cible connue|C présente|C absente vérifiable|Indéterminée|Présence/toutes dates|
|---|---:|---:|---:|---:|---:|---:|
|initial/H|1031|968|553|185|293|53.64 %|
|initial/L|1031|968|497|217|317|48.21 %|
|validation/H|775|749|464|152|159|59.87 %|
|validation/L|775|749|468|145|162|60.39 %|
|evaluation/H|259|247|153|58|48|59.07 %|
|evaluation/L|259|247|143|54|62|55.21 %|

Une absence non observable reste inconnue ; une présence vérifiée reste vraie même si la fenêtre est incomplète. A1/A4/B_bar et B_sweep ont des dénominateurs distincts dans evaluation.json.

## Tableau2 — toutes opportunités5min

|Cohorte/côté|Horloges|TP|FP descriptifs|FN|TN|Précision vérifiable|Prévalence de base|
|---|---:|---:|---:|---:|---:|---:|---:|
|initial/H|279963|1226|10559|9309|232459|10.40 %|4.15 %|
|initial/L|279963|1133|8328|9696|234848|11.98 %|4.26 %|
|validation/H|212211|1090|9028|7753|181569|10.77 %|4.43 %|
|validation/L|212211|1104|7991|7886|182689|12.14 %|4.50 %|
|evaluation/H|71013|369|2951|2630|59930|11.11 %|4.55 %|
|evaluation/L|71013|351|2698|2584|60521|11.51 %|4.44 %|

FP=pas de premier extrême proche dans la fenêtre rétrospective±30min, pas perte d’un trade. Vérités inconnues et Cindéterminées ont leurs cases séparées ; aucune fusion avec fauxpositif certain. IC descriptifs par blocs4semaines dans le JSON.

## Témoins mêmes heures

initial/H : {"extremes_with_known_target": 968, "controls_available": {"1": 523, "2": 439, "0": 6}, "verifiable_pairs": 973, "case_presence": 0.7338129496402878, "control_presence": 0.35765673175745116, "note": "matched retrospective sample; repeated controls correlated, not population precision or independent prediction"}.

initial/L : {"extremes_with_known_target": 968, "controls_available": {"1": 530, "2": 436, "0": 2}, "verifiable_pairs": 966, "case_presence": 0.6987577639751553, "control_presence": 0.2795031055900621, "note": "matched retrospective sample; repeated controls correlated, not population precision or independent prediction"}.

validation/H : {"extremes_with_known_target": 749, "controls_available": {"1": 392, "2": 357}, "verifiable_pairs": 860, "case_presence": 0.7534883720930232, "control_presence": 0.3697674418604651, "note": "matched retrospective sample; repeated controls correlated, not population precision or independent prediction"}.

validation/L : {"extremes_with_known_target": 749, "controls_available": {"1": 394, "2": 355}, "verifiable_pairs": 886, "case_presence": 0.7652370203160271, "control_presence": 0.35665914221218964, "note": "matched retrospective sample; repeated controls correlated, not population precision or independent prediction"}.

evaluation/H : {"extremes_with_known_target": 247, "controls_available": {"1": 129, "2": 118}, "verifiable_pairs": 308, "case_presence": 0.7207792207792207, "control_presence": 0.37012987012987014, "note": "matched retrospective sample; repeated controls correlated, not population precision or independent prediction"}.

evaluation/L : {"extremes_with_known_target": 247, "controls_available": {"1": 126, "2": 121}, "verifiable_pairs": 290, "case_presence": 0.7379310344827587, "control_presence": 0.3, "note": "matched retrospective sample; repeated controls correlated, not population precision or independent prediction"}.

Les prix de mèche initiale, extrême observé pendant confirmation, clôture de confirmation et référence ne sont pas interchangeables. Les erreurs et délais du premier événement Cde chaque fenêtre sont archivés ; aucun événement n’est choisi comme le meilleur près de la vérité. Les bandes prix±20et la fenêtretemps±30min sont distinctes. STDV reste en attente de convention ; N18 non exécuté. Aucune majorité présupposée, aucune activationR2, aucune conclusion d’impossibilitéuniverselle.

## Prix et moment de confirmation

|2024|Confluence dans±30min|Mèche initiale à±20pts|Clôture de confirmation à±20pts|
|---|---:|---:|---:|
|H|153/259|103/259|51/259|
|L|143/259|70/259|19/259|

Ces fenêtres sont ancrées après coup sur le vrai extrême : les fractions de prix ne sont pas des performances de publication. La majorité temporelle ne donne pas une majorité de captures de prix ni une précision événementielle élevée.

2024/H : {"counts": {"within_extreme_bar": 34, "strictly_before_extreme_bar": 80, "at_extreme_bar_start_boundary": 8, "after_extreme_bar": 31}, "running_extreme_error": {"n": 153, "mean": -18.71732026143791, "quantiles": [-168.5, -26.25, -9.5, 0.0, 0.0, 0.0]}, "running_extreme_within20": 106, "note": "running extremum known at confirmation; initial wick remains primary; neither selected by target price"}.

2024/L : {"counts": {"strictly_before_extreme_bar": 75, "at_extreme_bar_start_boundary": 15, "within_extreme_bar": 31, "after_extreme_bar": 22}, "running_extreme_error": {"n": 143, "mean": 29.12937062937063, "quantiles": [0.0, 0.0, 19.0, 46.625, 65.1, 191.0]}, "running_extreme_within20": 72, "note": "running extremum known at confirmation; initial wick remains primary; neither selected by target price"}.

Le champ initial timing=before_extreme_bar incluait l’égalité avec le début de la bougie. La décomposition stricte ci-dessus sépare cette borne ; aucune règle événementielle ou comptage C n’est changée. Les décompositions annuelles, spécificités, déplacements/délais avec n et snapshots18/00figurent dans les JSON. Les métriques sur valeurs connues ne remplacent pas les taux globaux avec inconnues. Aucun historique de source/rapport n’est une preuve d’indépendance confirmatoire.

## Audit final et limites

127336tentatives enregistrées vérifiées indépendamment depuis les barres locales, 46285références,1126374états/étiquettes d’opportunités et3928fenêtres àvéritéconnue. Les empreintes du gel restent identiques. Cela valide la géométrie et les événements ENREGISTRÉS ; pas une reconstruction indépendante complète de tous les démarrages/réarmements possibles, ni une certification du fournisseur. Le recomptage séparé du pilote retrouve les3928présences/premiers événements depuis events.json et les agrégats2024, sur les mêmes archives locales.

Présence temporelle2024/H : 153/259, IC95%descriptif [53.04;64.98]%.

Présence temporelle2024/L : 143/259, IC95%descriptif [50.76;59.35]%.

Les témoins2024 sont appariés et repondérés : H308paires vérifiables, présences72,08%contre37,01%;L290paires,73,79%contre30,00%. Ce n’est pas une précision de population ni une preuve exante. Les larges fenêtres rétrospectives et la fréquence de fond favorisent la présence ; la précision de11%des événements empêche de transformer la majorité temporelle en signal fiable.

Vérification finale :15tests ciblés PASS (9C03,6N18 synthétiques, aucun fit réelN18). check_project : intégritéPASS,60cas de développement retrouvés ; banc indépendant --require-exact toujours en échec avec5écarts historiquesR15 (2extra,3missing), non corrigés par ce lot. R2 inchangé. N18 sauvegardé et suspendu sans calcul réel, STDV utilisateur non clarifiée. Aucune lecture2025/2026 dansC03. Prochaine proposition àrelire : [C04 snapshot00](NQ_C04_FIXED_MIDNIGHT_LEG_PROJECTION_PROTOCOL.md), aucun score lancé. [Verdict des PDF](USER_HOD_LOD_PDF_REVIEW_2026-11-26.md).
