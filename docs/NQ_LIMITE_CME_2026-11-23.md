# NQ1s : plafond26878,50 le23novembre2026
Recherche factuelle, aucun indicateur/alerte modifie.
La capture de John montre un plafond a26878,50 vers09:03-09:05NewYork. Verification reelle en1s par export TradingView du layout XnoIZcf0 ; reglage5s initial retabli par Undo apres collecte, script protege preserve.

## Cause verifiable
Le tableau CME du trade date23novembre2026 donne NQZ6, reference25126,50 et borne haute overnight26878,50 (valeur brute de table2687850). Front month TradingView observe NQZ2026, et NQ1!/NQZ2026 aux memes prix dans la watchlist.
Source officielle : https://www.cmegroup.com/trading/price-limits.html (section Equity Limits, ligne NQZ6).
Regle officielle : limites fermes hausse/baisse overnight7%, de17:00 a08:30CentralTime, soit18:00-09:30NewYork en novembre. https://www.cmegroup.com/trading/equity-index/us-based-equity-index-futures-price-limits-faq.html
La largeur7% repose sur la valeur de l indice sous-jacent au fixing, le milieu sur le fixing futures. Ne pas recalculer le niveau en multipliant simplement le dernier prix futures affiche par1,07. La table du jour est la reference observee.
A09:03-09:05NY, ce plafond est encore applicable. Un prix bloque au tick pres est donc attendu au niveau autorise maximum ; la regle explique la borne exacte. Cela ne demontre ni manipulation d un acteur ni trajectoire future programmee. La limite n oblige pas le marche a se retourner.

## Verification1s
903bougies exportees09:00:36-09:15:39NY. Fenetre09:03:00-09:06:00 exclusive :179bougies disponibles (ne pas inventer la seconde absente),33highs exactement26878,50, zerohigh au dessus. Premier contact09:03:52, dernier09:05:10 de cette fenetre. Maximum de tout l export26878,50.
Il s agit de bougies1s, pas de33transactions ni de33ordres ; pas de mesure de la file du carnet. Les timestamps de bougie ne determinent pas l ordre de chaque transaction a l interieur.
Reproduction : python -B -m research.kestrel.nq_limit_1s data/tradingview_swing100/nq_limit_1s.csv
Preuves : research/kestrel/nq_limit_20261123/verification.json et plateau.png. Empreinte du CSV complet preservee, brut local ignore.
Le premier export ne couvrait que09:09:43-09:14:54 et ne contenait pas le plateau ; collecte etendue ensuite a09:00. Aucun chiffre du plateau n est attribue au premier extrait.

## Nouvelle NVDA et limites d inference
TradingView affiche une nouvelle09:07NY sur le retour de Jensen Huang. AP le rapporte le23novembre, article https://apnews.com/article/39d4b34ffaa867b4e669893b5fd5028f . La tentative de lire le communique NVIDIA direct n a pas abouti ; ne pas annoncer une verification de premiere main du communique.
Annonce observee et reaction de marche ne prouvent ni information privilegiee, ni mouvement planifie, ni manipulation. Timestamp d un article ne suffit pas a prouver sa premiere diffusion au marche.
Impossible de retrouver un programme unique pilotant le marche a partir de bougies OHLC1s : plusieurs processus d ordre produisent les memes bougies. Carnet tick/MBO et messages d ordres seraient necessaires pour tester absorption, renouvellement de file ou soupcon de spoofing ; aucun acteur ni intention attribue ici. Record historique de volatilite non mesure sur cet extrait.

## Consequence pour Kestrel
Ne pas traiter un high repetitif sur la limite officielle comme preuve d une resistance statistique ordinaire ou d un algorithme secret. Un futur contexte de limite CME pourrait etre distingue dans la recherche ; aucune modification de C2 ni integration automatique effectuee.
