# N07 — loi jointe directe à minuit, atomes et poids de feuilles

Gel avant scores. Deux nouvelles méthodes à00hNY uniquement, cumul28après26.
18h reste conservé dans les lots précédents ; il n’est pas remplacé par
un choix quotidien d’horaire. Aucune ancreclose18h traitée comme un prix
observé dans une nouvelle séance. Aucun changement R2, cap ou production.

## Antécédent exact et différences assumées

Source : EXP-20261125-022, configs/midnight_smooth_v12.json,
docs/MIDNIGHT_SMOOTH_V12_PROTOCOL.md, src/models/smooth_rectangle_v12.py et
extension_distributions.py, gel0806399ff065a3000aca66bdce4927931abfd9c0.
Le source à ce commit a été lu ; ce n’est pas density_pool_v21(EXP030).
Registre parallèle consulté jusqu’à056. Aucun premier essai de forêt jointe,
nouveauté universelle ou validation indépendante revendiqué. Les W1/W2 et
2019–2024 du laboratoire ne sont pas des résultats sous notre protocole40.

N07 utilise nos11variables N04, mêmes cas, contrats, ancreclose et D20 réel
(médiane20des ranges connus), jamais nommé ATR. Pas de Quant/Josh/Kestrel,
IV, calendrier supplémentaire ou nouvelle source. Pool252au fit, au lieu
des504source. Pas de voisinage spécial sous180 : dès60labels disponibles,
les deux méthodes emploient tout le même support et la même forêt bornée.
Les features finies existantes ne nécessitent aucune imputation nouvelle.

## Historique et fit mensuel

Pour chaque séance historique connue et clôturée avec contexte disponible :
eH=(HOD-Hconnu00)/D20, eL=(Lconnu00-LOD)/D20, non négatifs. Zéro EXACT
conservé, paires appariées par date. Labels finaux historiques seulement,
jamais l’état réalisé ou un côté final du jour courant comme entrée.

Au premier contexte éligible de chaque mois, figer les252derniers labels
clôturés (minimum60) pour TOUT le mois. À l’échauffement, abstention commune
et paire diagnostique anchor±D20/2 si disponible ; aucune séance supprimée.
Pas de fit intramensuel, même lorsque de nouveaux labels deviennent connus.
Chaque modèle/support/scaler implicite ne voit que end<publication_fit,
et publication_fit<=publication_courante. Rejeter tout historique futur.

ExtraTreesRegressor128, max_depth6,min_samples_leaf20,max_features.8,
bootstrapFalse,random_state271828,n_jobs1, autres valeurs sklearn1.9.0
archivées. Cibles de partition log1p([eH,eL]), deux sorties jointes. Threads
limités à1. Le support conserve les excursions originales et leurs atomes.

Méthodes : `uniform` avec1/n ; `leaf_forest` avec
w_i=mean_arbre(1[feuille(x_i)=feuille(x_q)]/nombre_points_dans_cette_feuille),
puis normalisation. Même support/ordre gelé pour les deux. Aucune sélection
sur un état réalisé du jour, aucun produit des marginales.

## Noyaux, bandes et candidats communs

Chaque composante historique est appariée : deux noyaux gaussiens
indépendants CONDITIONNELLEMENT à cette composante, tronqués à excursion>=0.
Si son excursion vaut exactement0, remplacer le noyau de cette coordonnée
par un atome exact0. La masse jointe d’un rectangle est
sum_i(w_i * masse_H_i * masse_L_i), pas le produit des masses marginales.

Pour chaque méthode et coordonnée : neff=1/sum(w²), sd pondéré sur tout le
support (zéros inclus), bande=max(sd*neff^(-1/6),0,25/D20_courant). Scott2D
fixé, aucune grille ou demi-bande. Les poids modifient aussi la bande :
le contraste teste **poids et Scott pondéré**, pas les seuls poids.

Largeur de zone40points, delta=40/D20. Pour chaque coordonnée et chaque
méthode,24quantiles pondérés q=linspace(0,.95,24), interpolation de la CDF
du support à poids strictement positifs. Candidats de départ :0,
max(quantile-delta/2,0),max(quantile-delta,0). Prendre l’UNION des deux
méthodes avant conversion aux prix/ticks0,25 ; même grille cartésienne
pour les deux scores. L’uniforme bénéficie donc aussi de candidats issus
de la forêt, mais son critère reste sa masse uniforme. Approximation de
recherche par candidats, pas optimum continu garanti.

ZoneH=[Hconnu00+départH*D20, borne+40], zoneL=[borne-40,
Lconnu00-départL*D20], bords arrondis aux ticks sans franchir la barrière
connue. Préfixe vérifié tick-aligned. Niveaux publiés=centres de zones,
donc erreur admissible20par extrême, H>=L. Une seule paire immuable par
méthode/séance ; égalité de masse résolue par ordre lexicographique des
candidats triés. Zéros aux bords inclus. Aucune retouche intraday.

## Validation, métriques et vérifications

Sélection2021–2023 sur joint des PRIX Globex COMPLETS, toutes séances,
égalité uniforme prioritaire. Choix gelé avant agrégation2024 déjà réutilisé.
2017–2024 est entièrement du développement consulté. Test désigné2025+
fermé. Inconnues, absences et abstentions=échec au dénominateur global.

Rapporter les deux méthodes, contraste interne uniforme/forêt et repère
N04minuit distinct ; C/R, marges, fréquence, échauffement, fits/supports,
neff/bandes, prix conjoint/strict et contacts avant/après. Une capture d’un
extrême déjà formé n’est pas une anticipation ; un atome au préfixe peut
donner un succès de prix sans retour au centre du niveau après publication.
IC descriptifs4semaines/2000réplicats/seed26011, sans correction de
multiplicité ou réutilisation. Masses de noyaux non calibrées ; C01strict
ne valide pas N07 ou le joint complet. Aucun50%présumé ni activation.

Tests avant scores : zéro exact/intégrales tronquées, masse calculable par
quadrature indépendante, contre-exemple au produit des marginales,
support physique, poids manuellement reconstruits/support commun,
cadence/support mensuel figé, ticks/largeur/immutabilité, rejet de labels
futurs et poison des extrêmes finaux COURANTS. Les extrema du préfixe sont
permis. Les modules historiques et le laboratoire ne sont pas modifiés.
