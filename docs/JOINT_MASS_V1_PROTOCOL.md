# Optimisation conjointe — EXP-20261124-005, avant scores

Suite des audits 003/004, mêmes données locales pré-2025, calendrier, 1 551 séances,
embargo qualité, séparation développement/validation, fenêtre 504, minimum 60,
W1=50 et W2=50×ancre/27000 inchangés. Test final toujours fermé.
Utiliser le proxy de volatilité explicitement documenté dans 004 ; aucun ATR exact
n'est revendiqué pour les séances avec TR historique inconnu.

Deux méthodes, sans recherche d'hyperparamètres :

- `joint_clipped_mass` : conserver les paires historiques de distances HOD/LOD,
  les projeter autour de l'ancre avec l'échelle connue, puis choisir exactement
  le rectangle de deux intervalles contigus au tick de largeur <=cap contenant
  le plus de paires. Ceci optimise la masse conjointe d'entraînement au lieu
  d'optimiser deux marges indépendantes. À minuit, projeter H à max(H,haut observé)
  et L à min(L,bas observé) sur les échantillons prédictifs, pour respecter les
  extrema déjà réalisés. Aucun prix historique cible n'est réécrit.
- `conditional_joint_mass` : même optimisation, sur le quart le plus proche des
  exemples historiques admissibles, minimum 60. Distance euclidienne sur
  log(volatilité/prix), et à minuit les distances haut/bas déjà observées à
  l'ancre, normalisées par la volatilité. Chaque dimension est divisée par
  l'IQR du train, plancher 1e-6. Maximum 504 exemples antérieurs, donc au plus
  126 voisins. Le quart est fixé par convention de recherche, pas choisi sur
  les résultats de validation. Aucun label courant ou futur dans la distance.

Huit variantes (deux horaires × deux méthodes × deux caps). Comparaisons
appariées et IC par blocs de 10 séances, 2 000 répétitions, graine 271828.
Résultats exploratoires : essais multiples non corrigés et risque de sélection
sur la validation explicitement conservés. Pas de promotion en production.
Le gain d'entraînement du rectangle exact ne garantit aucun gain de validation.

## Incident de calcul et reprise 006

005 a été interrompue après un premier journal complet (18h, joint_clipped_mass,
W1) pour coût de calcul excessif. Le journal privé et son hash restent conservés,
avec statut partiel ; ce n'est pas un lot de huit variantes terminé.
006 reprend exactement les règles gelées, avec un balayage incrémental du
rectangle optimal et le même départage des ex aequo. Un test compare l'optimum
et les bornes à une recherche exhaustive ; le premier journal doit aussi être
reproduit exactement avant toute interprétation des résultats de 006.
