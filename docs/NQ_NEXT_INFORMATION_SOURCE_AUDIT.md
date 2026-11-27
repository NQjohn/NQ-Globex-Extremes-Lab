# Après N12 — audit d'information différente, pas un nouveau modèle

Les négatifs N09/N10/N11/N12 restent clos dans leurs définitions. Ils ne prouvent
pas une impossibilité générale et ne justifient pas une grille proche des mêmes
modèles. N12 crée de nouveaux prix de trajectoires, mais sa mise àjour terminale
reste inférieure au contrôle. Les erreurs de centre persistent ; cela motive
l'examen d'une information sur la direction des échanges réellement observés,
plutôt qu'un nouveau nom donné àla semivariance ou au volume de bougies.

Hypothèse àl'étape SOURCE seulement : un déséquilibre d'exécutions/quotes avant
publication pourrait distinguer la direction conditionnelle du centre. Aucun
effet causal ni gain ne sont établis. Les achats et ventes d'une transaction
ne définissent pas eux-mêmes une direction agressive : il faut des événements
avec sémantique documentée, côté/action, taille/prix et disponibilité ts_recv,
ou des quotes permettant une classification explicitement imparfaite.
Un futur contraste devrait isoler cette information de l'activité totale et
des retours déjà connus, avec contrôle Q01 apparié et placebo de signes ; ce
n'est pas encore un protocole de modèle gelé ou une autorisation d'en inventer.

Audit effectivement réalisé : footer/schema actuel du fichier local NQ.parquet,
sans lecture de row groups ni de prix ; manifeste de cache5m relié par SHA ;
inventaires existants order_flow_inventory_v18 et tick_format_inventory_v22.
Le brut NQ est un OHLCV1s avec ts_event/rtype/publisher_id/instrument_id/OHLCV/
symbol. Il n'a ni événements price/size/side/action, ni ts_recv. Les455 schémas
Parquet de l'inventaire borné antérieur n'identifient aucun candidat raw events ;
la recherche bornée des formats ticks/DBN n'a pas trouvé de fichier. Aucun nouveau
prix décodé, aucun achat, contact fournisseur ou compte externe ouvert.

Conclusion limitée : l'information nécessaire àCE contraste n'est pas établie
dans les sources locales inspectées. Ne pas fabriquer un orderflow àpartir de
signed candle volume, des imprimés OHLCV1s ou des signaux Kestrel. Ce constat ne
certifie pas l'absence sur tous les disques/archives/comptes. Un fichier réel
pré2025 avec provenance/licence/horodatages identifiés serait nécessaire avant
un fit de cette hypothèse ; il faudrait ensuite vérifier la sémantique et les
événements manquants. Plus de données ne garantit pas50% et un déséquilibre
observé n'identifie pas automatiquement la loi jointe des futurs extrema.

Déduplication conservée : EXP010 a déjà VXN/VIX avec décalage de disponibilité
assumé ; EXP033 cross-asset CFD partiel ; ES/YM/RTY recensés seulement2025+
ne doivent pas être lus pour enrichir ce développement. La racine audite déjà
VVIX et CPI séparément ; ne pas dupliquer cette acquisition ni utiliser leurs
sources/probabilités comme certifiées. H-v8-law a déjà Brownien/t4 et réflexion.
Les barrières ponctuelles N11 et la grille N12 ne sont pas rouvertes.

État reproductible :36 évaluations de méthodes préannoncées, plus2 replays
de qualité Q01 ; premier worker N12 invalide conservé sans scores consultés.
2017–2024 tous réutilisés en développement. Test final NQ2025+fermé ; R2 et
caps inchangés, aucune activation. La recherche globale reste non résolue,
aucun indicateur quotidien à50% démontré. La reprise doit résoudre une source
admissible ou justifier un mécanisme distinct avant tout nouveau fit, sans
présenter l'absence de cette source comme une impossibilité universelle.
