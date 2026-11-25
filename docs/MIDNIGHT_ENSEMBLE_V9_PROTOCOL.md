# Sélection causale d'experts à minuit — expérience017

25 novembre2026, gel avant les scores017. Objectif utilisateur : **30% de
couverture conjointe HOD+LOD àminuit** sur toutes les1551 séances éligibles2019–2024.
Le but n'autorise ni filtrer des séances difficiles ni élargir les zones.
W1=50points **totaux par zone**, W2=50×ancre/27000, tick0,25. Test NQ>=2025 fermé.

## Interface et bibliothèque figée

`CausalExpertSelector(method, columns=None).forecast(history,current,width_model)`
retourne les zones **exactes** d'un expert déjà calculé pour cette séance/cap,
plus ses métadonnées. Le runner ne réoptimise pas des centres de zones comme
s'ils étaient de vrais échantillons prédictifs. `predictive_rectangle_mass=None`.
Les probabilités4états sont celles de l'expert s'il les fournissait, sinon absentes.

17 experts fixés dans `src/models/regime_ensemble_v9.py:EXPERTS`, issus des
familles011–014, plus009/007_base pour la diversité et le meilleur W2 existant.
Les fichiers privés originaux sont lus et hachés, jamais réécrits. La bibliothèque
est commune aux quatre sélecteurs et construite séparément pourW1/W2.
Toutes les méthodes utilisent exclusivement les scores d'experts de séances
**clôturées avant la publication**. Absence de prévision et cible inconnue :
échec, pas retrait du calcul. La séance courante n'est jamais scorée pour la choisir.

## Quatre règles prédéfinies

1. `expert_beta63` : expert au plus grand taux joint des63 séances closes
   précédentes, lissageBeta(1,1), `(succès+1)/(n+2)`.
2. `expert_beta126` : même règle sur126 séances closes.
3. `expert_regime252` : parmi252 séances closes,63 plus proches du contexte
   connu. Distance quadratique après médiane/IQR sur ce passé seulement,
   indicateurs de manquants à échelle1. ScoreBeta(1,1) sur les63voisins.
4. `expert_meta504` : forêt multivariée128 arbres, profondeur4, feuille30,
   maxfeatures0,8, sansbootstrap, n_jobs1, seed271828, refit mensuel. Cibles
   binaires par expert : a-t-il couvert les deux extrêmes sur cette séance close ?
   Maximum504 observations closes ; score prédictif de succès, pas probabilité
   certifiée ou garantie de couverture. Choix au score le plus élevé disponible.

Contexte figé12variables déjà disponibles àminuit : hauts/bas observés normalisés,
range/position/RV/semi-RV/âge des extrema du préfixe, logATR/prix, logVXNretardé,
part de variance restant dans l'horloge. Aucun vrai état d'extension courant fourni.
L'imputation et les distances sont apprises uniquement dans la fenêtre passée.

Avant60 scores clos disponibles : fallback fixe013/leaf_forest__deviationsW1,
009/007_baseW2. En cas d'expert sans prévision actuelle, seuls les experts dont
les zones sont disponibles au cutoff sont candidats. Si aucun n'existe, prévision
manquante et échec au score global. Ordre fixe de bibliothèque pour les égalités.

Les sources ne commencent qu'en2019 : le fallback rend explicite le démarrage
sans apprentissage du routage. Les modèles de base sont des reconstructions
walk-forward de recherche, pas des publications réellement diffusées en2019.

## Évaluation et limites

4 sélecteurs×2caps=8résultats, mêmes1551séances, indicateurs d'absences conservés.
Comparaison appariée au meilleur minuit W1 précédent17,99% ; bootstrap temporel
blocs10×2000 et bilan annuel/états, sans consultation du test final.
Les sources ont été choisies sur une validation déjà consultée : l'expérience
est exploratoire, aucun gain ne vaut validation indépendante ou production.

Un audit descriptif peut calculer l'union/oracle des experts **après réalisation**,
uniquement pour mesurer leur complémentarité. Cet oracle n'est ni une prévision
réalisable ni un taux de réussite du sélecteur et n'entre dans aucune variable.
Les sources, leurs empreintes et la règle de choix sont conservées pour audit.
