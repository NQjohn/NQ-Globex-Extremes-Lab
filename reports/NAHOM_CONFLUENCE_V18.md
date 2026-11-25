# Nahom : confluences, précision et données order flow

25 novembre 2026. Recherche expérimentale, sans promotion de modèle.

## Réponse à la question des 3,55 %

Le score précédent signifie **55 séances sur 1551** où les deux extrêmes définitifs
Globex sont dans leurs bandes respectives de **50 points de largeur totale**.
Un niveau central à 28 000 correspond à [27 975 ; 28 025] enW1. Ce succès autorise donc
un écart de 25 points au centre ; il n'établit ni un retournement à1–3 points,
ni une entrée possible au centre, ni un drawdown de position.

Diagnostic réellement recalculé sur le contrôle ATP 1,5R retardé W1 :

| Distance absolue maximale au centre | HOD proches | LOD proches | Les deux dans la même séance |
|---|---:|---:|---:|
| 1 point | 9 | 4 | 0/1551 |
| 2 points | 18 | 10 | 0/1551 |
| 3 points | 29 | 17 | 0/1551 |
| 5 points | 42 | 34 | 5/1551 |
| 10 points | 86 | 69 | 10/1551 |
| 25 points | 207 | 180 | 55/1551 |

Même tableau à18 h et minuit pour ce contrôle, car les centres hérités sont
identiques. Parmi les55 séances réussies seulement, erreur médiane au centre :
**11,25 points pour le HOD et12,5 points pour le LOD**. Sur l'ensemble des cas
avec prévision et cible certifiable, ces médianes deviennent105 et121,25 points.
Il n'y a donc aucune précision générale de 1–3 points démontrée.

## Données réellement trouvées

Audit reproductible : `scripts/audit_order_flow_v18.py`, manifeste
`data/manifests/order_flow_inventory_v18.json`.455 schémas Parquet uniques inspectés
dans D:/Projets, Documents et Downloads, plus noms de fichiers DBN ; aucun prix
du test final décodé. Aucun candidat brut transactions/carnet trouvé dans ce
périmètre. Les colonnes `side` des anciens signaux ou historiques de positions
ne constituent pas un flux de transactions boursières.

Le fichier connu `C:/Users/John/Documents/NQ.parquet` contient142610981 lignes
de métadonnées OHLCV : open/high/low/close/volume et identifiants, sans side
agresseur, prix/taille de chaque transaction, ni profondeur bid/ask. Il reste
utilisable pour la géométrie mais pas pour le vrai delta ou le MBP-10.
Un ancien cache `interrupted_sort_audit.parquet` est illisible et exclu ; les
caches audités5 m/5 s utilisés ici sont lisibles et leurs hashes vérifiés.

Limites de l'inventaire : CSV, archives, dossiers exclus et comptes distants ne
sont pas entièrement audités. Aucune preuve d'absence sur tous les supports.
Pas de clé Databento dans l'environnement processus/utilisateur/machine ;
aucun téléchargement payant, coût de cette étape :0$.

## Accès Databento et budget150$

L'utilisateur propose une clé avec budget150$. Cela permet d'envisager un pilote
ciblé, mais aucune durée NQ/MBP ne peut être garantie avant devis authentifié.
La disponibilité catalogue n'est pas la confirmation des droits du compte.

Sources officielles consultées le25 novembre2026 :

