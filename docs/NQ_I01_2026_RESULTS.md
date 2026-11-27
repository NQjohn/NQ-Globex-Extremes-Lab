# I01 — deux signaux intraday maximum,2026réutilisé

155séances2janvier–6août,5ciblesinconnues en échec. PremierdéclenchementH/Lirrévocable,confirmation5min,aucuneémission aprèsend−60min. Volume total agrégé,pas deltaagresseur. Trois politiques,aucun fit ou réglage après score.

|Politique|Signaux|JoursH/L/deux|H|L|Joint|Union|Hstrict|Lstrict|Jointstrict|Unionstricte|
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|first_rejection|304|152/152/151|10/155|9/155|0/155|19/155|5/155|3/155|0/155|8/155|
|effort_rejection|226|109/117/85|6/155|2/155|0/155|8/155|2/155|1/155|0/155|3/155|
|matched_running_extreme|226|109/117/85|32/155|32/155|2/155|62/155|2/155|4/155|0/155|6/155|

first_rejection :{"conditional": {"H": 0.06578947368421052, "L": 0.05921052631578947, "joint": 0.0}, "recognized_past": 11, "boundary_captures": 0, "distance_current": {"n": 304, "quantiles0_25_50_75_90_100": [1.5, 8.0, 12.75, 22.75, 34.0, 111.0], "mean": 17.663651315789473}, "minutes_until_close": {"n": 304, "quantiles0_25_50_75_90_100": [410.0, 1185.0, 1255.0, 1335.0, 1365.0, 1370.0], "mean": 1226.233552631579}, "recognition_delay_lower": {"n": 11, "quantiles0_25_50_75_90_100": [0.0, 0.0, 5.0, 5.0, 5.0, 95.0], "mean": 10.909090909090908}, "recognition_delay_upper": {"n": 11, "quantiles0_25_50_75_90_100": [5.0, 5.0, 10.0, 10.0, 10.0, 100.0], "mean": 15.909090909090908}, "strict_lead": {"n": 8, "quantiles0_25_50_75_90_100": [25.0, 36.25, 57.5, 192.5, 412.99999999999994, 700.0], "mean": 169.375}, "errors": {"H": {"n": 150, "quantiles0_25_50_75_90_100": [0.0, 114.875, 218.5, 340.5625, 479.47499999999985, 1005.75], "mean": 253.89833333333334}, "L": {"n": 150, "quantiles0_25_50_75_90_100": [0.0, 90.125, 204.25, 427.1875, 592.0999999999999, 1339.5], "mean": 276.56166666666667}}, "future_contacts": 285, "future_zone_contacts": 300}

effort_rejection :{"conditional": {"H": 0.05504587155963303, "L": 0.017094017094017096, "joint": 0.0}, "recognized_past": 5, "boundary_captures": 0, "distance_current": {"n": 226, "quantiles0_25_50_75_90_100": [4.0, 12.0625, 18.5, 27.75, 49.625, 111.25], "mean": 24.001106194690266}, "minutes_until_close": {"n": 226, "quantiles0_25_50_75_90_100": [60.0, 666.25, 1010.0, 1195.0, 1275.0, 1370.0], "mean": 914.2256637168142}, "recognition_delay_lower": {"n": 5, "quantiles0_25_50_75_90_100": [0.0, 0.0, 0.0, 5.0, 110.00000000000001, 180.0], "mean": 37.0}, "recognition_delay_upper": {"n": 5, "quantiles0_25_50_75_90_100": [5.0, 5.0, 5.0, 10.0, 115.00000000000001, 185.0], "mean": 42.0}, "strict_lead": {"n": 3, "quantiles0_25_50_75_90_100": [40.0, 57.5, 75.0, 387.5, 575.0, 700.0], "mean": 271.6666666666667}, "errors": {"H": {"n": 109, "quantiles0_25_50_75_90_100": [0.0, 127.75, 214.0, 333.25, 506.3, 946.75], "mean": 258.9105504587156}, "L": {"n": 116, "quantiles0_25_50_75_90_100": [13.75, 104.875, 203.125, 366.5, 531.125, 1398.5], "mean": 263.64008620689657}}, "future_contacts": 209, "future_zone_contacts": 220}

