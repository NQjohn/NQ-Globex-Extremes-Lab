# NQ30s : confluences des swings d au moins100points
23novembre2026. Recherche seule ; aucun changement T1/T2/R2/R20 ni alerte/webhook. John confirme NQ et100points d indice, soit400ticks.

## Resultat utile
Les origines de grands swings se distinguent surtout par le depassement puis retour dans le range recent, l eloignement du prix et l essoufflement du momentum. Un RSI2m extreme n est pas une condition commune a tous : il manque sur environ69% des grands swings correspondants. Le volume eleve commun aux deux exemples n est pas discriminant dans la semaine.
Aucune nouvelle condition n est integree : les confluences ne forment pas une regle qui capture tous les grands swings avec peu de faux positifs.

## Donnees et horloges
Export TradingView UI CME_MINI:NQ1!30s ETH/B-ADJ,16novembre07:11:30NY a23novembre08:37:30NY,13973bougies cloturees apres retrait de la derniere bougie en cours. Volume natif ajoute temporairement pour export puis retire. Vue intraday retablie. Pas de nouvelle acquisition Databento ; aucun historique NQ1s local trouve.
Contextes calcules a la cloture de la bougie origine. RSI30s7 courant ; RSI2m7 exporte par R2, dernier2m cloture AVANT ouverture de la30s ; RSI5m14 et15m14 reconstruits sur buckets complets avec meme horloge. Aucun RSI HTF en formation. Un seuil/volume/rejet de la bougie origine n est connu qu a sa cloture.
Les RSI/ATR standards continuent leur etat sur les barres observees aux interruptions de session. La version initiale qui reinitialisait ces contextes est conservee sous v1_reset_context/, statut remplace. Reconstitution2m depuis un extrait tronque peut differer au prechauffage (max23,38pts, NON erreur appliquee aux signaux car RSI2m exporte utilise). Les autres RSI reconstruits ont leurs prechauffages exclus, mais aucune equivalence Pine exhaustive revendiquee. Les fenetres structurelles exigent une continuite et les labels censurent les trous.

## Deux analyses a ne pas melanger
1. Grands swings alternes : un sommet est confirme quand une cloture a baisse d au moins100pts depuis le plus haut suivi ; inverse pour un creux. Pas de limite horaire. Reinitialisation aux trous de cotation.185origines confirmees,168 correspondent exactement a un pivot local10avant/2apres.17origines rapides ou sans pause de2bougies manquent dans cet univers : ne pas pretendre les avoir toutes analysees. Les confluences ci-dessous portent sur les168 correspondances disponibles.
Ces origines sont identifiees retrospectivement ; l heure de confirmation100points n est pas une alerte au sommet. Sur une bougie ambigue initiale pouvant confirmer les deux sens, reinitialiser. Une inversion amorce le suivi du prochain extreme au CLOSE, sans inventer l ordre intrabougie.
2. Comparaison de tous les pivots locaux : apres leur confirmation2bougies, atteindre100pts depuis l origine avant depassement de cette origine d au moins1tick, au plus60min apres origine. Le prix de confirmation n est PAS le prix origine : une partie du mouvement est deja passee. Ce label n est ni un trade ni un winrate.343pivots passent ce label,337groupes descriptifs5min/25pts ; plusieurs peuvent appartenir au meme grand swing. Cas deja100a confirmation(12), trous/fin(16), ordre simultane des deux barrieres(0) separes ; pas assimiles a des echecs.
Le comparateur major_comparison.json confronte les origines de grands swings alternes aux autres pivots, en bornant chaque segment aux premiere/derniere origines majeures confirmees pour ecarter les queues non resolues. Il est descriptif, ajoute apres l analyse initiale ; pas une nouvelle validation.

## Confluences des grands swings vs autres pivots
Denominateurs a disponibilite egale ; les pourcentages indiquent la PRESENCE du critere, pas la probabilite de reussite.
|Confluence|Grands swings correspondants|Autres pivots|
|---|---:|---:|
|Rejet >=0,4ATR|120/168 (71.4%)|68.6%|
|Depassement et reintegration du range des15min precedentes|109/166 (65.7%)|35.6%|
|Eloignement SMA120 >=3ATR|100/161 (62.1%)|33.2%|
|Divergence RSI30s|78/166 (47.0%)|25.3%|
|RSI5m14 <=40 long/>=60 short|75/166 (45.2%)|18.9%|
|RSI2m7 <=25 long/>=75 short|52/168 (31.0%)|9.7%|
|Volume >=1,5x moyenne precedente20|52/166 (31.3%)|33.5%|

