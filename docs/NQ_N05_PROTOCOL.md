# N05 — échelles conditionnelles doublement préquentielles

Gel avant scores de niveaux N05. Diagnostic adaptatif sur2017–2024 déjà
réutilisé, sans prétention de validation indépendante. Test désigné2025+
fermé, NQ seul, aucun Kestrel/GC, R2 et caps production inchangés.

## Motivation et déduplication

Les erreurs des prévisions brutes N04, faites avec labels précédemment
clôturés, dépendent partiellement du contexte connu. Sur749cibles connues
2021–2023 à18h, l’erreur absolue C/D est0,247 dans le premier quartile de
RV de la fenêtre connue,0,407 dans le quatrième (187/188séances), ratio1,65.
Le logR est beaucoup moins sensible (ratio0,90) ; àminuit C/D ratio1,10.
Tous les bins/cohortes/effectifs sont conservés dans diagnostic.json. Les
quartiles sont rétrospectifs : ils ne sélectionnent pas les publications
et ne deviennent pas des transformations prédictives. Ce signal modeste
justifie un essai d’hétéroscédasticité, pas une promesse de couverture.

Registre parallèle actualisé jusqu’à056. EXP023=hourly/v13 et EXP034=
rectangle numérique/v26, également consultés. Pour lever l’ambiguïté de
numérotation, les rapports forecast_residual/v23 (EXP031) et
future_transport/v34 (EXP042) ont aussi été lus. Le premier repondère des
résidus par feuilles de forêt ; le second transporte des excursions futures
sous barrières. EXP047 ajoute un biais de géométrie conditionnelle avant
tanh, EXP051 transporte des sévérités positives locales avec LOO. Aucune
première découverte du transport n’est revendiquée. N05 conserve les
centres bruts N04 et les mêmes identités/poids de résidus, mais apprend
deux échelles sur erreurs hors temps et stocke l’échelle historiquement
connue de chaque prévision. Aucun LOO ni restandardisation rétroactive.
Le laboratoire a d’autres caps/périodes : pas de comparaison de taux bruts.

## Deux étages causaux

1. Réutiliser exactement les prévisions brutes N04 archivées de
   z=((C-anchor)/D,log(R/D)), onze variables path, mêmes labels/jours et
   pool252. Archives liées par empreintes au gel N04 et à C01. Pas de refit
   du centre ; son max_fit_label_end doit précéder sa publication.
2. À chaque publication, régresser t_j=log(max(|e_j|,0,01)), où
   e=z_réalisé-z_prédit est une erreur N04 véritablement préquentielle.
   Les deux composantes sont sans dimension : C/D et logR. Utiliser au
   plus252erreurs antérieures clôturées, minimum60, les mêmes11variables,
   ridge lambda10, intercept libre ; moyenne/écart-type des variables
   ajustés sur ce seul pool, sd<1e-9 remplacé par1. Aucun scaler futur.
   s_j=exp(clip(t_prédit_j,log(0,05),log(2))) est une échelle positive
   de magnitude géométrique absolue, pas un écart-type gaussien ou une
   probabilité. Gardes fixes et activations rapportées. Aucun hypergrid.

À la publication historique i, stocker s_i avec son timestamp, son
scale_fit_end et le stage1_fit_end. Après clôture seulement, calculer
u_i=e_i/s_i. Ne jamais remplacer s_i par une estimation ajustée aujourd’hui.
Pour une nouvelle publication q : scénarios z_q+s_q*u_i. Ordre/date et
poids uniformes des mêmes252dernières erreurs que N04 restent identiques.
Les dépendances appariées signées C/logR sont conservées ; aucune rotation
ni modèle de corrélation ajouté. Le modèle suppose la forme standardisée
relativement stable : hypothèse à tester, pas fait acquis.

Échauffement préfixé : conserver toutes les erreurs N04. Jusqu’à disposer
de60erreurs pour le fit d’échelle ET d’échelles historiques connues pour
TOUTES les lignes des dernières252erreurs disponibles, recopier exactement
la décision N04 pour l’ensemble de la publication. Ce repli n’exclut aucune
séance, ne modifie pas le statut de prévision N04 et est rapporté séparément.
Les échelles continuent d’être archivées durant ce repli pour sa sortie
naturelle. Une identité s_i=s_q=1 doit reproduire exactement les erreurs,
scénarios et niveaux du contrôle. Le contrôle est rejoué et comparé aux
journaux gelés N04 ; il ne constitue pas un nouvel essai indépendant.

Les prédictions des deux horaires précèdent l’ajout de tous les labels du
jour. Vérifier stage1_fit_end<publication<label_end et, pour chaque échelle,
scale_fit_end<publication ; chaque erreur/support a label_end<publication
courante. Les erreurs standardisées et horodatages restent locaux privés.

## Placement, métriques et nombre d’essais

Contrôle `hgb_residual_control`, nouvelle règle `conditional_scale` ; deux
horaires18h/00h NY indépendants, une paire fixe par séance, tick0,25,
±20points par extrême. Projection physique et exponentielle de N03/N04
inchangées : R>0, H>=L, extrêmes connus àminuit pris en compte. Ne pas
forcer l’encadrement d’une ancienne ancreclose18h. Aucun remplacement
intraday ou largeur variable. Cible principale : HOD/LOD Globex COMPLETS.

Deux nouvelles variantes non identiques (une règle ×deux horaires),
cumul24comparaisons locales distinctes après22 ; deux replays de contrôle
et les tests identité sont consignés séparément, pas comptés comme preuves.
Sélection2021–2023 séparément par horaire sur taux JOINT DE PRIX complet,
égalité contrôle en premier, gel avant agrégation2024 déjà consulté.
Contrairement à N04, la sélection utilise ici explicitement le prix complet,
comme demandé pour N05 ; anticipations strictes et contacts restent des
diagnostics séparés. Tous les résultats, même négatifs, sont publiés.

Chaque séance prévue demeure au dénominateur : inconnue/abstention=échec.
Prévisions de contrôle et de dispersion ont la même fréquence. Rapporter
joint prix/strict, marges, contacts, C/R, repli/activation, concentrations
non calibrées et contrastes appariés N04/N03 (prix ET strict). IC descriptifs
bootstrap circulaire quatre semaines,2000réplicats,seed26011, aucune
correction de multiplicité/réutilisation.

Score de distribution secondaire : energy score empirique uniforme en
(C/D,log(R/D)), APRÈS projection physique des scénarios. ES=mean||X-y||
-sum_{i<j}||X_i-X_j||/n². Unités sans dimension et poids égaux des deux
coordonnées fixés avant scores. Ce score n’est ni une probabilité de succès
ni le critère de sélection ; son amélioration sans gain de couverture
fixe n’atteint pas l’objectif50%. Aucun nouveau réglage de N05 après scores.
