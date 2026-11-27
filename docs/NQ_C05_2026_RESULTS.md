# C05 figé —2026autorisé et réutilisé

2janvier–6août2026,155séances,mêmescontrats/calendrierD20et5ciblesinconnues en échec. Aucun réglage ni nouveau fit,formule2024C05inchangée ;pas d’extrapolation après6août.

|Méthode|H|L|Joint|Union complète|Hfutur|Lfutur|Unionfuture|
|---|---:|---:|---:|---:|---:|---:|---:|
|baseline|39/155|50/155|3/155|86/155|8/155|12/155|19/155|
|placebo|39/155|48/155|3/155|84/155|8/155|11/155|18/155|
|projection|39/155|52/155|4/155|87/155|8/155|14/155|21/155|

baseline:unionfuture12.26%,IC95%[8.75;15.97]%;publications155/155,inconnues5,sélection0/1/2côtés{'0': 155, '1': 0, '2': 0},modifications réelles{'0': 155, '1': 0, '2': 0},erreurs{'H': {'n': 150, 'MAE': 143.01666666666668, 'signed_mean': -116.95333333333333}, 'L': {'n': 150, 'MAE': 170.35833333333332, 'signed_mean': 135.02166666666668}}.

placebo:unionfuture11.61%,IC95%[8.12;15.23]%;publications155/155,inconnues5,sélection0/1/2côtés{'0': 147, '1': 8, '2': 0},modifications réelles{'0': 147, '1': 8, '2': 0},erreurs{'H': {'n': 150, 'MAE': 144.02, 'signed_mean': -114.25}, 'L': {'n': 150, 'MAE': 173.90166666666667, 'signed_mean': 127.19833333333334}}.

projection:unionfuture13.55%,IC95%[8.75;18.49]%;publications155/155,inconnues5,sélection0/1/2côtés{'0': 148, '1': 7, '2': 0},modifications réelles{'0': 148, '1': 7, '2': 0},erreurs{'H': {'n': 150, 'MAE': 142.49333333333334, 'signed_mean': -116.94}, 'L': {'n': 150, 'MAE': 170.145, 'signed_mean': 135.40833333333333}}.

Projection moinsbaseline/joint:+1/155,+0.65pp,IC[+0.00;+1.95].

Projection moinsbaseline/future_sum:+2/155,+1.29côtés/100séances,IC[+0.00;+3.23].

Projection moinsbaseline/future_union:+2/155,+1.29pp,IC[+0.00;+3.23].

Projection moinsplacebo/joint:+1/155,+0.65pp,IC[+0.00;+1.95].

Projection moinsplacebo/future_sum:+3/155,+1.94côtés/100séances,IC[+0.00;+4.52].

Projection moinsplacebo/future_union:+3/155,+1.94pp,IC[+0.00;+4.52].

Les taux complets incluent des extrêmes déjàformés ;ils ne remplacent pas les captures réellement futures. Première occurrence de barre strictement après00,frontière séparée,pas heure exacte de tick. Plus de sources/scénarios ne sont pas optimisés.49variantes locales restent le compteur de méthodes ;ce lot est leur évaluation sur une nouvelle période désormais réutilisée. Pas de confiancecalibrée,d’activation,deproduction ni de50%joint revendiqué.

## Verdict audité

**21/155=13,55%union réellementfuture**,contre19/155=12,26%N14. Hfuture8inchangé,Lfuture14contre12 ;joint complet4/155=2,58%contre3/155=1,94%. Union complète87/155=56,13%inclut beaucoup de passé etne constitue pas56%anticipés.

Deuxjournées gagnées,aucune perdue pourunionfuture ;2discordances favorables/0défavorables. L’ICbootstrap95%de l’écart est[0;+3,23]pp :avec deux événements ajoutés et zéro perte observée,ce bootstrap est au bordzéro etne prouve pas un gain robuste. Ne pas promouvoir ni régler sur ces scores. 2026a été explicitement autorisé et est développement réutilisé.

Participation :{"projection": {"source_legs_available": 154, "confluence": 8, "selected_H": 2, "selected_L": 5}, "placebo": {"source_legs_available": 154, "confluence": 8, "selected_H": 2, "selected_L": 6}}. Septjours modifiés parP,148replis identiquesN14 ;le faible nombre de changements limite fortement les conclusions. Source/calendrier/contrat/D20identiques au contrôle ;les5inconnues demeurent en échec.

Audit indépendant155snapshots,310décisions et465lignes :bougies/calendrier/bornes/disponibilité/arrondis reconstruits,contrôleN14exact,flags temporels et captures vérifiés. Modèle de disponibilitéhistorique barend,pas certification de réceptiontempsréel.7tests ciblés PASS,dont équivalence etpoison. Aucun fit ajouté,aucune nouvelle extraction.

baseline:passé-seul67,mixte1,frontière0,contacts futurs niveauH/L104/95,zones107/99. Contacts≠captures.

placebo:passé-seul66,mixte1,frontière0,contacts futurs niveauH/L103/92,zones106/96. Contacts≠captures.

projection:passé-seul66,mixte2,frontière0,contacts futurs niveauH/L104/96,zones107/100. Contacts≠captures.

R2inchangé,pas de production/push. Prochaine priorité expliciteJohn :audit du volume/footprint accessible dans TradingView INTÉGRÉ,avec distinction estimationTV/bid-askréel. SourceCFTCsauvegardée et miseenattente. N18_2026reste éventuel etnonexécuté ;aucune grille de variante lancée.

Traçabilité des discordances :{"future_union": {"gained_dates": ["2026-01-07", "2026-04-03"], "lost_dates": [], "gained_count": 2, "lost_count": 0}, "joint": {"gained_dates": ["2026-04-03"], "lost_dates": [], "gained_count": 1, "lost_count": 0}, "H": {"gained_dates": [], "lost_dates": [], "gained_count": 0, "lost_count": 0}, "L": {"gained_dates": ["2026-01-07", "2026-04-03"], "lost_dates": [], "gained_count": 2, "lost_count": 0}}. Niveaux/erreurs/premiersinstants et bougies sources sont conservés uniquement dans le journal privé paired_difference_trace.json ;aucun réglage d’après ces cas.
