# Accès réellement testé et prochaine expérience bornée

Suite de S01, sans modification de ses seuils ou résultats. Nouveau contrôle vers 04:58–05:01 NY le 27 novembre, dans le navigateur intégré uniquement. Fichiers individuels privés, métadonnées reproductibles dans `nq_source_access_20261127/source_audit.json`.

## Footprint : limite maintenant démontrée

Mode effectivement ouvert, paramètres lus : Up/down price volume, Row size Auto ATR14, Cluster, Buy and sell, imbalance300 %, summary Info box. Le panneau explique une classification suivant le mouvement du prix des intrabars : ce n'est pas une certification de trades agresseurs. Cocher Tick-based calculation affiche une demande de passage du plan **Premium à Ultimate** ; la case reste décochée. Aucun achat, changement de plan ou contournement.

NQZ2026 (CME_MINI, décembre2026) a été sélectionné, donc pas MNQ ni continu ajusté pour l'acquisition NQ. Le mode ordinaire reste Up/down price volume. Export footprint30s :301lignes, OHLC et sorties d'indicateurs, **aucune cellule bid/ask, delta ou volume**. Présence visuelle de nombres de footprint ne signifie donc pas extraction structurée utilisable. Le statut Market open n'est pas une preuve de latence/reçu ; aucun received_at historique démontré. Un accès tick autorisé resterait à auditer pour sa méthode, sa rétention et son export : l'upgrade affiché n'en garantit pas toutes les propriétés.

## OHLCV novembre acquis

L'ajout TEMPORAIRE du volume standard intégré permet son export. Les scripts propriétaires n'ont pas été ouverts/édités. CSV NQZ2026 minute actuel :301lignes, 00:00–05:00NY. Une demande UI de plage1nov18h–6nov17h a chargé/exporté **26641lignes**, en pratique du1nov18h au27nov05h : la portée réelle dépasse la plage demandée, elle est mesurée dans le fichier et non présumée depuis le dialogue.

18grilles ordinaires du2au25nov sont intégralement présentes à la minute, chacune1380slots18–17NY : timestamps uniques/triés, OHLCV physiques finies et ticks0,25 vérifiés. C'est un audit local de cohérence, pas une certification fournisseur. Thanksgiving26nov et séance27nov en cours sont **non certifiés pour une évaluation** dans ce lot ; la dernière minute05h peut être ouverte et n'entre pas dans une cible complète. La table produit/jour du [CME](https://www.cmegroup.com/trading-hours.html) doit être résolue pour ces exceptions avant emploi : ni la liste générale des fêtes ni Nasdaq cash ne suffisent.

Les six changements de vue ont été annulés : MNQ1!,30s,Candles,ETH,B-ADJ, volume temporaire retiré, Undo revenu désactivé. Aucun layout enregistré ni alerte/script modifié. Une erreur d'indicateur à la minute est apparue pendant cette inspection et a disparu au retour30s ; aucune réparation ou changement de code propriétaire entrepris.

## Sources locales synchronisées

NQ1s local :OHLCV,142610981lignes,1541rowgroups ; pas carnet/agresseur. NQ5s primaire2017–24 : cache à contrat primaire ancien, pas source2026 et pas à substituer à notre sélection de contrats. Les neuf snapshots ES/YM/RTY inventoriés ont été retrouvés et leurs empreintes comparées à l'inventaire racine ; voir les indicateurs exacts dans le manifeste. ES/YM/RTY minute PKiller couvrent approximativement finjuin/juillet–12oct2026, leurs5m depuismai2025 ; ES autre source jusqu'aulsept2026. Ils ne recouvrent PAS NQ novembre. Leur export historique utilisait des continus ; contrats/ajustements et réception ne sont pas certifiés par les seules colonnes OHLCV. Le motif d'exclusion n'est plus l'absence avant2025, mais l'absence de chevauchement pertinent/provenance vérifiée. Ne pas fusionner les prix bruts.

## Une prochaine hypothèse, pas une variante S01

Choix : **échantillonner le trajet selon un volume cumulé connu plutôt que l'horloge**, puis tester un échec de retest après excursion confirmée. Témoin temps régulier, mêmes règles de retest/largeurs et budget. Cela étudie une représentation de l'activité observée, pas un flux agresseur. N10 utilisait des franchissements de prix et une pondération de résidus àminuit ; root040 des analogues/DTW ; S01 un seuil de volume sur une stagnation courte. Aucun de ces négatifs ne valide la nouvelle hypothèse ni n'est une étude indépendante de celle-ci.

Mécanisme réfutable : si une même quantité de participation agrégée donne des étapes de trajet plus pertinentes que14minutes ordinaires, un retest sans nouveau record devrait être plus précis. La cadence et le contenu de volume changent ensemble : ne pas attribuer une éventuelle différence à une causalité pure du volume. Deux politiques seulement, pas de grille d'échelles. Le protocole S02 ci-joint fixe les états, transitions et abandon avant calcul. Pas de nouveau fit ni de faux delta ; S01 reste fermé.
