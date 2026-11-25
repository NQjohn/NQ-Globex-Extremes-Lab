# Sources consultées — 2026-11-24

Les résumés ne sont pas des preuves de performance NQ. SSRN : notice seulement, accès intégral bloqué.

## S001 — E-mini Nasdaq-100 contract specifications

- URL : https://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100.contractSpecs.html
- Auteur : CME Group ; date : non indiquée ; consultation : 2026-11-24
- Résumé : Page produit ; tableau dynamique non intégralement extrait.
- Hypothèse : Fixer contrat, tick et session avant étude.
- Limites : Extraction dynamique incomplète ; ne pas utiliser une brochure ancienne comme calendrier courant.
- Licence : Droits CME ; aucune redistribution de données.
- Intérêt : Référence marché
- Expériences : Audit produit et calendrier
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S002 — CME Group Holiday and Trading Hours

- URL : https://www.cmegroup.com/trading-hours.html
- Auteur : CME Group ; date : 2026 ; consultation : 2026-11-24
- Résumé : Horaires et jours fériés par produit et date ; horaires CT sauf indication.
- Hypothèse : Calendrier produit évite fausses séances et clôtures.
- Limites : Tables dynamiques historiques non ingérées ; notes de trade-date peuvent traverser un jour férié.
- Licence : Droits CME
- Intérêt : Critique
- Expériences : Ingestion versionnée des segments OPEN
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S003 — How to export chart data

- URL : https://www.tradingview.com/support/solutions/43000537255-how-to-export-chart-data/
- Auteur : TradingView ; date : non indiquée ; consultation : 2026-11-24
- Résumé : CSV des données chargées du graphique et indicateurs.
- Hypothèse : Récupérer légalement OHLC et plots accessibles.
- Limites : Dépend des données chargées et des sorties plot ; dessins et tables non garantis.
- Licence : Conditions TradingView, données fournisseurs
- Intérêt : Collecte
- Expériences : Exports 5m et 1h réalisés
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S004 — Repainting

- URL : https://www.tradingview.com/pine-script-docs/concepts/repainting/
- Auteur : TradingView ; date : non indiquée ; consultation : 2026-11-24
- Résumé : Différences historique et temps réel à auditer pour les séries Pine.
- Hypothèse : Décaler les données HTF et distinguer confirmation, dessin et disponibilité.
- Limites : Une déclaration no repaint ne remplace pas une expérience live/reload.
- Licence : Documentation TradingView
- Intérêt : Audit indicateurs
- Expériences : Snapshots publication, reload, replay, HTF
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S005 — Symbology

- URL : https://databento.com/docs/conventions/symbology
- Auteur : Databento ; date : non indiquée ; consultation : 2026-11-24
- Résumé : Identifiants de contrats et symboles continus décrits par fournisseur.
- Hypothèse : Conserver mapping temporel des contrats et politique de roulage.
- Limites : Symbole continu ne suffit pas à connaître un prix ajusté ni un contrat négociable.
- Licence : Conditions Databento ; vérifier contrat de données
- Intérêt : Provenance
- Expériences : Manifeste instrument/roll par date
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S006 — Adaptive Conformal Inference Under Distribution Shift

- URL : https://arxiv.org/abs/2106.00170
- Auteur : Isaac Gibbs; Emmanuel Candès ; date : 2021-06-01 ; consultation : 2026-11-24
- Résumé : Adaptation en ligne du taux de couverture face aux changements de distribution.
- Hypothèse : Adapter une calibration temporelle après entraînement figé.
- Limites : Couverture à long terme ne garantit ni couverture conditionnelle ni cap étroit de 50 points.
- Licence : Licence arXiv spécifique non vérifiée ; aucun texte reproduit
- Intérêt : Calibration
- Expériences : ACI avec cap strict et taux de refus publié
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S007 — Conformalized Quantile Regression

- URL : https://arxiv.org/abs/1905.03222
- Auteur : Yaniv Romano; Evan Patterson; Emmanuel Candès ; date : 2019-05-08 ; consultation : 2026-11-24
- Résumé : Calibrer des intervalles issus de quantiles conditionnels.
- Hypothèse : Estimer asymétrie puis calibrer sur fenêtre séparée.
- Limites : Garanties usuelles requièrent hypothèses ; séries financières non échangeables ; joint != marginal.
- Licence : Licence arXiv spécifique non vérifiée
- Intérêt : Quantiles
- Expériences : CQR chronologique et score conjoint
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S008 — Conformal prediction for time series

