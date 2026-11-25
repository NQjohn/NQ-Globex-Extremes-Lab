# Réplique de recherche Nahom / order flow — 25 novembre 2026

Première réplique partielle implémentée, non validée. La méthode originale de la
personne n'est pas identifiée. Les deux indicateurs sont confirmés **par le
témoignage utilisateur** ; leur rôle exact dans sa méthode reste inconnu.
Josh ou une logique comparable est une piste expressément incertaine.

## Éléments effectivement consultés

- [Nahom ATP](https://github.com/NQjohn/nahom/blob/main/algorithmic_tick_predictor.pine), blob `842acc5b04c1d1000f3a65e51360158c5ba5d613`.
- [Nahom Powell V11](https://github.com/NQjohn/nahom/blob/main/powell_trades_v11.pine), blob `1cd665dc79dde1de72b48ef0347339e095d3081a`.
- [README Nahom](https://github.com/NQjohn/nahom/blob/main/README.md), blob `1cca0a4b880472d75c9235ec059aa9c5a94f1b09`.
- Inventaires indicators_TV et Kestrel : mêmes blobs ATP/Powell dans indicators_TV ;
  Kestrel principal `90854eb5477d7c2865518d35c512a8be8596df0d`.
- [Josh README](https://github.com/NQjohn/josh_hod_lod/blob/main/README.md), blob
  `24546f590921ee7cee50c73e32bf0c8c9267d378`, et README Kestrel
  `c191678a50188bdae76c8011a05fcb3a506f5255` consultés. Les limites de reconstruction
  et de fidélité aux originaux y sont explicites. Aucune logique de trading de ces
  documents ne devient une instruction pour notre laboratoire.

Les scripts Nahom sont des reconstructions personnelles en Pine v6, avec en-tête
MPL-2.0. La fidélité « zéro différence » est une affirmation du dépôt, non un audit
indépendant effectué ici. Aucun original sur invitation consulté ni redistribué.
Pas de nouvelle inspection TradingView dans cette étape ; l'audit antérieur du
template 🧊 reste dans research/indicators/REFERENCE_UPDATE.md.

## Ce que permettent les indices

ATP calcule le milieu de la journée précédente et des extensions du range
nocturne : H+1,5R/H+2R et L−1,5R/L−2R. Son nom « Tick Predictor » ne prouve
aucun calcul à partir de transactions individuelles. Powell utilise seulement
OHLC : clôture au-delà de la bougie opposée précédente et FVG sur trois bougies
dont la troisième a un corps strictement supérieur à 50 % de son amplitude.
Les objets FVG peuvent être dessinés deux barres en arrière ; leur disponibilité
causale est à la clôture de la troisième, jamais à leur origine graphique.

La capture définit Light Z+ et Dark Z− sans formule de prix, règle de couleur,
ancre ni heure de publication. Elle ne démontre pas que ces bandes sont des
ordres au carnet. Lambda/sigma/MD sont ici des noms, pas une équation calculable.
« Jusqu'à 95 % d'exécution » n'est pas une couverture conjointe HOD/LOD mesurée.
La phrase « You don't need ICT bro » est un indice de discours ; elle ne permet
pas d'exclure OB/FVG puisque Powell les utilise effectivement.

## Architecture candidate et données nécessaires

1. Géométrie : CE précédent, extensions ATP et sorties Powell disponibles à
   publication. Josh est une ablation optionnelle, pas une dépendance présumée.
2. Transactions : delta = volume acheteur agressif − vendeur agressif ; CVD
   accumulé avec reset Globex déclaré. Classifications inconnues restent inconnues.
   Large prints : tailles de transactions, pas volumes de bougies ; conserver
   la politique de regroupement des transactions du fournisseur.
3. Variables candidates supplémentaires, encore non implémentées : divergence
   prix/CVD sur fenêtres causales ; climax delta/volume et volume relatif comparés
   aux mêmes heures de sessions closes. Seuils à apprendre sur train seulement.
4. Carnet : microprice L1 = (ask × taille_bid + bid × taille_ask)/(tailles).
   Déséquilibre de profondeur visible jusqu'à dix niveaux. Pour des zones d'ordres
   persistantes, accumuler la profondeur par prix et durée ; mesurer retraits et
   rechargements, puis geler les bandes à publication. MBP-10 n'identifie ni
   propriétaires, ni ordres cachés, ni niveaux hors profondeur visible ; ses
   variations seules ne distinguent pas sûrement exécutions et annulations.
5. Tick chart : agréger un nombre fixé de transactions du flux, avec convention
   de fournisseur documentée. Impossible à reconstruire exactement depuis OHLCV5m.
6. Modèle final candidat : comparer géométrie seule, flow seul, géométrie+flow,
   puis +Josh, sur les mêmes séances, caps et horaires. Apprendre la distribution
   conjointe HOD/LOD ; geler deux intervalles aux ticks de 0,25. Les couleurs restent
   des étiquettes de recherche tant que la sémantique originale est inconnue.

Les fonctions trade_flow et book_features sont des primitives unitaires ; les
adaptateurs de flux et leurs contrôles receive-time, trous de séquence, contrats
et fraîcheur restent nécessaires. Aucune simulation de carnet avec OHLCV.
À 18h, le flow de la nouvelle session n'existe pas encore ; à minuit, seuls les
événements effectivement reçus avant publication sont utilisables.

## Première expérience réellement exécutée

Config `configs/nahom_v17.json` figée avant scores ; script
`scripts/replay_nahom_v17.py`. Entrées locales réelles Databento OHLCV,
cache 2017–2024 uniquement ; évaluation descriptive 2019–2024, 1 551 séances
éligibles par horaire. Aucun réglage appris ni optimisé ; ces résultats ne sont
pas une validation indépendante de la méthode originale. Test final 2025+ fermé.

Le défaut ATP 20h–00h Chicago termine à 01h New York. Le range courant est donc
interdit à minuit. La variante testée prend **le dernier range terminé du même
contrat**, complet sur 48 barres5m, âgé de80h au plus. C'est une adaptation
explicite à nos horaires, pas la reproduction de l'ATP courant à01h.
Les deux ratios sont évalués séparément, sans choisir le meilleur rétrospectivement.

| Variante | Largeur totale par zone | Joint à18h | Joint àminuit |
|---|---|---:|---:|
| ATP retardé1,5R | W1, 50points | 55/1551 =3,55 % | 55/1551 =3,55 % |
| ATP retardé2R | W1, 50points | 42/1551 =2,71 % | 42/1551 =2,71 % |
| ATP retardé1,5R | W2 proportionnelle au prix | 10/1551 =0,64 % | 10/1551 =0,64 % |
| ATP retardé2R | W2 proportionnelle au prix | 10/1551 =0,64 % | 10/1551 =0,64 % |

W1 1,5R : IC95 par blocs10sessions [2,45 ;4,64] %. Prévisions absentes :
26 à18h,30 àminuit ;23 cibles non certifiables, pénalisées dans le dénominateur.
Même joint aux deux horaires car la géométrie de la veille reste identique ;
les différences de disponibilité et d'ancre affectent d'autres métriques.
W2 largeur moyenne ~24,16/24,18points, maximum41,25. Caps inchangés.
Métriques, intervalles et hashes : `results/NAHOM_V17.json`.

Powell : port calculé sur873000barres du cache, séparé par contrat ; comptages
descriptifs dans le JSON, sans déduire une performance de ces fréquences.
La sélection de confluences Powell, le CE et le modèle combiné ne sont pas
évalués par cette expérience. Aucune performance order flow mesurée faute de
transactions classées et carnet audités dans les entrées de cette étape.

Conclusion de cette expérience : les extensions ATP retardées seules constituent
une base faible pour nos zones fixes. Cela n'invalide ni l'ATP publié à01h ni
une méthode intraday combinant carnet et transactions. Aucun modèle promu.

Vérification : `python -m pytest -q` :171tests réussis, dont4nouveaux tests
de cutoff ATP, invariance des préfixes Powell, contrats, delta inconnu et carnet.
Un avertissement joblib sur le comptage des cœurs Windows, sans échec.
