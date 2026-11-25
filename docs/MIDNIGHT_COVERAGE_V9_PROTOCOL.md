# Recherche v9 — objectif 30% à minuit, classement direct des rectangles

25 novembre2026. L'utilisateur concentre maintenant la cible intermédiaire sur
**30% de couverture conjointe à minuit**. L'objectif long terme de la mission
n'est pas un résultat acquis. Aucune étude18h dans ce lot.

EXP-20261125-018 : deux modèles, contexte du meilleur v8 avec déviations, puis
contexte compact base/path/vol_math. Même1551 séances2019–2024, mêmes masques
d'entrée, mêmes23 cibles inconnues comme échecs, testfinal>=2025 fermé.
W1=50, W2=50×ancre/27000 points totaux par zone, ticks0,25, immutabilité.

Différence avec la forêt de régression : apprendre directement l'événement
« HOD ET LOD inclus dans ces deux intervalles fixes », plutôt qu'une erreurMSE
sur leurs positions. Fit mensuel, fenêtre504 certifiable, minimum60,
secours empirique <180observations.

Pour chaque observation close du fit :32 propositions par cap. Les coordonnées
proviennent de tirages indépendants dans les marges du pool fermé du fit et
d'un décalage uniforme d'au plus la largeur. Une proposition est toujours le
rectangle [Hconnu,Hconnu+cap] / [Lconnu−cap,Lconnu]. Aucun suréchantillonnage de
positifs centré sur le résultat de l'observation courante. Le label est joint.
La largeur normalisée par l'ATR historique est une entrée imposée du classifieur.
Prétraitements et propositions apprennent exclusivement sur le fit déjà clos.
La ligne concernée est exclue de son propre pool de propositions, sur les deux
marges. Largeurs W2 et coordonnées d'apprentissage sont aussi arrondies au tick,
comme à l'inférence. Les propositions d'une même séance sont dépendantes : le
nombre d'observations indépendantes n'est jamais assimilé au nombre de propositions.

LightGBM binaire100 arbres,lr0,05,15feuilles,maxdepth5,minchild30,L2=10,
colsample1,seed271828,n_jobs1,deterministic. Àla publication, grille de positions
aux quantiles0/0,02/0,05/0,1/0,15/0,2/0,3/0,4/0,5/0,6/0,7/0,8/0,9/0,95
du pool historique, décalage−demilargeur, coordonnées arrondies au tick.
Zéro est ajouté explicitement aux deux grilles, même sans atome nul dans le fit.
Les largeurs réelles sont arrondies vers le bas au tick, jamais élargies.
Maximum du score parmi les candidats ; aucun filtre des journées à faible score.
Le score de classement n'est PAS une probabilité calibrée ni une garantie30%.

Toutes les séances restent au dénominateur. Les états formés/extensions sont
attachés après prévision pour évaluer. Comparaisons appariées au meilleur v8,
bootstrap blocs10×2000, résultats annuels et futurs séparés. Essais exploratoires
sur validation déjà consultée, pas de promotion en production. Quatre résultats
(deux contextes×deuxcaps), paramètres gelés avant tout score018.
