# I02 — sélectionner le moment, proposition bornée avant tout fit

26novembre2026,aprèsI01. **Texte seulement,aucun builder,fit,calibration ou scoreI02exécuté.** I01est clos :premierrejet8/155unionstrictementfuture,filtrevolume3/155,joint0 ;son budget est souvent consommé très tôt(tempsrestantmédian1255minutes pourpremierrejet). Ce constat motive un test de timing,pas une certitude qu'un meilleurmoment existe.

## Antécédents et portée

N07et racine022/hurdle donnent déjàune masse àl'absence d'extension àminuit ;racine048calibre des états àheurefixe. N18classe des candidatsH/Làminuit. C02calibre une unionfutureN14etn'a pas validé de filtre≥50%. Les PDF«HODtoLOD»affichent déjàun diagnosticintradayd'extrêmefait fondé sur un modèledevolatilité. La notion de survie n'est donc pas nouvelle. Différence précise proposée :score supervisé àCHAQUEconfirmationcausale,apprentissage/calibrationpréquentiels puis **premierfranchissement**souscapH/Lirrévocable,comparé àunehorlogeautonome ;pas une cartefigée00ni un meilleurévénementquotidien rétrospectif.

Réutiliser le générateurA1/A4C03/I01etles principes de poidsparjournéeN18 ;réutiliser les briqueslogit/sigmoid etla pénalisationcalibrationC02sans prétendre que sa cible oude sa fonction complète sont identiques. Pas de gain importé de ces études ni d'absence universelle de doublon ;registres/protocoles de ces antécédents relus.

## Candidat et cible

ÀchaquecloseconfirmantA1/A4,jusqu'àend−60min,un candidat par côté(égalitéinstantH1puisH4). Pas le filtre1,5/0,25deI01. Centre=H/Lobservé sur touteslesbarrescloses dupréfixe,figé seulementquand lapolitiqueémet. Un creux futur ou `c['first']`final n'estjamais une feature. Si le préfixe requis comporteuntrou,scoreindisponible àcetinstant,pas dequalitéfinalecouranteutilisée.

CibleH : `I(Hfinal-Hobservé<=20)` ;L : `I(Lobservé-Lfinal<=20)`. Les extrêmescomplets dominentleurspréfixes ;c'est exactement la captureduprixcourantobservéà±20,sousqualitécertifiable. Nommer cela **persistance danslatolérance**,pasabsenceexactedenouveaurecord. Rapporter aussi l'absenced'extensionexacte comme diagnostic ;les premièresoccurrencesstrictementfutures demeurent une métrique séparée,etune grande probabilité de persistance peut surtout reconnaître lepassé.

## Neuf entrées causales, une architecture

Pourchaquecôté :fractionelapsedessessionconnue ;âge(enfractiondedurée)deladernièreBARRECLOSEatteignantl'extrêmeobservé ;distanceentreclosecourantetextrêmeobservé/D20 ;extension signée del'extrêmeobservé depuislaréférenceH1/H4contestée/D20 ;log1p(volumerelatif de lasweepbarre) ;masquededisponibilitévolume ;sin/cosdel'heureNYcourante ;horizoncontesté/4. VolumerelatifetD20deleursseuleshistoirescloses ;volumeinconnu=placeholder0avecmasque0,pasvraieabsencevolumes. Pas de deltaagresseur ni de variablestarget/first/postfinales. L'âge est calculédepuis lepréfixe uniquement,pasdepuis lespremièresoccurrencesFINALES. OHLC5mn'offre pas uninstanttick.

DeuxlogistiquesL2(H/L),mêmesneufcolonnes,pénalitéslopes10/intercept1e−6 ;standardisationpondérée ajustée seulement surlepoolclos,moyenne/variance pondérées,pas surla totalité2017–2026. Refitpremièreséanceplanifiéedechaquemois,pool252dernièresséanceshistoriquescertifiables closes,min120,au moins20journéescontenantunpositifet20unnegatifparcôté. Chaquejournée a poidsTOTAL1parcôté réparti surses événements,aucunéquilibrage declasse. UnseulfitnumériqueNewton50pas,tol1e−8,gardesfinies ;échec=scoreindisponiblece mois,aucunparamètreréessayé. API/standardisation détaillées àtester etgeleravantfit.

