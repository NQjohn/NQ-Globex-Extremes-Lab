# N06 — trois informations sur séances terminées

Gel avant scores N06. N05 clos, aucune combinaison avec sa dispersion.
Hypothèse : le régime d’amplitude récent et l’accumulation de déplacements
intraday sur plusieurs séances apportent une information absente des11
variables N04. NQ seul, pas de GC/Kestrel, pas de production ou test2025+.

## Déduplication

Registre parallèle jusqu’à056. extension_context/liquidity fournit déjà
des moyennes d’amplitude5/20 et leur ratio ; market_math/v8 fournit RV5/20,
volatilité et HAR-range1/5/22. Il existe donc des antécédents multi-séances,
pas de nouveauté universelle. Ces fonctions ne sont pas les trois variables
ci-dessous : médianes aux mêmes jours connus N04 et sommes signées des
close-open intra-contrat, dans l’ablation locale14contre11 à largeur40.
Aucun doublon exact de cette famille sur ce protocole trouvé. Pas de
répétition d’une famille close sous un nouveau nom.

## Variables, disponibilité et contrats

Ajouter EXACTEMENT aux11variables N04 :
1. médiane des ranges des5dernières séances connues clôturées / D20 ;
2. somme des(close-open) de ces5séances / D20 ;
3. même somme des20dernières séances connues clôturées / D20.

D20 est exactement la médiane20du générateur N03/N04, mêmes jours connus,
égalité vérifiée à chaque publication. Les5/20 sont des séances connues,
pas des jours calendaires ; les inconnues ne sont jamais remplies. Chaque
open/close provient du même contrat réellement sélectionné ce jour-là,
sans différence de prix inter-contrats, TR de roll ou prétendu rendement
close-to-close continu. Tracer dates, contrats, première/dernière barre,
disponibilités et max_source_session_end<publication pour18h ET00h.
Le jour courant ne peut jamais entrer entre ses deux publications.

Créer un module de features séparé ; aucune dépendance N01–N05 modifiée.
Les targets complètes passées peuvent être lues pour construire une table,
mais chaque requête filtre explicitement end ET available_at<publication.
Les agrégats ne sont ajoutés à aucun état partagé entre18h et00h sans
preuve de clôture. Les20ranges reconstruits doivent reproduire D20.

## Contraste unique et replis préfixés

Contrôle11variables = N04 hgb_residual gelé, journaux et replay exact.
Une seule nouvelle sortie `hgb_multiday14`, mêmes deux HGB par publication
de C/logR, mêmes paramètres N04,252labels maximum/minimum60, mêmes banques
résiduelles préquentielles252/minimum60, même placement rectangle exact.
Pas de nouvelle variante point. Les prédictions brutes14et leurs erreurs
out-of-time sont archivées ; aucune erreur in-sample ni LOO.

Si le contexte supplémentaire ou une ligne du pool requis est indisponible,
copier la sortie N04 et sa prédiction brute ; aucun zéro inventé, aucune
séance retirée. Les erreurs du repli ne deviennent disponibles qu’à clôture.
Les252labels et dates de banques restent alignés au contrôle ; aucune
prédiction brute disponible ne peut être retirée pour faciliter le score.
Le repli et ses causes sont rapportés. Après l’échauffement de D20, la
disponibilité supplémentaire devrait être identique : le vérifier sans
faire de cette attente une imputation.

Deux horaires18h/00h NY indépendants, même contrat/ancreclose, deux niveaux
fixes, tick0,25, ±20par extrême (largeur40), H>=L et R>0 dans les scénarios.
Même projection physique que N04, aucune dispersion N05, déplacement
intraday, largeur variable, nouvelle source ou nouveau paramètre.

Deux nouveaux modèles de niveaux distincts (un par horaire), cumul26après24.
Deux replays de contrôle non comptés comme essais nouveaux. Sélection
2021–2023 sur JOINT DE PRIX COMPLET, égalité contrôle prioritaire, gel avant
agrégation2024 déjà réutilisé. Pas de nouveaux réglages après scores.
Inconnues/absences/abstentions échouent sur toutes les séances prévues.

Rapporter toutes variantes : prix conjoint/strict, marges, fréquence,
indisponibilités/replis, C/R, contacts avant/après et extrêmes déjà formés.
Contrastes appariés N04 (information isolée), repères N03/N05 distincts,
IC descriptifs4semaines/2000réplicats/seed26011, sans correction de
multiplicité ou réutilisation. Les scores C01 ciblaient strict_joint et
ne calibrent ni le joint complet ni ces nouvelles sorties. Aucun filtre
de confiance ni seuil choisi ;50% reste une cible à démontrer.
