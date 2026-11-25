# Minuit : densités par quantiles et états — protocole016

Préenregistré le25novembre2026 avant calcul des scores016. Cible utilisateur :
**30% de couverture conjointe HOD+LOD à minuit**, sur les mêmes1551 séances
éligibles2019–2024. Il ne s'agit pas d'un taux présumé. Toutes les séances et
absences restent au dénominateur. Test finalNQ>=2025 fermé.

W1=50points totaux par zone, W2=50×ancre/27000, tick0,25, zones contiguës et
figées. Aucun conformal, quantile ou état ne permet de relâcher le cap.

## Hypothèse et variantes

Le meilleur précédent,17,99%jointW1, repose sur une forêt de distributions.
Ce lot teste une distribution conditionnelle par quantiles et une dépendance
empirique entre les deux extensions, plutôt qu'une simple régression de moyenne.

Les cibles sont `(HOD−H_connu)/ATR` et `(L_connu−LOD)/ATR`, non négatives.
La vérité de la séance courante et son état futur ne sont jamais lus.

1. `quantile_direct_copula` :14 modèles de quantiles LightGBM sur log1p des
   extensions, incluant les zéros. Copule de PIT appariés estimée hors fit.
2. `quantile_hurdle_copula` : classifier des quatre états (aucune extension,
   Hseul, Lseul, lesdeux). Quatorze régressions quantiles sur les sévérités
   strictement positives, avec l'état comme variable conditionnelle. À la
   prévision, les quatre états sont énumérés puis marginalisés ; l'état courant
   réalisé n'est pas utilisé. Atomes exacts à zéro et copules par état.
3. `quantile_hurdle_ewma` : même modèle, sévérités normalisées par l'EWMA0,94
   historiquement disponible de chaque publication. Reconversion explicite en
   unitésATR originales ; aucune modification du cap de largeur. Si EWMA
   absente, fallbackATR signalé, jamais une volatilité inventée.

Un seul contexte, identique au meilleur modèle v8 de minuit : base, marché,
IV retardée, parcours, liquidité, déviations.3 modèles×2 caps=6 résultats.

## Paramètres figés

- Fenêtre504 observations certifiables closes ; refit au premier cutoff du mois.
- Minimum60 observations ; avant180, secours voisins d'extensions v7 signalé.
- Calibration chronologique : dernièreceil(n/4), minimum42 ; exclue du fit de
  classification et des régressions. Aucune validation courante pour calibrer.
- LightGBM installé4.6.0, CPU singlethread, deterministic, force_col_wise.
 80arbres, taux0,04,7feuilles, profondeur3, feuille25, L2=5,
 colsample0,8, seed271828. Aucun early stopping piloté par validation.
- Quantiles `[0,05;0,15;0,30;0,50;0,70;0,85;0,95]` par extrême.
  Réarrangement monotone puis extrapolation linéaire fixe jusqu'à0 et1 en
  espace log1p. Moins40 sévérités positives : quantiles empiriques constants
  des seules sévérités connues, fallback explicite. Aucune sévérité fictive
  créée pour un axe jamais positif dans le fit.
- PIT sur calibration seulement ; randomisation des égalités seed271828,
  nécessaire pour les atomes de la version directe. Les paires sont conservées.
- Hurdle : correction des probabilités par fréquences de calibration lissées+1,
  ratio borné[0,25;4], puis renormalisation ; état absent du fit gardé à zéro.
- Supports : jusqu'à384 paires dans la version directe ; jusqu'à385 points hurdle
  (1pourétat0,96pourétat1/2,192pourétat3). Masse par état inchangée lors de
  l'échantillonnage. Utiliser toutes les paires de calibration si leur nombre
  est sous le plafond ; sinon sous-échantillonner par indices régulièrement
  espacés. Ne pas surpondérer le début du suffixe par répétition incomplète.
  Si un état manque en calibration mais existe dans le fit,
  copule indépendante uniformisée seed271828, hypothèse explicitement tracée.
- Sévérité positive minimale1e−6 pour stabilité numérique et séparation des
  atomes, pas une barre de marché synthétique. Extrema prédits évalués uniquement
  contre les vrais HOD/LOD certifiés. Optimiseur joint et caps du projet inchangés.

## Évaluation et limites

Rapporter HOD, LOD, joint global, absences, années, états réalisés seulement
après publication, IC appariés versus17,99%et contrôle. Toutes les variantes
défavorables seront conservées. Pas de promesse de couverture conditionnelle,
de30%, ou de calibration parfaite sous rupture de régime. Le PIT empirique et
les extrémités discrétisées ne constituent pas un modèle exact des queues.
Les restrictions de calendrier, proxyATR et vintagesIV du v8 restent présentes.
Aucune promotion de production ni nouvel accès à la réserve finale.

Sources primaires (consultées25novembre2026) :

- LightGBM4.6, objectifs quantiles, alpha et déterminisme :
  https://lightgbm.readthedocs.io/en/v4.6.0/Parameters.html
- Régression quantile et paramètres de l'estimateur :
  https://lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.LGBMRegressor.html
- Densités conditionnelles / intervalles, motivation générale, pas une garantie
  appliquée à ce backtest de série temporelle :
  https://proceedings.mlr.press/v108/izbicki20a.html
