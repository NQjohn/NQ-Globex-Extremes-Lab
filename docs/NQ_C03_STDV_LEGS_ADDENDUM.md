# C03 — ajout STDV, jambes et alignements (formule utilisateur àclarifier)

26novembre2026. John demande les niveaux **−2,−2,25,−2,5,−3,−4,−4,25,−4,5**, plusieurs jambes dont les projections s’alignent, et une petite proposition propre. **Aucun comptage, fit, score ni choix de jambe effectué.** Le chat pilote attend la clarification STDV=projection d’amplitude/Fibonacci ou écart-type statistique, et placement0/1. Ne pas trancher àsa place ; ce volet attend cette réponse. Les définitions H1/H4 du protocole principal restent examinables indépendamment.

## Conventions réellement retrouvées

| Source versionnée consultée | Convention observée | Limite |
|---|---|---|
| Kestrel, copies référencées par `research/indicators/reference_sources_v4.json` du laboratoire | Estimations journalières GK/YZ/HAR retardées, et séparément écart-type de clôtures pour un canal | Volatilité statistique/retours, pas preuve du placement0/1 d’une jambe STDV utilisateur |
| `josh_hod_lod__src__Josh_actif.pine`, blob80031d6d933e51aa33e799713fd6bc70564af7b7 | Canal autour d’une moyenne, écart-type population des clôtures multiplié par un coefficient | Pas une extension Fibonacci d’amplitude. Le mot déviation ne rend pas les outils interchangeables |
| `reference_indicators.py::quant_frame` / QuantVWAP | Dispersion HLC3 pondérée par volume autour du VWAP, sweeps±2SD | Encore une autre unité/estimation ; pas une convention de jambe |
| Racine v8, `src/features/market_math.py::deviation_features` | Plus grand déplacement absolu close-to-close60min parmi fenêtres contiguës déjàcloses ; projections opposées depuis son extrémité, multiples2,2,5,4 de cette amplitude | Déjàtesté comme features v8. `leg_sigma` n’en fait pas une jambe de swing ni un vrai écart-type de cette jambe |
| `D:/Projets/josh_kestrel/repo/docs/leg_refinement/PROTOCOLE.md` | Distinction documentaire jambe principale/secondaire et disponibilité des ancres, solutions concurrentes/ambiguës conservées | Détecteur automatique et ratios restent des hypothèses ; pas de formule0/1universelle déduite du texte |

Inventaire borné des copies locales indiquées, Kestrel et références `indicators_TV`/Josh ; pas audit exhaustif de tous leurs historiques Git. Pas de source propriétaire redistribuée, seulement identités/portée et empreintes archivables. Aucun prix2026lu. L’alignement multi-jambes doit être dédupliqué contre ces antécédents, pas annoncé comme découverte.

## Deux sens mathématiques àne pas confondre

- Amplitude : `P(k)=P0+k*(P1−P0)`. Il faut confirmer quels points sont0et1, leur ordre temporel, sens haussier/baissier, et instant auquel chaque point est confirmé. Inverser0/1 change les prix négatifs k. La symétrie H/L découle de l’orientation de la jambe confirmée ; on ne choisit pas l’orientation qui colle au HOD/LOD.
- Statistique : `P(k)=centre+k*σ`. Il faut définir centre, série mesurée (prix/retours/amplitude), fenêtre, pondération, estimateur population/échantillon et conversion éventuelle en points. Une σde rendements n’est pas directement un déplacement de prix. Aucun estimateur n’est remplacé implicitement par le range d’une jambe.

Ces expressions explicitent l’ambiguïté ; elles ne sont pas deux variantes àmélanger/optimiser. **Une seule convention confirmée sera gelée avant tout calcul STDV.** Les coefficients utilisateur restent exactement la liste ci-dessus, sans ajouter leurs symétriques comme variantes tant que l’orientation n’est pas définie.

## Proposition de jambes causales àrelire

Une seule famille proposée, non exécutée : pivots5min stricts2barres avant/2barres après sur cinq bougies contiguës du même contrat ; sommet strictement supérieur aux quatre autres highs, creux strictement inférieur aux quatre autres lows. Disponibilité àla clôture de la deuxième barre de confirmation, jamais àla bougie pivot. Égalités : pas de pivot strict. Si la même bougie satisfait les deux types, ordre ambigu, aucun des deux endpoints retenu. Rupture de continuité/changement de contrat : réinitialisation, pas de jambe raccordée au travers d’un trou.

Connecter deux pivots successifs confirmés de sens opposés. Un nouveau pivot de même sens remplace seulement le point en attente par le plus récent, sans modifier les jambes déjàterminées ni leurs niveaux. Une jambe devient disponible àla confirmation de son second point, ses deux prix/dates0/1étant ensuite immuables. Àchaque instant, **les trois dernières jambes confirmées** sont les seules retenues, sans filtrage par ampleur/réussite/proximité de l’extrême. Pas de ZigZag identifié grâce au HOD/LODfinal. Cette proposition n’est pas présentée comme convention utilisateur déjàacquise ; elle doit être confrontée àla réponse sur STDV et aux outils de référence.

