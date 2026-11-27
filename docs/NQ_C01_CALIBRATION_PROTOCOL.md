# C01 — diagnostic chronologique de confiance et fréquence

Protocole fixé avant ses scores ; aucune nouvelle prévision de niveaux.
Archives réelles N03 ridge_path_residual et N04 hgb_residual, chacun à18h
et00h séparément, sans choisir le meilleur horaire ou modèle après coup.
Mêmes séances/cibles Globex complètes, tolérance20 et statuts diagnostiques.
2017–2024 reste du développement réutilisé ; aucun test indépendant ni
preuve de calibration live, aucun prix2025+ lu. Niveaux inchangés.

Cible de confiance : succès conjoint **vérifié et anticipé**, strict_joint
des journaux. Une cible inconnue est un non-succès vérifié, pas une mesure
de l’échec physique réel ; cette distinction limite l’interprétation des
probabilités. Les abstentions échouent dans tous les taux globaux.

Variable unique : logit(concentration des scénarios), bornée à[1e-6,1-1e-6].
Cette concentration n’est pas elle-même une probabilité calibrée.
Régression logistique monotonement croissante : intercept libre, pente>=0,
pénalité L2=10 sur pente (somme des pertes +10*pente²/2), intercept borné
[-20,20], pente[0,20], L-BFGS-B maxiter200,ftol1e-12. Un fit par publication
sur les756 dernières prévisions résiduelles réellement émises dont les
labels sont déjà clôturés ; minimum252observations,10succès et10échecs.
Si critères absents ou convergence absente : pas de score/abstention de
confiance, niveaux diagnostiques conservés. Transformée logit prédéfinie,
aucun scaler ajusté sur l’avenir, aucune erreur in-sample utilisée comme
preuve. Contrôle constant : fréquence passée lissée (succès+1)/(n+2).

Prévisions de confiance calculées avant ajout du label du jour. Les sources
de labels et leurs horaires de clôture proviennent du calendrier gelé.
Assertions end<label_publication courante sur tout le pool. Aucune fenêtre,
pénalité, borne ou seuil choisie selon les résultats. Archives privées
causales, agrégats et courbes publics, pas de données propriétaires au push.

Courbe de fiabilité2024 : bins de probabilité [0,.02,.05,.10,.20,.50,1],
effectifs et taux observés par bin, moyenne prédite. Incertitudes
descriptives bootstrap circulaire quatre semaines sur l’ensemble du
calendrier2024 (pas seulement les jours du bin),2000réplicats,seed26011 ;
pas de correction de multiplicité. Ne pas masquer les bins peu fournis.
Brier et log-loss sur les seuls scores émis, avec leur effectif et le
contrôle constant sur exactement les mêmes jours. Pas d’annonce de
confiance individuelle pour les petits effectifs ou hors validation future.

Courbe fiabilité/fréquence et tableau de décision aux seuils fixes
[0,.02,.05,.10,.20,.50] : fréquence des scores au-dessus du seuil sur les259
séances prévues, succès conditionnels sur les jours sélectionnés, succès
globaux sur259, abstentions sur259. Les absences de score sont abstentions.
Un taux conditionnel élevé ne remplace jamais la cible50%globale. Aucun
seuil retenu/activé dans ce lot, même si un sous-groupe est favorable.

Tous les statuts restent `unverified_research` : le score est un candidat
de confiance reconstruit chronologiquement, pas une probabilité live
certifiée. Conserver séparément deux niveaux diagnostiques quotidiens et
statut d’exploitabilité. Une future validation sur un périmètre intact ou
des prévisions prospectives sera nécessaire avant toute promotion.

Ce diagnostic ne s’ajoute pas aux22comparaisons de modèles de niveaux ;
ses quatre séries de calibration et six seuils par série sont consignés
distinctement, sans optimiser les prix ni consommer le holdout.