Calibrationlogistique du scorebrut par côté,mêmespénalitésC02surintercept/pente(1e−6/10),**pentenonnégativeexplicitementnouvelle**,poids1parjournée. Dernières252journéesdeprévisionsvraimentout-of-time,labelsclosavantcutoff,min120jours et20jourspositifs/négatifs. Pasd'erreursin-sampleouLOO. L'implémentationC02actuelle est nonpondérée etn'imposepas cetteborne :onréutilise ses principes,**pasuneprétendueparitédecode**. Unecalibrationindisponible donne abstention,aucunscorebrut présentécommeprobabilitéfiable. Brier/logloss contrefréquencepasséeetn/groupesdejoursrapportés ;pas deconfianceproclamée sansvérification.

## Chronologie et un seul choix borné avant2026

Prévisionspréquentielles2017–2025,généréescommeellesauraientpuêtreémises,transformations/labelsfermésàchaquecutoff. Choisir un **seuil communH/L parmi{0,50;0,65;0,80}**,uniquerecherchediscrètepréannoncée,contrehorloge12hNYfixée. SélectionsurjointdePRIXCOMPLETSsurTOUTESlesdates2021–2023,absenceséchec ;égalité=seuilleplusbas,pas un seuil différent parannée,côtéou2026. Ces3politiquesdeseuils sont3essaisdedéveloppementàdéclarer,pas troispreuvesindépendantes. Geler le seuilavanttouteagrégation2026 ;2024/2025déjàréutilisésne constituentpas uneconfirmation.

ModèlesetcalibrateursfinauxapprisEXCLUSIVEMENTsurdeslabelsavant2026,puis **coefficients etstandardisations figés pour tout2026**. LesfeaturesD20/volumespeuventévoluer avec des donnéescloses reçues2026,maisaucunlabel2026n'entraîneou recalibrecesmodèles. AucuneréoptimisationaprèsJan2–Aug6,année désormaisdéveloppementréutilisé.

## Décision séquentielle et témoin

Premierévénementdontprobabilitécalibrée>=seuilgelé par côté émetsonextrêmeobservé,immuable ;unHOD/unLODdeuxTOTALmax. Pasdesecondessaiaprèsinvalidation,pas d'effacement,abstentionpermanente si aucunfranchissementavantcutoff. Unecopie complètedu signal est figée àémission.

Témoinautonome :émettre lesdeuxextrêmesobservés à**12:00NY**,aucloseexactdisponible,si cetinstantestdanslaséance et<=end−60min ;sinonabsentéchec. Aucunchoixdelameilleureheureaprèsrésultats. Mêmebudget2,fréquencespotentiellementdifférentesexplicitementrapportées. Un témoinauxmêmeshorairesavec lesmêmesextrêmesserait une DUPLICATION etnecompterapascommeétudeindépendante. I01premierrejet resteune référencearchivée,nonretunée.

## Tests et rapports obligatoires

Gelavantcodeetfitscores ;poisonbarres/labelsaprèschaquecandidat,pools/normalisations/calibrationstrictementcausaux,dernièreoccurrencepréfixevsfirstfinal,poidsjournée,ties,seuil/compteur2 etimmutabilité. Histoires2026nepeuventmodifierlescoefficients. Rapport155dates,5inconnues,H/L/joint/unioncompletsETstrictementfuturs,émissions/abstentions/précisionsconditionnelles,retardsdepuisextrême,bornes5min,distanceprixcourant,tempsjusqu'àclôture. Signaler explicitement lesreconnaissances tardives :unbonjointprix ne vaut pasanticipation. Comparaisonsappariées4semainesavec n,nombred'essais etlimites ;aucun50%présupposé.

Porte suivante :relireceprotocole,puisseulementimplémentation/tests etgelindépendantavantle premierfit. Ce texte n'enregistreaucuneréussite,n'autoriseaucunachat/compteetn'activeaucunindicateurTradingViewoualerte.