matched_running_extreme :{"conditional": {"H": 0.29357798165137616, "L": 0.27350427350427353, "joint": 0.023529411764705882}, "recognized_past": 58, "boundary_captures": 0, "distance_current": {"n": 226, "quantiles0_25_50_75_90_100": [4.75, 23.3125, 58.0, 133.1875, 244.25, 739.25], "mean": 100.33296460176992}, "minutes_until_close": {"n": 226, "quantiles0_25_50_75_90_100": [60.0, 666.25, 1010.0, 1195.0, 1275.0, 1370.0], "mean": 914.2256637168142}, "recognition_delay_lower": {"n": 58, "quantiles0_25_50_75_90_100": [0.0, 205.0, 395.0, 638.75, 901.5, 1315.0], "mean": 444.13793103448273}, "recognition_delay_upper": {"n": 58, "quantiles0_25_50_75_90_100": [5.0, 210.0, 400.0, 643.75, 906.5, 1320.0], "mean": 449.13793103448273}, "strict_lead": {"n": 6, "quantiles0_25_50_75_90_100": [10.0, 48.75, 110.0, 216.25, 470.0, 700.0], "mean": 201.66666666666666}, "errors": {"H": {"n": 109, "quantiles0_25_50_75_90_100": [0.0, 0.0, 125.5, 275.25, 407.85, 856.25], "mean": 174.8577981651376}, "L": {"n": 116, "quantiles0_25_50_75_90_100": [0.0, 11.25, 126.5, 283.375, 484.75, 1339.5], "mean": 193.9051724137931}}, "future_contacts": 168, "future_zone_contacts": 176}

Effort moinsfirst_rejection/joint:+0/155,+0.00pp,IC95%[+0.00;+0.00].

Effort moinsfirst_rejection/union:-11/155,-7.10pp,IC95%[-12.86;-1.88].

Effort moinsfirst_rejection/strict_joint:+0/155,+0.00pp,IC95%[+0.00;+0.00].

Effort moinsfirst_rejection/strict_union:-5/155,-3.23pp,IC95%[-6.62;+0.00].

Effort moinsmatched_running_extreme/joint:-2/155,-1.29pp,IC95%[-3.87;+0.00].

Effort moinsmatched_running_extreme/union:-54/155,-34.84pp,IC95%[-41.29;-28.75].

Effort moinsmatched_running_extreme/strict_joint:+0/155,+0.00pp,IC95%[+0.00;+0.00].

Effort moinsmatched_running_extreme/strict_union:-3/155,-1.94pp,IC95%[-3.87;+0.00].

Le témoin extrême courant reprend les mêmes instants et côtés ;il teste le prix,pas une politiqueautonome de timing. Premierrejet est autonome. La capturecomplète peut reconnaître un extrême déjàpassé ;strict exige premièrebougie finale APRÈS émission,frontière exclue. Les délais sont des bornes5min,pas des ticks. Les distancescourantes ettempsrestants empêchent de présenter une annonce tardive comme anticipation. Sourcesetméthodesdiffèrent du protocolefixeN14/C05 ;pas de confirmationindépendante,de50%garanti,d’alertes ou deproduction.

## Verdict du premier essai, sans retuning

Premierrejet :19/155=12,26%unioncomplète,8/155=5,16%unionstrictementfuture,0joint. Filtrevolume/petitcorps :8/155=5,16%unioncomplète,3/155=1,94%unionfuture,0joint. Le filtre dégrade ce premieressai ;ne pas baisser sonseuil ni chercher une heure gagnante danscesrésultats.

Extrêmecourant auxmêmesheures :62/155=40%unioncomplète,mais6/155=3,87%unionfuture et0jointstrict ;jointcomplet2/155=1,29%.58capturesdecôtésreconnaissentdesextrêmesdéjàpassés. Leur délai médian depuisla premièrebougieextrême est395à400minutes ;ce témoin ne démontre pas une anticipation de40%. Soncentreestà58points médians duclosecourant sur l’ensembledes226signaux,contre18,5pourlefiltre. Les distances spécifiquement surcapturespassées etanticipées figurent dans timing_supplement.json.

Audit :10253tentatives enregistrées,756signaux audités ;normalisateurs20jours/heure reconstruits,sources/bornes/référencesetpremierschoix vérifiés,cap2total/unparcôté etbuffer60min contrôlés. Portée :événements enregistrés etpremierschoixparmieux,pas preuveindépendante de complétude de tous démarrages ni certificationfournisseur.5testsPASS,dontmêmepréfixe etdeuxsuitesopposées gardentlesmêmessignauxémis etlecompteur2. Signaux copiés àémission,aucune référence mutable substituée plus tard.

Les heures sont issues debarrescloses,cetteexpérience est un replay2026réutilisé,pas un flux live certifié. SourcevolumeDatabentoagrégée ;aucunfootprintagresseur généré. TradingViewa été inspecté danslepanneau :mode agrégé,mode tickpayantnonacheté,CSV357lignessansvolume/delta. R2/alertes/productioninchangés. Les travauxfixes49variantes etI013politiques sont comptés séparément. CFTCpause418rapportsacquis,sansfeatureoufit.

Prochaine décision scientifique :fermer ce premierfiltre négatif. Le principalécart observéest entre reconnaissance etanticipation ;un simple rejet n’identifiepas quel événement sera l’extrêmefinal. Toute évolution de timing/flux doit avoir une hypothèse et un protocole distincts,aveccompteur2séquentiel ;pasun meilleurévénement rétrospectif ni une nouvellegrillepourréécrirece résultat.
