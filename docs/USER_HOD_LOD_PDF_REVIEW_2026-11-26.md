# Lecture des deux PDF HOD to LOD — 26 novembre 2026

Verdict : **partiellement utiles**. Le cœur propose une carte de volatilité et des quantiles d'excursions depuis l'ouverture. Ce n'est ni une preuve de capture des prix HOD/LOD NQ à±20points, ni une définition des projections de jambes négatives de John. Aucun code fourni n'a été exécuté, compilé dans TradingView ou installé. Aucun nouveau modèle ajusté à partir de cette lecture.

## Sources privées et méthode

Guide `C:/Users/John/Downloads/HOD to LOD.pdf`,22pages,671850octets, SHA256 `15b391fb5ba8a0996e2eae52da939417b07bf66633f0f3b02cf3eb11b9e44cb2`.
Code `C:/Users/John/Downloads/hod to lod pine v6.pdf`,4pages,340055octets, SHA256 `e8162d211993c90b6ad17388058575be2a03a6a18241c470440a919dc8e744e1`.

Extraction pypdf et rendu Poppler de toutes les pages ; guide relu en texte et planches, code inspecté statiquement avec agrandissements du noyau journalier. La mise en page du code est très comprimée : les extraits normalisés des ligatures servent àla lecture, pas àune compilation certifiée. Originaux, textes extraits et rendus restent privés sous `data/databento/user_hod_lod_pdf_20261126/`, hors Git. Cette revue porte particulièrement sur les formules, retards, publication et signaux ; ce n'est pas un audit d'exécution exhaustif de toutes les branches de l'interface.

## Ce qui est réellement défini

Guide p2 et code p1 : variance Garman–Klass, somme intraday15min, désaisonnalisation par jour de semaine, HAR1/7/30, mélange DVOL optionnel. Le code utilise `vGK=0.5*log(H/L)^2-(2*log(2)-1)*log(C/O)^2`, puis une prévision positive de variance. Le repli GK journalier et le redimensionnement de couverture intraday ne constituent pas une réparation certifiée de trous de capture.

Code p1–2, carte créée au changement de journée UTC :

`Hhat=O*exp(+mH*sigma)` ; `Lhat=O*exp(-mL*sigma)`.

`sigma` est une volatilité de rendements logarithmiques prévue, `mH/mL` sont des quantiles historiques des extensions normalisées `log(H/O)/sigmaToday` et `log(O/L)/sigmaToday`. Ce ne sont pas des multiples d'amplitude d'une jambe A→B. Le guide p21 définit aussi sigma comme taille d'un mouvement journalier ; il ne fixe aucun placement0/1 d'une jambe ni les coefficients−2à−4,5 de John.

Guide p2–3 : HOD50,80,90,95 désignent approximativement des niveaux atteints50%,20%,10%,5%des journées. **Une fréquence de touche de20% n'est pas une probabilité de20%que le sommet final soit dans une zone de40points.** Les quantiles marginaux ne donnent pas automatiquement une probabilité jointe H/L. Les blocs sont±20%de la distance logarithmique d'ouverture dans le code, donc une largeur variable ; notre tolérance reste±20points NQ.

L'ancre est l'open de la nouvelle journée crypto00:00UTC. Cela correspond à19hNY en hiver et20h en été, pas à00hNY ni à18hGlobex. Les horaires H4 présentés19/23/03/etc au guide p2 sont une conversion saisonnière ; code p3 ancre les H4 sur00/04/08/12/16/20UTC. Le code prend `open` sur la première barre de la nouvelle session ; sa disponibilité exacte ne se transfère pas ànotre source OHLCV agrégée sans preuve.

## Retards et risques d'interprétation

Code p1 : `sigToday=sigNext[1]`, puis le tuple complet de `dailyModel()` renvoie des champs retardés `[1]`, avant l'appel journalier `lookahead_on`. **Le seul mot lookahead_on ne prouve donc pas une fuite.** Le motif décalageHTF+lookahead est documenté par [TradingView](https://www.tradingview.com/pine-script-docs/concepts/other-timeframes-and-data/). L'alignement du `request.security(ivSym,'D',close)` imbriqué et la disponibilité du flux IV restent àvérifier en exécution ; cette lecture ne certifie pas une absence générale de repaint.

Les fonctions timing/week mettent leurs historiques àjour après construction des sorties courantes ; elles nécessitent néanmoins une vérification des limites de session et de la sémantique realtime. Leur utilisation de `barstate.isconfirmed` dans des expressions demandées mérite un contrôle : [la documentation officielle](https://www.tradingview.com/pine-script-docs/concepts/bar-states/) indique que cette variable ne fonctionne pas dans `request.security`.

Code p2 : niveaux journaliers mémorisés àla création de session ; lignes arrêtées et boîtes supprimées quand touchées. Ce changement de dessin est distinct d'un déplacement de prix. Les diagnostics restants/max80 et certains stops depuis le prix courant sont recalculés intraday ; ils ne sont pas la carte fixe initiale.

Guide p7–9/code p2 : A/R/É attendent deux barres de confirmation ; C attend la barre suivante. Un signal invalidé est supprimé. Une étiquette placée sur sa barre d'origine n'était donc pas connue confirmée àcet instant. Les historiques visuels des survivants ne permettent pas de compter tous les faux signaux. Les conditions utilisent de vrais champs footprint/delta et volumes par niveau ; nos OHLCV ne fournissent pas ces champs. Un volume de bougie signé ne les remplace pas, et l'identité d'un acteur passif n'est pas observable par cette règle.

## Preuves annoncées et limites

Guide p13–14 :672séances Bybit30min et3736bougiesH4 rapportées pour touches et stops. Ni séries de prévisions horodatées, ni période détaillée, ni découpage indépendant reproductible fournis dans ces PDF. Aucun transfert démontré àNQ. Les pages17–18 reconnaissent que les repères footprint ne sont pas mesurés. Les simulations de trajectoires/first-passage évaluent leur modèle ; elles ne prouvent pas sa validité empirique. Une loi de l'arcsinus et les approximations browniennes nécessitent leurs hypothèses, pas une application universelle aux extrêmes NQ.

Le guide p15 présente trois familles comme indépendantes ; cette indépendance n'est pas établie, notamment entre deux résumés des mêmes prix. Les recommandations de fenêtres plus longues p19 ne justifient aucune optimisation rétrospective de nos paramètres.

## Antécédents et apport concret

Racine `MARKET_MATH_V8_PROTOCOL.md`/`src/features/market_math.py` et modèles de volatilité comportent déjàGK/YZ/HAR, réflexion et lois brownienne/t4 ; N12 a testé des ponts conditionnels. N03 représente centre/logrange ; C02 a séparé score et calibration effective sans confiance validée. La carte des PDF est une référence lisible de calibration des excursions, pas une nouvelle information de marché ni une solution éprouvée àces échecs. Elle ne remplace pas les définitions de sweepH1/H4 deC03 et ne résout pas STDV.

Si une reproduction est retenue ultérieurement, premier protocole borné : reproduire seulement le noyau fixe GK/HAR+quantiles, sans DVOL absent ni footprint inventé ; prouver les retards jour/session et poison des données postpublication, fixer l'ancre honnêtement disponible NQ et la règle de calibration avant tout score. Rapporter séparément calibration des TOUCHES et captures H/L/joint/future à±20points. Les blocs variables des PDF ne deviennent jamais notre cap. Pas de grille des fenêtres180/365/730 ni d'empilement d'options après résultats. Cette reproduction reste proposée, non exécutée ; priorité suivante : protocole unique de projections causales snapshot00, àrelire avant calcul.