Le range15min signifie le maximum/minimum des30bougies30s precedentes, depasse puis reintegre a la cloture. Ce n est PAS le filtre sweep d un pivot15m HTF et pas une obligation integree a l indicateur.
La SMA120 est la moyenne des clotures sur60minutes. L eloignement>=3ATR se mesure du cote de l exces avant retournement, avec ATR14 natif30s.
Divergence : prix fait un nouvel extreme par rapport au precedent pivot du meme sens confirme (moins de60min), mais RSI30s7 ne confirme pas. Pas de detection avec un pivot encore futur.
Rejet : distance close-low pour creux / high-close pour sommet, pas seulement longueur de meche. Il est frequent aussi sur les petits pivots, donc peu discriminant seul.
Confluences Kestrel : etats des zones exportes par R2, sans extrapoler les donnees absentes.14/168grands swings ont>=2versions de rectangles,4/168un rectangle frais. Les lignes rapprochees ne sont pas exportees et ne sont PAS mesurees dans cette nouvelle etude. Les zones de versions ne sont pas des confirmations independantes.

## Les deux exemples du23novembreNY
-07:47,creux25824 : RSI30s27,44, RSI2m35,09, RSI5m27,81 ; divergence30s, volume>=1,5x, rejet0,684ATR, extensionSMA120>=3ATR. Range15min depasse/reintegre. RSI2m25 echoue.
-08:20:30,sommet26016 : RSI30s71,56, RSI2m75,49, RSI5m59,44 ; meme divergence, volume, rejet0,569ATR et extension. Pas de reintegration du range15min sur cette bougie. RSI5m60 echoue.
Le groupe divergence+volume+rejet+extension commun aux deux est POSTHOC. Dans les19-20novembre,29pivots sont retenus mais4seulement sont des origines de grands swings, soit13,8%, contre13,85% a disponibilite egale. Il ne generalise donc pas sur ces journees. Il ne conserve que4/77grands swings disponibles. Ce contre-exemple interdit de le livrer comme filtre fiable a partir des deux belles captures.

## Controle temporel des hypotheses initiales
Seuils fixes avant calculs :15criteres simples et105paires.16-18novembre developpement,19-20controle temporel interne,22-23descriptif, exemples exclus du choix.
Aucune paire ne satisfait le critere annonce :>=20observations,>=10labels100pts et>=40% des labels100pts conserves en developpement avec une meilleure proportion que la base disponible. Aucun finaliste remplace apres observation du controle.
Pour le label60min, la reintegration du range15min passe de20,8% contre18,4% en developpement a29,6% contre23,8% au controle ; elle conserve43% puis48% des positives disponibles. C est une piste, pas un filtre suffisant. RSI5m40/60 :27,8% au controle contre23,8%,44/139positives conservees. Divergence :27,8% contre23,7%,45/138conservees. Les statistiques des grands swings alternes sont differentes et donnees dans major_comparison.json : ne pas interchanger les denominators.
Une semaine, observations correlees, beaucoup de criteres observes, pas de vrai echantillon futur independant. Le100pts absolu depend du regime de volatilite ; a etendre avec sensibilites d amplitude/duree sur davantage de seances. Aucune promesse de capter tous les extremes.

## Reproduire
Entree locale gelee ignoree : data/tradingview_swing100/nq30s_20261116_23.csv. Empreinte dans provenance.json et results.json. Le CSV complet n est pas publie.
python -B -m research.kestrel.swing100_confluences data/tradingview_swing100/nq30s_20261116_23.csv
python -B -m research.kestrel.swing100_major data/tradingview_swing100/nq30s_20261116_23.csv
python -B -m research.kestrel.swing100_comparison data/tradingview_swing100/nq30s_20261116_23.csv
python -B -m research.kestrel.plot_swing100
python -B -m unittest research.kestrel.test_swing100_major
Cinq tests causaux passent (seuil cloture, alternance, ambiguite intrabougie, trou, invariance du passe). Integrite projet et60references developpement passent ;5ecarts independants connus subsistent. Banc marches par defaut --require-exact echoue avec6ecartsES/SI, fixtures distinctes.
