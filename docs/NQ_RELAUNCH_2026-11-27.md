# Nouvelle mission — 27 novembre 2026

Amendement explicite transmis par John via le chat pilote ; référence : `D:/Projets/nq_globex_extreme_lab/docs/RESEARCH_RELAUNCH_2026-11-27.md`, relu avec `docs/MISSION_ORIGINAL.md` du laboratoire. Il prime les anciennes contraintes d'horaires fixes et de réussite quotidienne obligatoire. I01–I09 restent archivés, avec leurs métriques et tolérances historiques ; aucune nouvelle interprétation de leurs succès.

Chercher quelques HOD et/ou LOD fiables par semaine, abstention autorisée. Deux ou trois événements hebdomadaires est une fréquence souhaitée, pas acquise. Maximum deux publications par Globex, au plus un H et un L, horodatées et irrévocables. Pas d'ordres, d'activation ou de modification de R2/alertes/caps de production. La pause de push reste en vigueur.

Référence nouvelle : signal ponctuel 20 points AU TOTAL (±10), zone 40 points AU TOTAL (±20). Une proportion causale prix/volatilité est autorisée mais aucune formule n'est implicitement validée. Toute largeur variable doit être préannoncée et confrontée aux références fixes, avec erreurs en points, ticks, bps et unités de volatilité. Le prix d'un signal est celui disponible à son émission ; aucune mèche ancienne présentée rétroactivement comme prix courant.

Séparer anticipation avant première occurrence, détection proche de formation, confirmation tardive. Précision conditionnelle des signaux, faux signaux, événements corrects par semaine, émissions et semaines sans signal, délais et distances sont désormais essentiels. H/L/union/joint sur toutes les séances restent visibles pour continuité ; le joint quotidien n'est plus l'unique critère de sélection.

## Inventaire effectivement vérifié

| Source | Étendue / accès | Information démontrée | Limites |
|---|---|---|---|
| NQ.parquet local Databento | OHLCV seconde, ancien inventaire 142 610 981 lignes ; extraction minute 2020–2025 et Jan–6 août 2026 déjà auditée | Prix et volume agrégés de contrats NQ sélectionnés | Ni trades agresseurs ni carnet ni réception live ; ne pas signer le volume en pseudo-delta |
| Cache minute 2026 | 155 séances 2 janvier–6 août, même calendrier/contrat que les études précédentes | 212 223 bougies ; 150 cibles 5m connues, 146 grilles minute certifiables | 5 cibles inconnues restent en échec ; Jan–août est développement réutilisé |
| TradingView intégré, relecture du 27 novembre vers 04:27–04:29 NY | CME_MINI:MNQ1!, 30 secondes, ETH, B-ADJ activé, Candles, replay désactivé ; marché affiché ouvert | Cotation affichée autour de 26 840 et menu Volume footprint présent ; export téléchargé | MNQ continu ajusté n'est pas un contrat NQ outright ; marché ouvert ne certifie pas latence ni abonnement temps réel |
| Export TV réellement acquis le 27 novembre | 343 lignes, 01:38:30–04:29:30 NY, même MNQ1! 30s | Colonnes time/open/high/low/close et sept Chars répétées | **Aucun volume ni delta** ; moins de trois heures, pas une séance complète ni couverture NQ novembre |
| Footprint TV | Mode listé, dernier audit du 26 novembre : Up/down price volume et tick mode bloqué par plan | Présence du menu reconfirmée aujourd'hui | Méthode de calcul/plan/tick entitlement actuels pas redémontrés sans changer le mode ; ne pas affirmer absence ou accès actuel à un vrai flux agresseur |
| Prospective | Aucune collecte NQ horodatée reçue avant deadline actuellement raccordée | Contrat d'entrée préparé dans les anciens travaux | Un export historique récupéré maintenant n'est pas une prévision prospective |

Le graphique et les indicateurs ont été laissés dans leur état initial ; seule lecture de menus et téléchargement CSV privé. Pas de remplacement du symbole, de chart style, de plan ou d'alerte. Deux clics de menu ont expiré, puis lecture via DOM documenté réussie ; aucun contournement. Le CSV et ses colonnes propriétaires restent privés. Les observations de cours présentes ne mesurent pas la volatilité de novembre ; aucun constat 26 000/33 000 ou hausse de volatilité n'en est extrapolé.

## Trois mécanismes et une décision

1. **Déséquilibre exécuté / absorption réelle.** Exige transactions avec sens agresseur et idéalement carnet ; témoin même heure/volume sans déséquilibre. Réfutation : pas d'enrichissement aux vrais extrêmes par rapport aux faux retournements. Source historique admissible non identifiée ici ; ne pas remplacer par volume signé de bougie. Pas exécutable avec l'export actuel.
2. **Effort agrégé sans continuation du prix.** Le volume OHLCV est disponible ; tester une poussée préalable, petit nouveau record puis stagnation malgré volume inhabituel. Ce n'est pas une preuve d'absorption. Témoin même géométrie sans condition de volume, budget identique ; le premier événement causal est retenu. Réfutation : précision faible ou aucune valeur ajoutée malgré abstention. Exécutable maintenant, retenu pour UN premier essai S01.
3. **Relation inter-marchés / divergence.** Exige séries synchronisées, mêmes timestamps de disponibilité, instruments et contrats traçables. ES/YM/RTY locaux antérieurement inventoriés surtout 2025+, pas preuve actuelle d'un historique novembre complet ; anciens CFD EURUSD/GC déjà étudiés root033. Témoin NQ seul ; réfutation : aucun gain hors temps ou gain expliqué par qualité/couverture. Audit de source supplémentaire requis, non combiné à S01.

Antécédents : I01 volume relatif + petit corps après rejet H1/H4, I05 volume horaire en régression, root027 texture native5s et root056 activité d'enregistrements, C03 comptages de sweeps ; pas de nouveauté universelle revendiquée. S01 change l'événement et la règle de publication : pas de H1/H4 obligatoire, pas de classifieur I05 ni d'objectif modal I09, et prix réellement courant. La recherche ciblée des registres ne démontre pas une absence universelle de doublon. Le protocole S01 ci-joint fige les conventions avant scores.