## Deux familles de coefficients, pas une optimisation

U : les7coefficients de John, tous conservés et rapportés, aucun meilleur choisi après coup. Proposition propre P : **un seul coefficient−3,5**, milieu du grand intervalle laissé entre−3et−4 ; hypothèse d’interpolation fixée avant scores, pas coefficient optimal supposé. Aucun ajout ultérieur de pas0,05ou d’autres fenêtres. Avec au plus3jambes : au plus21niveaux bruts U et3niveaux P par orientation admise, avant doublons ; enregistrer effectifs réels. Ces deux familles n’ont pas la même densité : leur couverture brute n’est pas directement une comparaison d’efficacité.

## Alignement et disponibilité

Après clarification/formule gelée : projeter chaque niveau, arrondir au tick0,25selon règle fixe et conserver provenance(jambe,coefficient,0/1,confirmation,available_at). Un alignement requiert **au moins deux jambes distinctes** dont les niveaux disponibles AU MÊME instant tiennent dans une amplitude totale<=40points. Des coefficients voisins d’une seule jambe ne sont pas plusieurs confirmations. Pas de chaînage de proximités qui produirait une zone de60points.

Construction proposée : niveaux triés, tous blocs contigus maximaux d’amplitude<=40avec>=2jambes, doublons de mêmes identifiants supprimés. Centre=(min+max)/2arrondi au tick le plus proche, égalité vers le haut ; vérifier que tous les niveaux du bloc restent dans centre±20. Le centre et les niveaux d’un cluster sont figés àsa naissance ; retrait quand une jambe sort des3dernières, sans déplacement rétroactif. Naissance/fin et éventuels overlaps de clusters tracés. Toutes les fenêtres/niveaux sont calculés sans lecture de l’extrême final.

Ce catalogue peut contenir plusieurs zones. **Sa couverture d’au moins une zone serait un diagnostic de support, pas la performance d’un indicateur autorisé àpublier seulement deux niveaux par jour.** Aucune union de zones n’élargit le cap de40, aucune sélection du cluster qui gagne près du vrai HOD/LOD ne devient un signal.

## Comptage, faux alignements et témoin de densité

Rapporter U etP séparément : jambes/niveaux uniques/clusters actifs, durée d’existence, part de niveaux dans ancre±4D20connu, espacement et longueur de couverture descriptive des bandes±20. Pas de fausse majorité obtenue en accumulant des niveaux. Toutes les dates/opportunités du protocoleC03 restent présentes.

Pour chaque naissance de cluster : proximité en prix<=20du vrai HOD/LOD complet et premier instant de cet extrême **avant/dans/après** disponibilité du cluster, puis contacts ultérieurs séparés. Compter aussi clusters sans extrême proche et extrêmes sans cluster ; vérité/source inconnue distinctes, pas assimilées arbitrairement àfauxpositif certain. Les ensembles «au moins un parmi plusieurs clusters» sont explicitement oracles descriptifs, avec taille du support. Les témoins horaires/points ordinaires deC03 s’appliquent sans sélection d’exemples.

Un seul placebo proposé : décaler ENSEMBLE tous les niveaux d’une famille de±D20/2, signe déterminé par parité de la date de séance, jamais choisi selon le résultat. Même nombre de niveaux, provenance/jambes, écartements et regroupements, même disponibilité ; nouveaux centres arrondis au même tick. D20indisponible ou prix nonphysiques : placebo nonvérifiable, jour nonretiré. Ce placebo ne donne pas une p-value de permutation ni preuve que toute information a disparu ; il mesure le caractère particulier de l’ancrage en prix face àune densité comparable.

Extension secondaire préannoncée deC03 : D indique qu’au moins un cluster était déjàactif au DÉBUT de la bougie de sweep et que son centre est à<=20pts de la mèche observée du sweep. Rapporter D et C∧D enplus deCprimaire inchangée, U/P/placebo séparés ; aucune recherche de la meilleure combinaison ou coefficient. Prix de mèche connu seulement àsaclôture ; une jambe confirmée après le sweep ne peut pas créer rétroactivement D. Les alignements formés tard sont des reconnaissances, pas des prévisions fixes18h/00h.

Prochaine porte : réponse explicite sur STDV/0/1et revue de ces règles, puis tests de causalité/ticks/nonréécriture/multijambes/ambiguïté et gel avant comptage. Aucun score n’est calculé tant que la formule manque ; cela ne bloque pas la revue indépendante H1/H4. Aucun achat, push ou changement R2.
