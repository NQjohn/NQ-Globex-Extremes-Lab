# Méthodologie

HOD/LOD portent sur toute la séance Globex. Les zones utilisent des bornes inclusives.
Les noms SHORT/LONG désignent des niveaux statistiques et aucune exécution.
A : coupure à 18:00 NY ; B : coupure à minuit NY. OHLC d'une barre uniquement après
sa clôture ; l'open isolé exige un événement d'ouverture horodaté. La baseline prudente
emploie la dernière clôture disponible, explicitement distincte du tick d'ouverture.
ATR : moyenne des 14 premiers TR comme graine Wilder, puis récursion (13*ATR+TR)/14 ;
SMA14 et horizons 7/20/30 à comparer. Aucune séance encore ouverte dans l'ATR.
Un changement de contrat brut réinitialise le calcul et son échauffement.

W1=50 ; W2=50*P/27000 ; W3=50*ATR/ATRref ; W4=W3 ;
W5=50*(P/27000)^alpha*((ATR/P)/(ATRref/27000))^beta.
ATRref nul bloque W3/W5. Aucun élargissement après résultat. Arrondi au tick .25,
largeur totale <= cap. Paramètres figés avant publication.

Baselines : ancre +/- .5 ATR ; distances HOD/LOD médianes normalisées par ATR ;
intervalle marginal empirique de masse maximale. L'optimisation conjointe et la
calibration ne sont pas encore implémentées ; aucune probabilité calibrée annoncée.
Le modèle minuit respecte les extrêmes déjà vus. Diagnostic séparé des extrêmes
futurs et du statut déjà formé, sans conditionner la métrique principale sur le succès.
