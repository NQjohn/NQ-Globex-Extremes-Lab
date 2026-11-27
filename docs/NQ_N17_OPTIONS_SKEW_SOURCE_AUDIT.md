# Après N16 : décision bornée, options NQ et asymétrie implicite

Statut26novembre2026 : **protocole/source-audit uniquement, aucun modèle ni score N17**. Les43évaluations locales sont conservées ; N16 est clos sans gain robuste. Aucun retest2026. Ce document ne demande ni achat, ni compte, ni contact fournisseur, ni activation.

## Ce que les résultats établissent et ce qu’ils ne disent pas

- Le résumé S de N16 est calculable sur775/775séances de validation et258/259en2024 ; l’union future2024reste78/259, comme N14. Il ne démontre pas de valeur prédictive supplémentaire sous ce modèle et cette perte. Ce résultat n’épuise ni les trajectoires5s ni les autres mécanismes du marché.
- Q01/N14 apprennent C/logR puis transportent252résidus appariés avec une projection physique. Cette représentation peut mal décrire les queues, modes, dépendances ou changements de régime. Les expériences N05/N07/N12/N13 et les familles racine de densité/transport/forêt ont déjà testé certaines alternatives. L’échec de S ne permet pas d’attribuer tout le verrou au générateur ou à une seule variable, ni d’en déduire une borne universelle.
- Àminuit, le prix d’une surprise publiée plus tard, la réaction à une nouvelle non annoncée et les ordres futurs ne sont pas observables. Leur calendrier peut être connu, leur réalisation ne l’est pas. Des distributions conditionnelles restent possibles ; aucun de ces constats ne garantit une capture à±20points ou une impossibilité générale.

## Une seule hypothèse retenue pour audit de source

Une asymétrie de volatilité implicite des options **sur le même contrat NQ** peut apporter une information anticipative distincte du seul niveau VXN/VIX retardé et des prix déjà parcourus. Variable proposée, unique :

`RR25_normalisé = (IV_call_delta+0.25 − IV_put_delta−0.25) / IV_ATM`,

pour une échéance européenne commune, parmi celles effectivement listées àl’instant considéré avec7à21jours restants, la plus proche de14jours (égalité : échéance antérieure). Les trois IV doivent partager sous-jacent, échéance, horodatage et convention de delta/pricing documentée. Ce sont des prix relatifs d’assurance et des primes de risque : une distribution risque-neutre terminale n’est ni une probabilité physique du chemin, ni la loi jointe HOD/LOD. On ne convertit pas mécaniquement une IV/quantile terminal en niveau d’extrême.

Mécanisme réfutable : si cette asymétrie apporte une information conditionnelle sur le côté et la sévérité des excursions restantes, elle doit améliorer les captures futures face à un contrôle de mêmes dimensions et disponibilité, après apprentissage exclusivement chronologique. Une relation théorique au skew ne constitue pas la preuve de cette amélioration.

Antécédents précis : racine EXP010, `docs/IMPLIED_VOLATILITY_V6_PROTOCOL.md`, utilise VXN/VIX quotidiens retardés ; v8 conserve ces niveaux/ratios avec réserves de vintage. Cela n’est pas une surface d’options NQ25delta. EXP053/054 utilisent le contexte inter-échéances de **futures**, pas le sourire d’options. EXP033 couvre EURUSD/gold CFD. EXP058–060, Fedv54/v55 et nos N01–N16 ne fournissent pas ce RR. Inventaire borné des protocoles et registres consultés, sans revendication de nouveauté universelle.

