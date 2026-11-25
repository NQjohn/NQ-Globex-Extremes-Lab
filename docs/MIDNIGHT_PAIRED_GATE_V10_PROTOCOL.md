# Paires d'experts HOD/LOD — protocole020

25 novembre2026, avant tout score020. Objectif utilisateur :30%de couverture
conjointe àminuit sur **toutes** les1551 séances éligibles2019–2024.
Test final NQ>=2025 fermé ; aucun changement d'horaires, de population ou de caps.
W1=50 etW2=50×ancre/27000 **points totaux par zone**, ticks0,25.

## Hypothèse et sorties

Un expert peut bien prévoir le HOD et un autre le LOD. La bibliothèque immuable
de17 experts du lot017 fournit donc jusqu'à17×17=289 paires distinctes.
Chaque sortie copie **exactement une zone HOD** d'un expert et **exactement une
zone LOD** d'un autre, sans union, déplacement, arrondi supplémentaire ou élargissement.
Les sources doivent partager la même publication, clôture prévue, ancre,
contrat, préfixe connu et cap. Le support H>=Hconnu / L<=Lconnu reste imposé.

`source_high_expert` et `source_low_expert` identifient chaque provenance ;
`selected_expert=None`, probabilités des4étatsNone et masse prédictiveNone.
Une paire de zones ne crée pas une distribution d'état validée. Les scores des
gates sont des scores de classement non calibrés, pas des probabilités garanties.

## Données et causalité

Réutiliser `load_experts` de017 sans modifier les journaux ni leur bibliothèque.
Le manifeste copie leurs34empreintes (17sources×2caps) et ajoute celle du cache
canoniquev8. Tous les snapshots restent physiquement pré-2025.
Le contexte fixe12variables est celui de017 (`CONTEXT_COLUMNS`).
Les géométries et leurs échellesATR sont calculées à partir des publications
historiques canoniques, jamais depuis une vérité de la séance courante.

Le gate utilise les<=504dernières séances de sources **closes** avant publication,
y compris les séances avec cible inconnue ou prévision absente, comptées comme
échecs. Avant tout accès à une cible, imposer source.end<=cut et
canonical.end<=cut. Vérifier ensuite l'égalité de toutes les vérités, contrats,
ancres, préfixes et calendriers avec le snapshot canonique clos.
À la prévision, les vérités courantes restent opaques ; seuls les champs
disponibles àminuit et les zones sources déjà publiées sont consultés.

## Deux variantes figées

1. `paired_marginal_gate` : deux classifieurs distincts apprennent l'inclusion
   HOD et LOD de chaque expert. Choisir le HOD au meilleur scoreH et le LOD au
   meilleur scoreL, sans utiliser les succès réalisés de cette séance.
   Pour chaque séance close :17lignes par classifieur, poids1/17par ligne.
2. `paired_joint_gate` : apprendre directement le succès simultané d'une paire.
   Pour chaque séance close :17diagonales et32paires croisées uniformément tirées
   sans remplacement, seed271828. Propositions d'identifiants indépendantes
   des cibles ; aucun centrage sur les gagnants et aucun filtre des positifs.
   Chaque ligne porte le poids1/49 : poids total1par séance.
   À l'inférence : énumérer toutes les paires d'experts disponibles (289si17),
   puis maximiser le score joint. Les indisponibilités connues n'inventent aucune zone.

Dans les deux cas : LightGBM binaire100arbres, learningrate0,04,7feuilles,
profondeur4, minchildsamples30, **minchildweight3**, L2=20, maxbin63,
colsample1, seed271828, n_jobs1, deterministic et force_col_wise.
La contrainte hessienne et la pondération évitent de traiter les nombreuses
propositions d'une même séance comme autant de journées indépendantes.
Refit mensuel et imputation médiane+indicateurs de manque sur le fit clos seulement.
Pas de réoptimisation sur les résultats020, pas de correction de largeur.

Variables du gate : contexte017 ; identité one-hot des experts ; distance des
bornes au préfixe, distance du centre à l'ancre, largeur/ATR et probabilité d'atome
non-extension déjà fournie par l'expert si disponible (sinon manquante).
Le gate joint ajoute l'écart intérieur/extérieur entre les zones, l'asymétrie
d'extension et l'indicatrice de paire diagonale.

Avant120séances closes de la bibliothèque, secours fixe013deviations pourW1,
009base pourW2, ou premier expert disponible dans l'ordre gelé si ce secours
est indisponible. Le secours copie les deux zones du même expert et est signalé.
Aucun filtre de jours à faible score. En cas de bibliothèque entièrement absente,
prévision manquante enregistrée et comptée comme échec.

## Évaluation et limites

2variantes×1contexte×2caps=4résultats, mêmes1551séances, IC appariés et cohortes
deformation/futur évaluées après prévision. Bibliothèque et hypothèse choisies
après consultation de validations antérieures : recherche exploratoire, pas preuve
indépendante de30%. L'oracle après coup « un expertH correct ET un expertL correct »
peut être décrit uniquement comme **borne non prédictive**, jamais comme performance
du gate ou règle disponible àminuit. Aucune activation en production ou TradingView.
