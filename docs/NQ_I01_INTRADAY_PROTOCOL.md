# I01 — premier rejet causal et effort/résultat, gel avant scores

26novembre2026. Premier test intraday sur155sessions2janvier–6août2026 déjàréutilisées,même calendrier/contratQ01et5ciblesinconnues,aucun retrait.49variantesfixes antérieures ;**trois politiques intraday** distinctes du compteurhistorique,aucune grille ni nouveau fit.

Source :OHLCV5minoutrightDatabento local2025–2026 autorisé. Volume=total agrégé réellement fourni,pas achats−ventes. TradingView intégré inspecté :NQ1!CME_MINI,5m,ETH,B-ADJcoché ;footprintUp/downpricevolume. Le mode tick déclenche un upsellUltimate(comptePremium),aucunachat. Export357barresNov25–26sansvolume/delta,donc PAS un jeufootprint. Le graphique a été restauré àCandles5m ;R2/alertes nonmodifiés. Aucun mélange ducontinu ajusté avec l'outrightdu test.

Événement :réutiliserEventBookC03A1/A4(ignorerB/Cmidnight). DernierH1/H4clos àl'INSTANTde débutsweep,ancrage18NY,référence ne contenant pas la barre, mêmecontrat. Franchissement d'aumoins1tickaveccloseprécédentàl'intérieur,puis réintégrationSTRICTEparclose danslasweepbarreoules2suivantes. Référence figée pendanttentative,trou/pausecensure ;pas d'ordreH/Lintrabougieinventé. Disponibilité=enddebarreconfirmante. Centre=**mècheinitiale du sweep**,connu àsonclose,mais publié seulement àconfirmation ;jamais signal rétrodaté àlamèche. Un seul événement par côté/instant :horizonH1puisH4PARMIlesévénementsqualifiants pourlapolitique.

Horaires :toute séance active,mais **aucune émission après endcalendaire−60minutes**,borneincluse. Pas de signal declôture. Le capde deux est un état chronologique irréversible,un emplacementH/unL ;aprèsémissioncôtéverrouillé. Deuxcôtés simultanés permis maispasordre tick supposé. Aucunajustementdelimiteaprèsrésultat.

Effort/résultat préfixé :Vdelasweepbarre / volumehoraireusuel >=1,5 ET `abs(close-open)/(high-low)<=0,25`,range>0. Usuel=médiandes20dernièresséancesclosesQ01connues desmédiantesdevolume5min danslamêmeHEUREcivileNY ;au moins10deces20séancesavecsource validepourcetteheure,sinon indisponible(aucunzéroinventé). Chaque journéehisto utilise soncontrat réellementchoisi,volumeencontratsNQidentique ;pas de soustraction deprixentrecontrats. Historiqueinitial2025construit sansscores2025. Son dernierenddoit êtreAVANTouverturedelaséanceprévue ;pas de source courante définitive àl'initialisation. Levolumede lasweepbarre n'estutiliséqu'aprèssonclose ;le normalisateur est déjàgelé avantcettebarre. Ce filtre combine effort etpetitcorps,neprouve ni absorption ni causalité d'unseul facteur.

Troispolitiques :

1. `first_rejection` :premièreconfirmationA1/A4dechaquecôté,aucunfiltrevolume/corps.
2. `effort_rejection` :premièreconfirmationdontlasweepbarresatisfaitlefiltre,unecaseH/Lirrévocable.
3. `matched_running_extreme` :EXACTEMENTleshoraires/côtésdelapolitique2,centres=H/Lobservés surlesbarrescloses depuisouvertureàl'émission. Mêmefréquence ;témoin deNIVEAU,**pas une politiqueautonome de timing**. Les valeurscourantes sont observées,sansvraifinalfourni.

Rapporter n,signtotal/jour<=2,fréquencesH/L/lesdeux,précisions conditionnellesH/L/joint,counts/ratesglobauxH/L/joint/union,strictH/L/joint/union,capturesdéjàpassées/frontière,contacts futurs,sources/inconnues/replis. Pourchaquesignal :prixcourant(closeconfirmant),distanceaucentre,tempsjusqu'àclôture>=60min,etpour capturespasséesdélai depuistruepremièrebougieextrême sousformeintervalle[émission−barend,émission−barstart],pasinstanttick. Pouranticipations,leadfirstbar rapporté. Erreursenpoints surciblesconnuesavecn. ICappariésdescriptifs4semaines2000seed26011pourcontrastesjoint/union/strict ;l'échantillon2026estdéveloppement. Pasdesélectiond'unmeilleurseuil/temps/règleaprèsces155dates.

Tests :premierdéclenchement/cap2/immutabilité,cutoff−60,seuilsfrontières,prioritéhorizonsqualifiants,sourcefutureinterdite,poisonlabelsaucunintrusiondansl'état. Gelscript/protocole/sourcesavantcalcul,ledgerprivédechaquesignal ;auditindépendantdesprix/horodatagesetcomptages. Mêmeunrésultatnégatifdoitêtrelivré,pasremplacéparunenouvellegrille.