Sources primaires vérifiées : [CME, exemple de skew25delta Nasdaq](https://www.cmegroup.com/education/articles-and-reports/trading-micro-e-mini-nasdaq-100-vs-faang) présente un exemple théorique et la différence call/put ; ce n’est pas une étude de prévisibilité des extrêmes. [CME, options hebdomadaires NQ et sous-jacent](https://www.cmegroup.com/education/articles-and-reports/e-mini-nasdaq-100-monday-and-wednesday-weekly-options-frequently-asked-questions) précise le lien au contrat trimestriel àl’échéance. Cette FAQ comporte des horaires historiques : elle n’est pas utilisée comme calendrier2026 ni preuve de disponibilité d’une chaîne historique. MNQ/NDX/QQQ ne sont pas substitués au NQ.

## Audit local effectué, portée et manque concret

Recherche de noms de fichiers et lecture des protocoles dans `D:/Projets/nq_globex_extreme_lab/{data,configs,docs,research}` et `D:/Projets/Kestrel/source/{data,research/kestrel}`. Série identifiée : `data/raw/fred_vxn_vix_2016_2024.csv`, avec manifeste IVv6 et archives de modèles. Les caches NQ5m/5s admis sont des OHLCV de futures ; leur schéma ne contient pas strike, échéance d’option, type call/put, mapping sous-jacent, IV/delta et horodatage de publication/réception d’une surface. Aucun manifeste admissible de chaînes/surfaces NQ2017–2024 identifié dans ce périmètre. Cela ne prouve pas qu’aucun fichier inconnu n’existe ailleurs ; le fichier brut NQ.parquet n’est pas décodé pour chercher des options et aucune valeur2025/2026 n’est lue.

Champs manquants : surface/quotes historiques pré2025 par strike et échéance, définitions instrument/PIT du sous-jacent, convention IV/delta, instant événement/as-of, publication/disponibilité et preuve de licence/droit d’usage. Une date de fichier ou une IV VXN ne remplace aucun de ces champs. Àréception d’une source existante admissible, contrôler d’abord schéma/métadonnées/couverture/vintages sans score, puis seulement choisir les règles exactes d’extraction après audit des conventions, avant valeurs/performances. Aucune source n’est achetée ou sollicitée ici.

Accès déjàconnectés : recherche bornée dans le catalogue actif d’outils pour Bloomberg/Refinitiv/LSEG/Databento/Quandl/Polygon/market-data/CME/Intrinio/options Nasdaq : aucun connecteur de données de marché identifié. Le navigateur/recherche web publique et les outils de fichiers ne constituent pas une licence d’historique d’options. Aucun compte personnel ni stockage cloud n’a été inventorié exhaustivement ; aucune absence universelle d’accès n’est certifiée.

## Témoin et critères d’exécution proposés

Midnight uniquement ; N14 fixé comme référence. Deux branches de même dimension13 : base11+disponibilité+zéro versus base11+disponibilité+RR. Même HGB/résidus préquentiels, mêmes252labels et252erreurs, mêmes40points/ticks/ancre/contrat. Toutes les séances conservées, inconnues/absences en échec. Pas de remplacement d’échéance ou contrat pour éviter une valeur manquante. Une surface reliée àun autre future reste indisponible ; aucune traduction par spread futur. Préfixe NQ et cibles restent inchangés.

Le contraste principal serait l’information RR contre son contrôle de disponibilité, pas RR contre11variables seulement. Sélection bornée sur somme des captures réellement futures2021–2023 ; joint complet, marges, union, erreurs et retouches séparés ;2024déjàréutilisé. **Ce n’est pas encore un gel d’exécution : aucun fit avant validation source, règles de publication et manifeste immuable.** Aucun score2026 ni nouveau seuil après résultats. L’absence de source met cette hypothèse en attente, sans bloquer toute recherche ni démontrer son intérêt.

## Contrat d’entrée prospectif, distinct de cette recherche

Le petit pack N14 déjàsauvegardé n’a pas d’adaptateur courant connecté. Il attend des OHLCV clôturés du bon contrat et calendrier, `available_at` et `received_at` réels, un état causal modèle/D20/banque, puis une écriture immuable avant deadline. N16 demande enplus le flux5s de même contrat et sa convention de délai ; N17 demanderait la surface d’options ci-dessus. Une prévision écrite tard serait manquante, jamais antidatée. Les tests locaux synthétiques ne constituent pas une collecte prospective. Ajouter un flux ne garantit pas d’améliorer les prix ; la validation prospective n’est pas une explication àelle seule de l’échec prédictif actuel.
