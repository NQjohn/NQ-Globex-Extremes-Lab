# Gate de couverture partagé sur la géométrie des prévisions —019

25 novembre2026. Deux variantes proposées avant lecture des résultats détaillés017,
avant tout score019. Les paramètres sont fixés dans ce protocole et le code.
Un message ultérieur a indiqué que017restait sous le contrôle ; cette information
ne change aucun paramètre019 ni la bibliothèque d'experts déjà figée.

Objectif :30%de couverture **conjointe HOD+LOD àminuit** sur les1551séances2019–2024.
Prévisions absentes et23cibles inconnues restent des échecs. W1=50points totaux
par zone, W2=50×ancre/27000, ticks0,25 et heure00h inchangés. Test final>=2025 fermé.

## Hypothèse et données

L'oracle ex post017 (40,75%W1) signale une complémentarité, pas une méthode causale
de sélection. Les12contextes du premier gate ne décrivaient pas l'emplacement des
zones proposées. On teste ici un gate binaire partagé entre les17experts originaux
de `regime_ensemble_v9.EXPERTS`, sans ajouter les nouveaux015–018après leurs scores.
Chaque exemple d'apprentissage est une proposition d'expert OOS d'une séance
**déjà close**. Label1si les deux vrais extrêmes étaient dans les deux zones,
sinon0 ; cible inconnue=>0. Les propositions absentes n'ont pas de géométrie,
donc ne sont pas candidates ; cela ne retire aucune séance au score global.

Les vérités courantes ou futures ne sont jamais consultées par le gate.
Le contexte historique provient d'une copie des seuls champs connus du fichier
pré-2025v8 (aucun hod/lod, future_hod/lod, true_extension_state ou training_valid).
Les journaux de base restent opaques pour leurs vérités jusqu'à end<=cutoff.

## Variables disponibles àla publication

- BornesH/L par rapport au haut/bas déjà observés, centres par rapport àl'ancre,
  largeurs divisées par l'ATR historique connu ; pas de nouvelle largeur.
- Indicateurs de contact des zones avec les extrêmes déjà connus (atomes possibles,
  pas connaissance de l'état réel de fin de séance).
- Probabilités4états de l'expert, lorsqu'elles existent, et masque de disponibilité.
  Absence conservéeNaN, pas probabilité inventée.
- Distances aux centres médians de la bibliothèque, IQRdes centres et fractions
  de propositions qui se recouvrent enH, enL et simultanément. Ce consensus utilise
  seulement les zones prépubliées, jamais l'extrême final.
- Identité d'expert codéeone-hot pour éviter une ordinalité artificielle.

`geometry_compact` : les12contextes fixés017, plus24variablesgéométriques et17identités.
`geometry_full` : tous les groupes base/market/external/path/liquidity/vol_math/
deviations/clock/calendar v8, plus exactement la même géométrie et les identités.
LightGBM gère les contextes manquants nativement ; aucune imputation globale future.

## Apprentissage et sélection figés

Refit **mensuel**, dernières504séances éligibles closes, minimum60séances avec
propositions. Les propositions d'une séance se partagent un poids total1 ; le
nombre effectif de séances n'est jamais présenté comme17fois plus d'observations.
Pas de séparation aléatoire de propositions corrélées entre entraînement/validation.

LightGBM binaire :120arbres, learning_rate0,04, num_leaves7, max_depth3,
min_child_samples120, min_child_weight0,5, max_bin63, reg_lambda5, reg_alpha0,
colsample_bytree0,9, subsample1 sans bagging, n_jobs1, seed271828,
deterministic=True etforce_col_wise=True. Aucun early stopping ni réglage sur019.
Si une seule classe existe dans le fit : score constant lissé, pas pseudo-fit.

Àchaque séance/cap, choisir la proposition disponible au score le plus élevé.
Égalités : ordre fixe de la bibliothèque. Avant60séances closes avec propositions,
fallback fixe013/déviationsW1 et009/007_baseW2. Si aucune proposition : prévision
manquante. Les bornes originales sont recopiées exactement ; aucune moyenne ou
réoptimisation de centres en faux échantillons. Masse prédictiveNone explicite.
Les probabilités4états restent celles du seul expert sélectionné, sans garantie
de calibration après routage. Le score du gate est également non calibré.

Deux variantes×deuxcaps=4comparaisons. Comparer au contrôle17,99%W1 et5,16%W2
sur1551séances, absences incluses, IC appariés blocs10×2000 et détailsannuels.
Le gel019 intervient après consultation de nombreuses validations précédentes :
tous les résultats restent exploratoires ; aucune activation de production.
L'oracleW2de23,28%limite cette bibliothèque, pas les autres architectures.

Source API : [LightGBM4.6classifier](https://lightgbm.readthedocs.io/en/v4.6.0/pythonapi/lightgbm.LGBMClassifier.html).
