# Recherche coordonnée — cible intermédiaire 30% à minuit

25 novembre2026. Nouvelle consigne utilisateur : viser30% **à minuit uniquement**,
puis demande explicite de plusieurs agents. Trois branches indépendantes ont
préparé les modèles015/016/017 ; intégration, quatrième modèle018 et audits par
l'agent principal. Aucun élargissement, aucune exclusion de mauvaises séances.

Base de comparaison :17,9884%jointW1 sur1551 séances2019–2024, modèle013
leaf_forest__deviations ; meilleurW2 précédent5,1580%,009007_base.
Les23 cibles inconnues et toutes prévisions absentes restent des échecs.
W1=50 points totaux par zone ; W2=50×ancre/27000 ; ticks0,25, zones contiguës.
Cache pré-2025 inchangé ; test final NQ>=2025 fermé. Aucune activationlive.

## Branches préenregistrées

-015 :4 distributions catégorielles conjointes, seuilsfixes/quantiles, marges
  autorégressives marginalisées et ablation indépendante,8 résultats.
-016 :3 distributions quantilesLightGBM, copule chronologique et hurdle4états,
  normalisationEWMA comme ablation,6 résultats.
-017 :4 sélecteurs d'experts strictement causaux, respect des zones originales,
  fréquence63/126, similarité252 et métaforêt504,8 résultats.
-018 : classement direct de rectangles de largeur imposée par LightGBM,
  deux contextes,4 résultats. Pas de probabilité calibrée proclamée.

26nouveaux résultats et2réplications du contrôle, soit28backtests, tous sur les
mêmes publications de minuit et les mêmescaps. Le contrôle013déviations est
rejoué dans015 pour vérifier l'intégration, borne pour borne.
Les protocoles propres fixent les paramètres avant scoring. Sources primaires
des classesmodèles dans les protocoles ; LightGBM4.6.0 déjà installé, aucun
nouveau package téléchargé pour ce lot. Date de gel et commit dans les résultats.

L'analyse descriptive des erreurs peut utiliser les cibles passées pour concevoir
les hypothèses. Son union des succès des experts est un **oracle après coup**,
jamais un score de modèle disponible à minuit ni une garantie d'atteindre30%.
La bibliothèque d'experts fut sélectionnée sur une validation déjà consultée :
limite explicite supplémentaire pour les sélecteurs, pas résultat indépendant.

## Contrôles d'intégration

Le runner retire hod/lod/future_hod/future_lod/true_extension_state et le drapeau
training_valid de toute requête courante de modèle. Le vrai état n'est attaché
qu'après l'appelprédictif. Les labels historiques sont autorisés uniquement si
end<=cutoff. Les modèles directs copient ou construisent des bornes sans
réoptimiser artificiellement les zones d'un expert. Les manifestes hachent la
bibliothèque source, le cache de variables, le config et chaque journal.

Tests : poison des vérités courantes/futures, frontières temporelles, ticks/caps,
préfixe connu, massessommant1 le cas échéant, stockage immuable. Audit indépendant
de tous les journaux, recalcul des métriques, comparaison W1/W2 au meilleur
précédent apparié, bootstrap blocs10×2000, années/états/futur séparés.
Les hyperparamètres ne sont pas retouchés dans un même identifiant après scores.
Tous les essais défavorables sont conservés. Le choix du meilleur reste
exploratoire, sans correction des nombreux essais antérieurs ni preuve30%.

## Compléments19/20 gelés avant leurs propres scores

Après la première batterie,019 ajoute deux gates sur la géométrie disponible
des prévisions OOS (4résultats) ;020 ajoute deux gates qui peuvent choisir
leHOD d'unexpert et leLOD d'unautre (4résultats). Les propositions restent
exactement unezone par côté, de cap inchangé. Les deux sources sont tracées
et aucune probabilité d'état mixte n'est inventée.

Leurs protocoles séparés fixent les paramètres avant leurs propres résultats ;
la consultation des précédentes validations est déclarée. Total final de cette
étape :36backtests,34nouveaux et2contrôles. Les indépendances algorithmiques et
les tests de poison de labels sont revus par unautre agent ; le test final restefermé.