- URL : https://arxiv.org/abs/2010.09107
- Auteur : Chen Xu; Yao Xie ; date : 2020-10-18 ; consultation : 2026-11-24
- Résumé : EnbPI construit des intervalles temporels avec résultats sous hypothèses supplémentaires.
- Hypothèse : Comparer calibration résiduelle séquentielle à distribution empirique.
- Limites : Aucune garantie automatique sur NQ ou sous cap fixe.
- Licence : Lien CC présent ; version exacte à vérifier
- Intérêt : Calibration temporelle
- Expériences : EnbPI validation rolling
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S009 — EnbPI official implementation

- URL : https://github.com/hamrel-cxu/EnbPI
- Auteur : Chen Xu; Yao Xie ; date : non indiquée ; consultation : 2026-11-24
- Résumé : Code officiel de la méthode, branche journal distincte.
- Hypothèse : Reproduire avec version figée et adaptation documentée.
- Limites : Pas de modèle NQ fourni ; ne pas réutiliser aveuglément les splits exemples.
- Licence : MIT affichée dans dépôt
- Intérêt : Reproductibilité
- Expériences : Pin commit avant adaptation
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S010 — Prediction Intervals for Gradient Boosting Regression

- URL : https://scikit-learn.org/stable/auto_examples/ensemble/plot_gradient_boosting_quantile.html
- Auteur : scikit-learn contributors ; date : non indiquée ; consultation : 2026-11-24
- Résumé : Exemple de perte quantile pour intervalles de régression.
- Hypothèse : Modèles de quantiles conditionnels simples avant bibliothèques complexes.
- Limites : Exemple pédagogique sans preuve de couverture NQ.
- Licence : Licence projet scikit-learn ; vérifier fichiers repris
- Intérêt : Baseline ML
- Expériences : Quantiles 0.05..0.95, validation chronologique
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S011 — A High-Low Model of Daily Stock Price Ranges

- URL : https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1336448
- Auteur : Bibliographie auteurs à compléter ; date : 2009 ; consultation : 2026-11-24
- Résumé : Notice de recherche : hauts/bas co-intégrés et VECM.
- Hypothèse : Tester dépendance jointe HOD/LOD au lieu de deux régressions isolées.
- Limites : SSRN a renvoyé 403 ; notice seulement, texte intégral non lu ; actions != futures Globex.
- Licence : Non vérifiée ; pas de copie
- Intérêt : Hypothèse jointe
- Expériences : VECM versus distributions normalisées
- Résultats : non testé sauf export S003 ; voir registre des expériences

## S012 — Equity Index futures overview and hours

- URL : https://www.cmegroup.com/markets/equities/sp-500-and-nasdaq-100-futures.html
- Auteur : CME Group ; date : non indiquée ; consultation : 2026-11-24
- Résumé : FAQ courante présente 17h–16h CT et pause quotidienne.
- Hypothèse : Utiliser documentation courante et exceptions produit.
- Limites : Ne remplace pas calendrier historique ; anciennes brochures divergent.
- Licence : Droits CME
- Intérêt : Horaires
- Expériences : Confronter chaque régime historique au calendrier produit
- Résultats : non testé sauf export S003 ; voir registre des expériences
# Complément mathématiques et calendriers — consultation 2026-11-25

- GJR, Glosten/Jagannathan/Runkle1993 :
  https://onlinelibrary.wiley.com/doi/epdf/10.1111/j.1540-6261.1993.tb05128.x
  Hypothèse de réaction asymétrique de variance ; QMLE pas garantie de couverture.
- Corsi2009, HAR :
  https://statmath.wu.ac.at/~hauser/LVs/FinEtricsQF/References/Corsi2009JFinEtrics_LMmodelRealizedVola.pdf
  Horizons1/5/22 ; adaptation HAR-RANGE explicitement distincte.
- Parkinson1980, publication originale hébergée CME :
  https://www.cmegroup.com/trading/fx/files/michael_parkinson.pdf
  Estimateur log(H/L) ; hypothèses de diffusion, gaps/jumps limitent sa portée.
- BLS, principe de diffusion du calendrier à l'avance :
  https://www.bls.gov/about-bls/dissemination.htm
- OMB, calendriers annuels préannoncés : sources exactes dans
  `configs/macro_schedules_v8.json`, années2018/2020/2023/2024, non révisées ici
  par dates finales. Documents officiels américains, extraction des seules dates.
- Fed, communiqués de calendriers préannoncés2019/2021/2022/2023/2024 :
  sources et dates de connaissance conservatrices dans la même configuration.
  Réunions d'urgence et révisions ultérieures non présumées prévisibles.
- SciPy, documentation levy_stable :
  https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.levy_stable.html
  Diagnostic de queue retenu dans v8 ; aucun MLE α-stable prétendu effectué.


2026-11-25 — OMB advance schedules2019/2021/2022 : sources primaires,
manifestes/hashs/QA et limites dans research/sources/OMB_ADVANCE_SCHEDULES_V16.md.
108dates candidates transcrites ; disponibilité publique non encore certifiée,
aucune utilisation prédictive.
