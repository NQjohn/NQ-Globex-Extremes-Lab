# Densité conjointe à minuit — protocole015

25 novembre2026. Cible utilisateur :30%de couverture conjointe sur toutes les
séances éligibles, sans changement des caps. Paramètres figés avant les scores015.

## Population et contraintes

Snapshots existants2017–2024, physique pré-2025 seulement. Validation2019–2024 :
1551 séances de minuit, prévisions manquantes et23 cibles non certifiables
comptées comme échecs. Fenêtre504 observations closes, mintrain60, même split
et même cible de séance Globex complète. Les extensions HOD/LOD sont mesurées
au-delà du préfixe observable18h–00h, en unités du proxyATR historique.
Aucune bougie00h terminée, aucune vérité courante dans les variables ou le fit.
Les états réellement formés ne sont attachés qu'après prévision pour évaluer.
Test final NQ>=2025 fermé. W1=50 etW2=50×ancre/27000, largeur totale par zone,
grille0,25 et même optimiseur exact de rectangle. Aucune activation en production.

## Hypothèse

Les anciennes forêts partitionnent les variables selon l'erreur quadratique
des extensions log-transformées. Une partition apprise pour la **probabilité
des cellules conjointes** peut localiser autrement la masse utile au rectangle
de largeur imposée. Cela ne garantit pas30%, ni une calibration parfaite.

Variables : contexte du meilleur v8 de minuit, groupes
base/market/external/path/liquidity/deviations, sans ajout de données.
Imputation médiane et indicateurs de manque appris sur le fit mensuel clos.

## Quatre variantes prédéfinies

1. `joint_bins_fixed` : zéro atomique séparé pour chaque côté ; bins positifs
   avec seuils[0,125;0,25;0,5;1;2]ATR. Classification du couple de bins,
   pondération des paires historiques par cooccurrence dans les feuilles.
2. `joint_bins_quantile` : même principe, seuils positifs aux quantiles
   [0,2;0,4;0,6;0,8]de chaque marge, calculés uniquement sur le fit courant.
   Les seuils dupliqués sont supprimés, les seuils ne bougent pas avant refit.
3. `joint_autoreg` : classifierP(Hbin|X), classifierP(Lbin|X,Hbin).
   À la prévision, **énumérer et marginaliser tous les Hbins prédits** ;
   ne jamais fournir le vrai Hbin courant au second classifier.
4. `joint_product_bins` : marges indépendantesP(Hbin|X)P(Lbin|X), ablation
   de la dépendance autorégressive, mêmes seuils fixes et même support.

Pour toutes : ExtraTreesClassifier128 arbres, profondeur8, feuille10,
maxfeatures0,8, bootstrapFalse, class_weightNone, gini, n_jobs1, seed271828.
Refit mensuel sur les<=504 observations historiques déjà closes. Avant180
observations, secours causal extension_neighbors, explicitement enregistré.

Dans les deux dernières variantes, la masse prévue pour une cellule est répartie
sur ses paires historiques réelles. Densité locale intra-cellule : distance
quadratique moyenne en variables normaliséesIQR du train (indicatrices manquantes
échelle1), bande médiane des distances positives, poids0,05+0,95exp(-d/(2b)).
Une combinaison de bins sans paire historique ne crée aucun point artificiel :
sa masse est retirée puis renormalisée sur le support empirique. Limite explicite.

La sortie conserve les paires continues d'extensions de l'historique, et non
seulement les centres des cellules. Les quatre probabilités d'état sont la masse
pondérée de ces mêmes paires. Pas de paramètre ajusté sur les scores courants.

4méthodes×1jeu de variables×2caps=8résultats. Comparaison appariée au meilleur
v8 minuit17,99% W1, mêmes séances, IC bootstrap par blocs comme précédemment.
Conserver les résultats négatifs ; choix exploratoire sur validation déjà consultée,
sans correction automatique des essais multiples. Seul le test fermé pourrait
ensuite fournir une validation indépendante après gel explicite.

Contrôle d'intégration ajouté avant scoring par l'agent principal : reproduction
leaf_forest__deviations de013 sous les deuxcaps, soit10backtests015 au total,
dont8méthodes nouvelles et2contrôles identiques attendus.
