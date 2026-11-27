# N04 — non-linéarité du centre et de log-amplitude

Gel avant scores N04, 26 novembre 2026. Hypothèse : les onze variables
clôturées path de N03 ont une relation non linéaire avec C/log(R), que sa
régression linéaire manque. Aucun ajout de variable, source ou fenêtre.

Deux modèles HistGradientBoostingRegressor sklearn 1.9.0, un par cible,
API locale vérifiée. Paramètres : loss=squared_error, learning_rate=.05,
max_iter=80, max_leaf_nodes=7, min_samples_leaf=25,
l2_regularization=10, max_bins=64, early_stopping=False,
random_state=26026. Autres paramètres par défaut de cette version, archivés
dans le manifeste. threadpoolctl limite tous les pools à un thread. Aucun
réglage ou early stopping sur les données de validation. Bins construits
sur le seul pool d'entraînement, sans transformation supervisée extérieure.

Mêmes cibles complètes C=(H+L)/2, R=H-L, y=((C-anchor)/D,log(R/D)),
mêmes variables, mêmes 252 labels précédents maximum, minimum60, mêmes
horaires18h/00h indépendants, disponibilités, calendriers/contrats et
ancreclose que N03. Aucun cours2025+ décodé. 2017–2024 est du développement
réutilisé ; 2024 n'est pas un test indépendant. Aucun Kestrel, GC ou R2.

Deux sorties d'un UNIQUE fit par cible/publication : `hgb_point` et
`hgb_residual`. Les prévisions brutes sont identiques, conservées localement
pour contrôle ; seule la décision de placement change. Résidus appariés
préquentiels des prévisions passées, intégrés seulement après clôture ;
banque252 maximum, minimum60. Aucun LOO ou résidu d'ajustement. Les deux
horaires du jour sont calculés avant ajout de ses labels. Assertions sur
fit_end < publication < label_end, et label_end < publication courante.

Projection physique, garde exponentielle, ticks0,25, optimiseur rectangle
exact et replis identiques à N03. Chaque zone garde sa largeur40 (±20).
Cible complète aussi à minuit ; métriques de première occurrence future
et contacts après publication séparées. Deux niveaux diagnostiques si
ancre/D disponibles ; échauffement/variables manquantes = abstention et
échec global. Masse des scénarios = concentration, pas confiance calibrée.

Quatre nouvelles comparaisons (2 variantes ×2 horaires), cumul local22.
Sélection indépendante par horaire sur taux conjoint anticipé2021–2023,
égalité point avant résidus. Geler avant agrégation2024 déjà consulté.
Contrôle principal hgb_residual versus ridge_path_residual N03, mêmes11
variables et séances ; réutiliser les journaux N03 gelés. Contrôles N01
médiane et N02 sélectionnés distingués, car leur représentation diffère.
Rapporter toutes variantes, C/R, marges, global/conditionnel, fréquence,
retouches, IC descriptifs et contrastes appariés quatre semaines. Les
négatifs restent archivés, aucune grille après scores.

Registre parallèle consulté jusqu'à056 : familles de forêt/geometry035/047,
résidus023/034/051 et activité056 existent ; N04 n'est pas une découverte
indépendante de la non-linéarité. C'est l'ablation locale contrôlée de la
fonction de régression N03, sans changer variables ni objectif. Leurs caps
et cohortes ne permettent pas de comparer directement les taux bruts.

Après ce lot : protocole distinct de calibration chronologique sur des
prévisions archivées, sans promouvoir la concentration en probabilité ni
retirer les abstentions du dénominateur global. Aucun indicateur activé.
