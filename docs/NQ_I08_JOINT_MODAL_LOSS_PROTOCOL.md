# I08 proposé : moyenne log versus masse conjointe40points

**Protocole seulement, aucun calcul I08.** Diagnostic I07 : forte mixture zéro/extensionpositive, erreurs médianes≈42–49points ; P gagne surtout des captures déjà formées et n'améliore pas les anticipations face à U. Hypothèse limitée : à données/support identiques, une action qui maximise directement la masse conjointe dans les deux zones40points peut battre la moyenne log. Aucune nouvelle information de marché revendiquée.

## Contraste unique

Conserver09:25NY UNIQUEMENT pour isoler le changement de perte. Ce n'est pas l'horaire optimal ni une demandeJohn ; son plafond temporel strictjoint205/775 interdit déjà d'y promettre50 %doubles anticipations. Étudier d'autres horaires serait un changement séparé, à apprendre avant leur évaluation, pas une grille sur2021–23.

Même source I07, mêmes1034snapshots2020–23, même échelleD20, mêmes dates/contrats, mêmes pools252/min120 clos avant cutoff, refitmensuel, même disponibilité et buffer30. Une seule nouvelle règle **M**, contre **U**archivé (moyenne log constante) et **R**archivé (records) ; aucun nouveau Pconditionnel ni variante choisie après résultats.

Pour chaque donneurclos i, extensions physiques EHi=Hfinal−Hpréfixe et ELi=Lpréfixe−Lfinal, toutes deux≥0, zéros inclus. Choisir un couple aH,aL≥0 qui maximise exactement :

`sum_i 1(abs(D20_i*aH-EHi)<=20 AND abs(D20_i*aL-ELi)<=20) / n_pool`.

Chaque ligne définit un rectangle admissible normalisé de demi-largeur **20/D20_i**, variable par donneur. Pas une largeur normalisée constante. Objectif conjoint, pas produit de marges, moyenne d'erreur ou union. Tous donneurs de prix connus conservés, ycompris les zéros ; aucune condition sur le firstfutur du jour à prévoir. Tie : aHcroissant puis aLcroissant. Réutilisation déclarée du solveur continu `nq_n13_tree.modal`, sans split, arbre ou nouveau seuil.

Il s'agit exactement du taux empirique de la règle à coefficients fixes aH/aL sous les D20historiques des donneurs, **pas automatiquement de la masse d'une distribution courante au D20dujour**, et pas d'un optimum prédictif universel. Cette hypothèse ne changera pas après score.

Émission M : Hhat=Hp+D20courant*aH, Lhat=Lp−D20courant*aL ; ticks half-even0,25 et contraintes physiques I07. Maximumdeuxniveaux,±20immutables, proximité au cours non limitée. La masse d'entraînement n'est pas une confiance live. Optimum continu puis tick réel : ne pas affirmer optimumexact des succès discrétisés.

Sous120donneurs ou projection nonfinie/nonpositive pourM OU U : repli commun R ; aucune publication si préfixe indisponible. U archivé doit être reproduit exactement et conserver son statut ; si une nouvelle garde commune change un cas, le documenter et comparer tous les contrôles sur cette révision sans toucher I07. Données/labels restent privés.

## Porte avant2026

2020warmup,775dates2021–23 intégrales. Poursuivre seulement si M−U en **joint de prix COMPLETS**≥3points ET borne basse IC95apparié de `contrast`N03gelé>0, et si le jointstrict1m certifié n'est pas inférieur à U. Inconnues/absences échec, strict5m commun et strict1m séparés. Sinon abandon, pas de déplacement/offset/pondération future ajoutés, aucun score2026 de cette famille. Ce gate n'est pas50 %joint, qui reste la cible de mission non démontrée.

Rapporter aussi H/L/union, reconnaissance zéro, fréquence/repli, erreurs, distance et délais. Un gain complet uniquement passé n'est pas un gain anticipatif ; même gate passé, aucune robustessefuture proclamée sans son contraste. Si passé, geler avant rapport2024réutilisé puis initialisation2025 ;2026éventuel restera réutilisé, pas test indépendant.

## Antécédents et tests

N13 utilisait déjà représentants modaux CONTINUS mais comparait surtout critères de SPLIT avec mêmes représentants ; ici contraste représentatif constant **moyenne log vs action modale**, au même snapshot/donneurs. N14/N15 plaçaient/pondéraient une banque de scénarios/résidus ; ici aucun résidu, transport ou loi génératrice, seulement les prix historiques d'extension. N01/N02/root043 sont des antécédents de couverture ; aucune nouveauté universelle ni information nouvelle prétendue.

Avant fit : exactitude du solveur sur petits rectangles à D20variables et atomes0 contre brute force indépendante, replay exact U/R, absence de labels nonclos, poison courant/futur, tick/largeur/repli/immutabilité. BudgetUNEaction nouvelle et deux replays, pas une grille. Ni théorie de toutes les excursions ni arrêtoptimal résolus par cet essai ; aucun achat, live, trade, activation ou modification des capsproduction.
