# N13 — arbre àfeuilles modales continues, avant scores

Revue primaire et déduplication : NQ_PRIMARY_LITERATURE_REVIEW_2026-11-26.md.
038robust_split=L1, pas perte jointe ;043gain direct mais menu64 ; N13 utilise
des représentants CONTINUS de recouvrement de rectangles et des tolérances
propres àchaque D20_i. Ce changement d'apprentissage n'ajoute pas d'information
de marché, ne réfute pas toutes les anciennes méthodes et ne garantit pas50%.

Minuit seul, mêmes11features/cas/contrats/D20 Q01, HGB Q01 repère historique.
Cibles a_i=(Hfinal−Hpréfixe)/D20_i et b_i=(Lpréfixe−Lfinal)/D20_i>=0,
labels ajoutés après clôture seulement. Chaque ligne admet le rectangle
[max(0,a_i−20/D_i),a_i+20/D_i]×[max(0,b_i−20/D_i),b_i+20/D_i].
Représentant de feuille = point>=0 recouvert par le maximum de rectangles,
calcul exact par balayage et maximum d'intervalles ; égalités : plus petit a,
puis plus petit b. Ce n'est pas le maximum d'une densité ponctuelle àbande libre.

Deux arbres seulement, pas de forêt/seed/grille : profondeur maximale3 (racine0),
minimum40 observations par enfant, fenêtre252 labels connus clos, minimum60.
Fit au premier contexte valide de chaque mois, puis modèle gelé jusqu'au mois
suivant. Toutes11features sont finies comme Q01, aucun nouveau proxy ni imputation
sur le futur. Un seul seuil candidat par feature : médiane du noeud. Enfant
gauche<=seuil, droite>. Aucun autre seuil recherché si inadmissible. Égalités
de gain : feature de plus petit index. Gain<=0 : arrêt. Sous80 lignes : feuille.

Contrôle l2_modal : gain de réduction SSE sur les deux extensions NORMALISÉES,
SSE parent moins SSE enfants. Toutes ses feuilles sont modales, pas moyennes.
Test coverage_modal : gain =maximum de recouvrements gauche +droite −parent.
Même règle de candidats et de capacité, mais topologie/effectifs peuvent diverger
après le premier split ; ne pas promettre des supports identiques àchaque noeud.
Contraste principal coverage_modal−l2_modal, puis chacun−Q01. Deux nouvelles
méthodes àminuit : cumul38 après36 ; contrôles/replays ne sont pas des confirmations.

Au jour courant : Hhat=Hpréfixe+a*D20, Lhat=Lpréfixe−b*D20, arrondi .25,
paire fixe. H>=L et extensions>=0 ; pas de déplacement intraday. Les cibles/
extrêmes préfixes sur ticks garantissent qu'une capture continue d'apprentissage
reste une capture après arrondi au tick, mais l'arrondi peut ajouter des captures
et changer l'argmax : apprentissage continu conservateur, pas objectif tick exact.
Cette propriété doit être testée ; score final toujours vrai±20 après arrondi.
Contexte/pool insuffisant : Q01 exact, visible, aucune séance retirée.

Sélection sur joint des PRIX Globex COMPLETS toutes775 séances2021–2023,
priorité Q01 puis l2_modal puis coverage_modal si égalité ; gel avant2024
réutilisé. Report toutes variantes, inconnu/abstention en échec, fréquences/
replis, C/R, marges/retouches futures et extrêmes passés, IC appariés blocs4semaines.
18h Q01 conservé séparément, pas de choix d'heure par jour. Aucun statut de
confiance calibrée inféré d'un compte de feuille, C01 non appliqué.

Tests avant scores : recouvrement contre calcul indépendant brut sur petits
rectangles de largeurs différentes ; vraie tolérance variable20/D_i ; cas où
MSE et couverture préfèrent deux partitions différentes ; nonnégativité/ties ;
tick conserve captures continues ; labels courants/futurs poison ; fit mensuel
labels clos ; fallback Q01 exact. Archive arbres, dates/supports/targets/D20/
rectangles/quantités SSE et gains. Reconstruction indépendante après scores.
Pas de retune profondeur/minfeuille/seuil/tolérance après scores. Source Q01
inchangée, pas de Kestrel/GC/IV supplémentaire, holdout2025+fermé, R2/caps intacts.
