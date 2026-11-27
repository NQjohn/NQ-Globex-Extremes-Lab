# Faisabilité du catalogue de rejets — diagnostic rétrospectif

Demandé après les résultatsI02 ;les premiers recomptagesdu pilote sont déjàconnus. **Pas un préenregistrementindépendant,pas un nouveau modèle,aucun fit.** Toutes155dates2026/inconnueséchec,cutoffend−60inchangé.

Deuxcatalogues distincts :6136candidatsI02(dédoublonnés par côté/instant,H1prioritaire,featuresindisponibles incluses) etTOUTESlesconfirmationsI01H1/H4sansmasquageH4. Deuxcentres :mècheinitiale dechaquesweep ;extrêmeobservéducôtéaucloseconfirmant. Ajouterexplicitement pour cediagnostic laseulecondition `abs(close_confirmation-centre)<=20`. Capturefinale=erreur<=20,toléranceutilisateurinchangée. Ne pas réécrire I01/I02primaireaveccettecondition.

Parsession/côté,existence d'au moinsuncandidat admissiblecapturantlefinal ;H/L/joint/union sur155. Séparerl'existenced'une capture dont premièrebougie finale eststrictementfuture,passéeoufrontière. Cesensemblespeuvent sechevaucher entrecandidats ;pour délaischoisir uniquement lepremiercandidatqualifiantparheure/horizon/id,mais après lecturedufinal doncORACLE,pasprédiction. Rapportercomptecandidatsproches,connus/inconnus,distances,délais ettempsrestants ;cataloguecapturesansconditiondeproximitécommecontexte pourisoler l'effetdelacondition,sansgrille de distances.

La doubleexistence reste un plafondDUCATALOGUEsurcesdonnées souscescontraintes,ni une performancesélectionnable ni une impossibilitéuniverselle. Le registreI01etles6136snapshotsseront comparéspourquepriorityH1necachepasuneconfluenceH4. Aucune heure/cible/largeur modifiée,aucunseuil optimisé. Toutnouveaufitattendce diagnostic.