- [Trades](https://databento.com/docs/schemas/trades) : événements individuels,
  timestamps événement/réception, quantité et côté initiateur. B=acheteur agressif,
  A=vendeur agressif, N=inconnu ; mapping explicite testé dans order_flow.py.
- [MBP-10](https://databento.com/docs/schemas/mbp-10) : mises à jour des dix meilleurs
  niveaux, tailles/comptages et transactions. Vérifier les actions/flags avant
  extraction du delta ; éviter de facturer séparément un flux trades redondant.
- [Devis](https://databento.com/docs/api-historical/metadata/metadata-get-cost) :
  estimation enUSD avant extraction, bornes alignées sur10 minutes.
- [API historique](https://databento.com/docs/api-historical/basics/) : métadonnées
  et symbologie gratuites ; flux historique facturé. Un nouveau streaming identique
  peut être refacturé ; les batchs peuvent être retéléchargés pendant30 jours.
- [Tarification](https://databento.com/docs/faqs/usage-pricing-and-data-credits) :
  historique au volume binaire non compressé, direct sur abonnement distinct.

Outil préparé : `scripts/quote_order_flow_v18.py`. Il ne contient **aucun endpoint
de téléchargement**. Il demande seulement schémas, disponibilité et six devis
(trades/MBP-10 pour une séance, une semaine et un mois sur NQH4 en février 2024).
Ces fenêtres sont des étalons de coût, pas un échantillon choisi sur les réactions.
Le programme reconnaît DATABENTO_API_KEY dans l'environnement ou dans le fichier
local `.env` déjà exclu de Git. Ne pas transmettre la clé dans lechat ni la versionner.
Exécution sans clé vérifiée : aucune requête envoyée.

Plan de dépense proposé, non engagé : devis d'abord ; petit pilote multisession
et multisaison prédéfini ; garder au moins30$ de réserve. Choisir ensuite
l'historique achetable dans le plafond, avec contrôle de complétude et contrat.
Ni nouvel abonnement live ni achat exhaustif du CME n'est nécessaire à ce pilote.
Des fenêtres autour de niveaux choisis avant de regarder leurs réactions peuvent
étudier l'intraday ; elles ne suffisent pas à reconstruire un CVD de session ou
à démontrer une couverture HOD/LOD sur toutes les séances.

## Expériences de confluence effectivement exécutées

Config `configs/nahom_confluence_v18.json` figée avant scores. Aucun apprentissage,
aucune recherche de seuil après résultat.20 évaluations,31020 lignes de prévision,
1551 séances par groupe, mêmes périodes2019–2024 et capsW1/W2 existants.
Les23 cibles non certifiables et les prévisions manquantes restent des échecs.
Test final2025+ fermé. Les données de développement ont déjà servi au projet :
ce bilan n'est pas une validation originale indépendante.

Powell : niveauxOB ancrés au high/low de la bougie précédente, disponibles à
la clôture de confirmation ; FVG au CE, disponible à la clôture de la troisième
bougie. Signes : bearish pour HOD, bullish pour LOD. Mémoire24 h, même contrat.
Ces niveaux sont un choix expérimental explicite, pas des resting orders prouvés.

ATP : dernier range20 h–00 hChicago complet48 barres5 m, fini avant publication,
âge80 h au plus. Le range courant ne finit qu'à01 hNY ; aucune substitution
du range futur à minuit. CE quotidien et Josh ne sont pas inclus dans cette
première ablation : l'identité complète de la méthode reste inconnue.

| Méthode figée | JointW1 à18 h | JointW1 à minuit | JointW2 à18 h / minuit |
|---|---:|---:|---:|
| ATP 1,5R contrôle | 55/1551=3,55 % | 55/1551=3,55 % | 10 /10 |
| Dernier niveauPowell de chaque sens | 2/1551=0,13 % | 10/1551=0,64 % | 0 /0 |
| ATP avec filtrePowell des deux côtés | 23/1551=1,48 % | 23/1551=1,48 % | 3 /3 |
| ATP déplacé au niveauPowell proche | 58/1551=3,74 % | 55/1551=3,55 % | 9 /9 |
| ATP 1,5R ou 2R classé par proximitéPowell | 52/1551=3,35 % | 56/1551=3,61 % | 9 /9 |

Confluence = distance au plus d'une demi-largeur autorisée. Le filtre s'abstient
si un côté manque ; ces abstentions pénalisent la joint globale. Snap déplace le
centre seulement en présence de confluence ; sinon il conserve ATP 1,5R. Rank
choisit le ratio le plus proche d'un niveauPowell, égalité vers1,5R, défaut1,5R.
Les bandes restent ensuite figées. W2 conserve ses caps proportionnels au prix.

Le gainSnap W1 à18 h est+0,1934 point de pourcentage ; IC95 apparié par blocs10 séances
[-0,3224;+0,7092]points. Àminuit :0 point, IC[-0,5803;+0,5803]. Aucun gain robuste
démontré. Ces résultats ne justifient aucune promotion ni réoptimisation du testfinal.

## Réaction locale et dépassement : définition distincte

Diagnostic secondaire sur les vraies bougies5 s préholdout, pourATP etSnap W1.
Pour chaque niveau et sens : premier contact observé après publication depuis
le côté d'approche, puis recherche d'une excursion favorable de 10 points depuis
le niveau, dans les30 minutes suivant le contact. Mesure du dépassement adverse
**avant cette réaction**, avec bornes quand l'ordre des extrêmes de la bougie5 s
est inconnu. Ce ne sont ni des exécutions, ni un PnL, ni une statistique de position.
Un centre peut ne jamais être touché alors que sa zone contient leHOD/LOD.

ContrôleATP à18 h,3102 occasions niveau/sens sur 1551 séances :

- 625 réactions10 points observées après le contact ; dépassement médian4,5 points,
  75 epercentile10,5 points, 90 epercentile21,4 points, **conditionnellement à ces réactions**.
- Parmi ces625 cas,108 ont un dépassement borné à1 point,184 à2 points,243 à3 points.
  Cela ne représente pas un taux de réussite sur 625 trades ou sur toutes les séances.
- 1769 sans contact d'approche observé ;527 sans réaction dans l'horizon ;
  81 cas ambigus dans la bougie de contact ;40 gaps ambigus ;8 horizons censurés ;
  50 prévisions absentes et2 occasions dans une séance sans barres.

Àminuit, contrôle ATP :638 réactions observées ; dépassement médian borné
entre4,5 et4,625 points. Snap :633 réactions, médiane entre5 et5,25 points.
Le gain de couverture des bandes ne se transforme donc pas automatiquement
en précision améliorée de retournement.

Pour les55 séances de doubles succès du contrôle à18 h seulement,110 niveaux :
48 sans contact d'approche observé,34 réactions10 points,22 sans réaction dans30 minutes,
4 cas ambigus et2 censurés. Le succès de zone n'est pas un signal d'entrée au centre.
Àminuit, certains extrêmes peuvent déjà avoir eu lieu avant publication.

Le premier calcul a révélé une ambiguïté supplémentaire : si la bougie ouvre
déjà de l'autre côté du niveau après un gap, son extrême adverse peut précéder
le contact. Ce cas est maintenant classé ambigu. L'ancien résumé est conservé
dans `NAHOM_CONFLUENCE_V18_INITIAL.json`, sans retenir ses statistiques de réaction.
Les journaux géométriques des deux calculs sont identiques.

Limites restantes : les5 s ne prouvent pas un print au prix précis ; séquences
intrabougie et trous de flux non récupérables sans transactions, aucun prix
interpolé. La mesure cible la première réaction10 points, pas le retournement
définitif de toute la journée. Ni la sélection des réactions réussies ni les
cas ambigus ne doivent être masqués pour annoncer un drawdown faible.

## Vérification et suite

182 tests du checkout passent, dont les4 tests supplémentaires de confluence,
cutoff, complétude du range, précision et ambiguïté de trajectoire. Avertissement
joblib Windows sur le comptage des cœurs, sans échec. Le vérificateur réconcilie
31020 prévisions et12408 diagnostics de trajectoire, caps/ticks/cutoffs, métriques,
états et hashes. Résumés : `results/NAHOM_CONFLUENCE_V18.json` et
`results/NAHOM_V18_AUDIT.json`. Journaux détaillés sous data/processed, exclus
de Git conformément aux restrictions des données.

Le modèle complet reste à répliquer : transactions/carnet, caractéristiques
de flow causales, intégration avec géométrie et ablations, puis validation
prospective. Josh demeure secondaire. Aucune formule dark/light identifiée,
aucune interprétation institutionnelle ou performance95 % validée.
