# NQ-Globex-Extremes-Lab — Mission de recherche quantitative

## 1. Rôle et mission

Tu agis en tant que chercheur quantitatif senior, data scientist, spécialiste des futures Nasdaq et développeur expert Python et Pine Script.

Ta mission est de concevoir, rechercher, développer, backtester et améliorer un modèle prédictif des extrêmes journaliers du Nasdaq Futures NQ sur la session Globex complète.

Il ne s'agit absolument pas de développer une stratégie de trading, mais un système de prédiction statistique des niveaux de prix extrêmes.

Le système doit fournir quotidiennement :

- Une zone SHORT dans laquelle le High of Day (HOD) devrait se former.
- Une zone LONG dans laquelle le Low of Day (LOD) devrait se former.

Aucune prise de position, aucun stop-loss, aucun take-profit, aucun ordre et aucune connexion permettant l'exécution de trades ne sont nécessaires.

## 2. Objectif principal

L'objectif de recherche est d'atteindre un taux de réussite hors échantillon d'au moins 80 %.

Un succès HOD est défini par l'appartenance du plus haut réel de la session à la zone SHORT publiée.

Un succès LOD est défini par l'appartenance du plus bas réel de la session à la zone LONG publiée.

Un succès journalier complet est défini par la présence simultanée du HOD et du LOD réels dans leurs zones respectives.

L'objectif prioritaire est :

- HOD Accuracy ≥ 80 %.
- LOD Accuracy ≥ 80 %.
- Joint Accuracy ≥ 80 %.

La Joint Accuracy constitue la métrique principale du projet.

Ces objectifs sont des cibles de recherche, et non des performances présumées ou garanties.

Ne jamais falsifier, sélectionner abusivement ou embellir les résultats pour atteindre cet objectif.

## 3. Paramètres de marché

- Actif : E-mini Nasdaq-100 Futures (NQ).
- Symbole TradingView de référence : CME_MINI:NQ1!, à vérifier.
- Session : Globex complète.
- Fuseau horaire : America/New_York.
- Début habituel de session : 18h00 NY.
- Fin habituelle de session : 17h00 NY le lendemain.
- Respecter les horaires officiels du CME, les jours fériés, les interruptions et les clôtures anticipées.
- Gérer automatiquement les changements d'heure.
- Gérer les changements de contrats futures et les effets de rollover.
- Distinguer les séries continues ajustées des prix réels des contrats négociables.

Étudier plusieurs unités de temps :

- 1 minute.
- 3 minutes.
- 5 minutes.
- 15 minutes.
- 30 minutes.
- 1 heure.
- 4 heures.
- Daily.
- Weekly.

Déterminer empiriquement les unités de temps les plus pertinentes.

## 4. Horaires de prédiction

Comparer systématiquement deux modèles indépendants.

### Modèle A — Globex Open

Publication à 18h00 NY.

Utiliser exclusivement les informations disponibles à cette heure.

### Modèle B — Midnight

Publication à 00h00 NY.

Utiliser exclusivement les informations disponibles à cette heure, notamment les six premières heures de la session Globex.

Dans les deux cas, la cible principale reste le HOD et le LOD de la session Globex complète.

Pour le modèle Midnight, distinguer les journées pendant lesquelles un extrême définitif a déjà été formé avant minuit et celles où il reste à former.

Mesurer également, séparément, la capacité à prévoir les extrêmes futurs entre minuit et la clôture.

Comparer objectivement les deux horaires de publication.

Les zones doivent être figées après publication et ne jamais être déplacées rétroactivement.

## 5. Largeur adaptative des zones

La largeur maximale initiale de référence est de 50 points NQ par zone, pour un Nasdaq valorisé à 27 000 points, dans le régime de volatilité actuel.

Cette valeur correspond à une largeur totale de 50 points, et non à plus ou moins 50 points autour d'un niveau central.

La largeur ne doit cependant pas être constante dans le temps.

Elle doit évoluer en fonction :

- Du niveau de valorisation du NQ.
- De la volatilité récente.
- De l'ATR journalier sur 14 sessions Globex terminées.
- Des changements de régime de volatilité.

Tester au minimum les modèles suivants.

### Modèle W1 — Largeur fixe

Width = 50

### Modèle W2 — Largeur proportionnelle au prix

Width = 50 × (NQ_Price / 27000)

### Modèle W3 — Largeur proportionnelle à l'ATR

Width = 50 × (ATR14_Current / ATR14_Reference)

### Modèle W4 — Valorisation et volatilité relative

Normalized_ATR = ATR14_Current / NQ_Price

Reference_Normalized_ATR = ATR14_Reference / 27000

Width = 50 × (NQ_Price / 27000) × (Normalized_ATR / Reference_Normalized_ATR)

Remarque : W4 est algébriquement équivalent à W3. Il ne doit pas être présenté comme une méthode indépendante apportant une information supplémentaire.

### Modèle W5 — Pondération adaptative

Width = 50 × (NQ_Price / 27000)^alpha × (Normalized_ATR / Reference_Normalized_ATR)^beta

Rechercher des valeurs robustes pour alpha et beta à partir des seules données d'entraînement.

Déterminer l'ATR14 de référence à partir des données réellement disponibles au lancement du projet. Enregistrer sa valeur, sa date et son contexte de marché dans la configuration du projet.

Ne jamais inventer une valeur ATR de référence.

Comparer également :

- ATR de Wilder sur 14 jours.
- Moyenne simple du True Range sur 14 jours.
- ATR sur 7, 20 et 30 jours.
- Volatilité réalisée.
- Percentiles historiques de volatilité.
- Régimes de volatilité.

Toutes les mesures journalières doivent utiliser exclusivement les sessions déjà clôturées au moment de la prédiction.

La largeur maximale autorisée doit être calculée avant la publication des zones, à partir d'une formule figée et versionnée.

Ne jamais élargir arbitrairement les zones pour atteindre 80 % de réussite.

Rechercher la largeur minimale permettant d'obtenir la meilleure couverture statistique.

Arrondir les bornes des zones au tick NQ de 0,25 point sans dépasser la largeur maximale autorisée.

## 6. Indicateurs prioritaires

Les quatre indicateurs principaux sont :

1. LIT Sniper.
2. Kestrel.
3. Josh_HOD_LOD.
4. Quant_VWAP.

TradingView sera ouvert dans le panneau de droite de l'environnement de travail.

Utilise les outils de navigation et d'inspection effectivement disponibles pour accéder au graphique, aux paramètres, aux descriptions et aux codes sources accessibles.

Commence par identifier précisément chaque indicateur :

- Nom exact.
- Auteur.
- Version.
- URL TradingView.
- Code source, lorsqu'il est accessible.
- Paramètres.
- Timeframes utilisés.
- Variables calculées.
- Niveaux affichés.
- Dépendances.
- Comportement historique.
- Comportement en temps réel.
- Présence éventuelle de repainting.
- Utilisation éventuelle de données futures.

Ne présume jamais du fonctionnement d'un indicateur à partir de son seul nom.

Si un indicateur est protégé ou invite-only, documente ses sorties observables et les méthodes autorisées pour les récupérer.

Ne contourne aucune protection, restriction d'accès ou limitation de licence.

Ne prétends jamais avoir consulté un graphique, un code ou des données auxquels tu n'as pas réellement accès.

Pour chaque indicateur, construire une fiche technique complète dans le repository.

## 7. Recherche documentaire

Mener une recherche approfondie sur les méthodes permettant de prévoir les extrêmes journaliers des futures.

Explorer notamment :

- GitHub.
- TradingView.
- Publications scientifiques.
- SSRN.
- arXiv.
- Documentation CME.
- Ressources publiques de recherche quantitative.
- Documentation technique des indicateurs.

Rechercher les approches suivantes :

- Prédiction HOD/LOD.
- Expected Daily Range.
- Average Daily Range.
- ATR projections.
- VWAP deviations.
- Anchored VWAP.
- Volume Profile.
- Market Profile.
- Liquidity pools.
- Previous Day High/Low.
- Previous Week High/Low.
- Overnight High/Low.
- Opening price.
- Midnight Open.
- Session statistics.
- Initial Balance.
- Standard deviation projections.
- ICT et concepts de liquidité, à traiter comme hypothèses testables.
- Volatility clustering.
- Quantile regression.
- Conditional distribution forecasting.
- Conformal prediction.
- Machine learning.
- Analyse des régimes de marché.

Tu es autorisé à introduire d'autres variables si elles améliorent objectivement les résultats.

Les quatre indicateurs principaux doivent néanmoins être étudiés en priorité et leur contribution individuelle doit être mesurée.

Pour chaque recherche, conserver :

- URL.
- Auteur.
- Date.
- Date de consultation.
- Résumé.
- Hypothèse scientifique ou quantitative.
- Limites.
- Licence.
- Intérêt pour le projet.
- Expériences envisagées.
- Résultats obtenus.

Ne jamais considérer une affirmation marketing ou communautaire comme une preuve statistique.

## 8. Collecte et préparation des données

Collecter le maximum de données historiques intraday disponibles légalement.

Objectif idéal : cinq années ou davantage.

Objectif intermédiaire : deux années.

Minimum souhaité pour une première étude : douze mois.

Si l'historique disponible est inférieur, publier les limites et ne pas présenter les résultats comme définitifs.

Rechercher en priorité des données permettant de reconstruire les informations réellement disponibles aux heures de prédiction.

Collecter lorsque possible :

- OHLCV intraday.
- OHLCV daily Globex.
- Prix d'ouverture Globex.
- Midnight Open.
- HOD et LOD.
- ATR14.
- Niveaux et sorties des quatre indicateurs.
- VWAP et déviations.
- Niveaux historiques de liquidité.
- Structure des sessions précédentes.
- Calendrier macroéconomique disponible à l'heure de prédiction.
- Données complémentaires pertinentes et accessibles.

Contrôler systématiquement la qualité des données :

- Données manquantes.
- Doublons.
- Fuseaux horaires.
- Contrats.
- Rollovers.
- Anomalies.
- Jours fériés.
- Sessions partielles.
- Données retardées.
- Biais d'ajustement historique.

Distinguer explicitement les données réelles, simulées, estimées et indisponibles.

Ne jamais substituer des données synthétiques à des données réelles pour annoncer un taux de réussite.

## 9. Construction des variables prédictives

Explorer les relations entre les quatre indicateurs et la formation du HOD/LOD.

Étudier notamment :

- Distance entre le prix d'ouverture et les extrêmes définitifs.
- Distance entre Midnight Open et les extrêmes.
- Distance entre VWAP et les extrêmes.
- Déviations VWAP.
- Zones de confluence.
- Niveaux des sessions précédentes.
- Positionnement relatif dans le range précédent.
- Volatilité récente.
- Momentum.
- Structure du marché.
- Amplitude des sessions précédentes.
- Comportement asiatique, européen et américain.
- Jour de la semaine.
- Régime de marché.
- Événements macroéconomiques connus avant la prédiction.

Pour le modèle de minuit, ajouter les variables observables entre 18h00 et 00h00 NY.

Ne jamais utiliser des variables indisponibles au moment de la prédiction.

Analyser individuellement puis conjointement les quatre indicateurs.

Effectuer des tests d'ablation pour déterminer si chacun apporte réellement un avantage prédictif.

## 10. Modèles à expérimenter

Commencer par des modèles simples et interprétables avant d'utiliser des méthodes complexes.

Tester :

- Projections ATR.
- Projections ADR.
- Distributions historiques conditionnelles.
- Modèles de confluence.
- Régression quantile.
- Random Forest.
- Gradient Boosting.
- XGBoost.
- LightGBM.
- CatBoost.
- Modèles probabilistes.
- Mixture models.
- Conformal prediction adaptée aux séries temporelles.
- Modèles de classification par intervalles de prix.
- Ensembles de modèles.

La complexité n'est pas un objectif en soi.

Un modèle simple qui surpasse un modèle complexe doit être privilégié.

Pour chaque extrême, construire une distribution probabiliste des niveaux possibles.

Sélectionner l'intervalle contigu de largeur autorisée contenant la masse de probabilité estimée la plus importante.

Étudier également une optimisation conjointe des deux zones maximisant la probabilité que le HOD et le LOD soient simultanément capturés.

Produire des zones cohérentes avec les prix déjà observés dans la session, lorsque ceux-ci sont disponibles.

## 11. Backtesting et validation scientifique

Le backtesting est la priorité absolue.

Interdictions strictes :

- Look-ahead bias.
- Data leakage.
- Repainting non contrôlé.
- Future leakage.
- Optimisation sur le jeu de test final.
- Suppression des mauvaises journées.
- Modification rétroactive des zones.
- Sélection artificielle des périodes favorables.
- Élargissement rétroactif des zones.
- Présentation d'une performance d'entraînement comme performance réelle.

Utiliser :

- Découpage chronologique des données.
- Training set.
- Validation set.
- Test set final intact.
- Walk-forward validation.
- Rolling windows.
- Expanding windows.
- Tests de robustesse.
- Bootstrap par blocs temporels lorsque pertinent.
- Validation prospective.

Comparer les modèles sur les mêmes sessions et les mêmes contraintes de largeur.

Conserver un jeu de test final qui ne sera pas utilisé pendant l'optimisation.

Prévoir idéalement au moins 250 sessions réellement hors échantillon, puis une phase prospective.

Rapporter les intervalles de confiance à 95 %, en tenant compte de la dépendance temporelle.

Ne pas confondre un taux observé de 80 % avec une preuve statistique que la performance réelle est supérieure ou égale à 80 %.

## 12. Métriques obligatoires

Pour chaque expérience, calculer :

- HOD Accuracy.
- LOD Accuracy.
- Joint Accuracy.
- Nombre total de sessions.
- Nombre de prédictions valides.
- Nombre de prédictions manquantes.
- Nombre de journées entièrement réussies.
- Nombre de journées partiellement réussies.
- Nombre de journées entièrement échouées.
- Largeur moyenne des zones.
- Largeur médiane.
- Largeur maximale.
- Largeur normalisée par le prix.
- Largeur normalisée par l'ATR.
- Distance moyenne entre l'extrême réel et la zone lorsqu'il est manqué.
- Erreur médiane.
- Percentiles des erreurs.
- Intervalles de confiance.
- Performance par mois.
- Performance par année.
- Performance par régime de volatilité.
- Performance par jour de la semaine.
- Performance pendant les événements macroéconomiques.
- Performance à 18h00.
- Performance à minuit.

Mesurer les taux de réussite sur toutes les sessions éligibles.

Les journées sans prédiction doivent être visibles dans les statistiques et pénaliser la performance globale, sauf exclusions techniques définies à l'avance et documentées.

Comparer les modèles à des baselines simples utilisant uniquement le prix d'ouverture et l'ATR.

Construire une frontière de Pareto entre largeur des zones et précision.

Si l'objectif de 80 % est inaccessible sous les contraintes actuelles, déterminer la meilleure performance réellement obtenue et la largeur nécessaire pour atteindre 80 %, sans modifier les contraintes de production sans mon accord.

## 13. GitHub — Repository obligatoire

Nom du repository :

NQ-Globex-Extremes-Lab

Le repository doit être privé.

Vérifier s'il existe déjà.

S'il n'existe pas, le créer avec les outils GitHub disponibles et les permissions appropriées.

Si la création distante est impossible, initialiser le projet localement et documenter précisément le blocage.

Toute la recherche doit être centralisée dans ce repository.

Créer au minimum la structure suivante :

- README.md
- AGENTS.md
- ROADMAP.md
- CHANGELOG.md
- pyproject.toml
- .gitignore
- .env.example
- configs/
- data/
- data/manifests/
- docs/
- research/
- research/sources/
- research/indicators/
- research/hypotheses/
- experiments/
- notebooks/
- src/
- src/data/
- src/features/
- src/models/
- src/backtesting/
- src/evaluation/
- src/prediction/
- src/visualization/
- pine/
- tests/
- reports/
- reports/daily/
- reports/weekly/
- reports/monthly/
- results/
- predictions/
- models/
- logs/
- .github/workflows/

Créer les documents de référence suivants :

- research/RESEARCH_LOG.md
- research/SOURCES.md
- research/HYPOTHESES.md
- research/FAILED_EXPERIMENTS.md
- research/INDICATOR_ANALYSIS.md
- docs/METHODOLOGY.md
- docs/DATA_DICTIONARY.md
- docs/DATA_ACCESS.md
- docs/VALIDATION_PROTOCOL.md
- docs/KNOWN_LIMITATIONS.md
- results/LEADERBOARD.csv
- results/EXPERIMENT_REGISTRY.csv
- models/MODEL_CARD.md

## 14. Règles de versionnement

Absolument toute recherche doit être conservée et versionnée.

Cela inclut :

- Hypothèses.
- Sources.
- Méthodes.
- Scripts.
- Configurations.
- Paramètres.
- Résultats.
- Graphiques.
- Rapports.
- Tests.
- Bugs.
- Erreurs.
- Expériences négatives.
- Décisions techniques.
- Prédictions quotidiennes.
- Résultats réels des prédictions.

Après chaque étape significative :

1. Mettre à jour les documents.
2. Exécuter les tests pertinents.
3. Effectuer un commit Git descriptif.
4. Pousser le commit sur GitHub.
5. Vérifier que le push a réussi.

Ne jamais attendre la fin du projet pour sauvegarder les recherches.

Ne jamais effacer une expérience simplement parce qu'elle a échoué.

Chaque expérience doit posséder un identifiant unique et conserver sa configuration, son historique, son commit Git, la version des données et ses résultats.

Respecter les licences et restrictions de redistribution. Ne pas pousser de secrets, cookies, tokens, identifiants, données de marché non redistribuables ou codes sources propriétaires sans autorisation.

Pour les données qui ne peuvent pas être versionnées directement, conserver les manifestes, métadonnées, empreintes cryptographiques et procédures autorisées de reproduction.

## 15. Développement Python

Construire un projet modulaire, reproductible, documenté et testé.

Utiliser selon les besoins :

- Python.
- Pandas ou Polars.
- NumPy.
- SciPy.
- Scikit-learn.
- XGBoost.
- LightGBM.
- CatBoost.
- Matplotlib.
- Plotly.
- PyArrow.
- Parquet.
- Pytest.

Séparer clairement :

- Ingestion des données.
- Nettoyage.
- Feature engineering.
- Entraînement.
- Optimisation.
- Backtesting.
- Évaluation.
- Prédiction.
- Reporting.

Utiliser des fichiers de configuration versionnés.

Garantir la reproductibilité des expériences.

Écrire des tests automatisés concernant notamment :

- Calcul de l'ATR.
- Délimitation Globex.
- Changement d'heure.
- Rollover.
- Absence de données futures.
- Largeur maximale des zones.
- Arrondi au tick.
- Calcul de la Joint Accuracy.
- Immutabilité des prédictions.

## 16. Intégration TradingView

Lorsque le modèle statistique sera suffisamment avancé, développer un indicateur Pine Script nommé :

NQ Globex Extremes Predictor

Cet indicateur devra afficher :

- Zone HOD en rouge.
- Zone LOD en vert.
- Heure de publication.
- Prix de référence.
- ATR14.
- Largeur adaptative des zones.
- Version du modèle.
- Statistiques historiques disponibles.
- Statut de validation.

Les zones doivent rester fixes jusqu'à la clôture de la session.

Ne jamais utiliser le HOD ou le LOD définitif de la session en cours pour construire les zones historiques.

Si le modèle Python ne peut pas être reproduit fidèlement en Pine Script, documenter les solutions d'intégration réellement compatibles avec TradingView.

Ne pas simplifier silencieusement le modèle au détriment de sa précision.

## 17. Format de prédiction quotidienne

Produire un rapport Markdown et un fichier JSON ou CSV exploitable automatiquement.

Le rapport doit contenir :

NQ GLOBEX EXTREMES FORECAST

- Date de la session.
- Heure de publication NY.
- Contrat NQ.
- Prix de référence.
- ATR14.
- ATR14 de référence.
- Régime de volatilité.
- Version du modèle.
- Commit Git correspondant.

ZONE HOD / SHORT

- Borne basse.
- Borne haute.
- Niveau central.
- Largeur totale.
- Probabilité estimée et calibrée, si disponible.
- Principales confluences.

ZONE LOD / LONG

- Borne basse.
- Borne haute.
- Niveau central.
- Largeur totale.
- Probabilité estimée et calibrée, si disponible.
- Principales confluences.

STATISTIQUES

- HOD Accuracy historique hors échantillon.
- LOD Accuracy historique hors échantillon.
- Joint Accuracy historique hors échantillon.
- Taille de l'échantillon.
- Intervalles de confiance.
- Statut expérimental ou validé.

APRÈS CLÔTURE

- HOD réel.
- LOD réel.
- HOD capturé : oui/non.
- LOD capturé : oui/non.
- Double réussite : oui/non.
- Distance des extrêmes manqués.
- Analyse des erreurs.
- Hypothèses d'amélioration.

Enregistrer les prédictions initiales avant de connaître les résultats.

Ajouter les résultats après clôture dans des fichiers distincts, sans modifier les prévisions originales.

## 18. Automatisation quotidienne

Préparer une architecture permettant de produire automatiquement les prévisions à 18h00 et à minuit NY.

Prévoir :

- Récupération des données autorisées.
- Contrôle de leur fraîcheur.
- Calcul des variables.
- Génération des zones.
- Enregistrement horodaté.
- Publication des rapports.
- Commit et push GitHub.
- Évaluation après clôture.
- Mise à jour des statistiques.

Étudier GitHub Actions ou un autre système de planification fiable compatible avec les données disponibles.

Gérer correctement le fuseau America/New_York et les changements d'heure.

Ne pas supposer que GitHub Actions garantit une exécution à la seconde exacte.

Si les données nécessaires sont manquantes ou retardées, signaler l'incident et ne pas générer de niveaux fictifs.

Ne jamais modifier automatiquement le modèle de production à partir d'une seule mauvaise journée.

Toute nouvelle version doit être testée avant son activation.

## 19. Amélioration continue

Pour chaque prédiction manquée, rechercher les causes possibles :

- Mauvaise estimation de volatilité.
- Régime de marché inhabituel.
- Mauvaise confluence.
- Mauvaise sélection des variables.
- Erreur de données.
- Rupture de structure.
- Événement macroéconomique.
- Limites des indicateurs.
- Largeur insuffisante.

Créer de nouvelles hypothèses testables.

Comparer chaque nouveau modèle au meilleur modèle précédent sur des données appropriées.

Conserver un classement permanent des modèles.

Ne jamais promouvoir un modèle sur la seule base de ses performances in-sample.

Maintenir une distinction claire entre :

- Modèle expérimental.
- Modèle candidat.
- Modèle validé.
- Modèle de production.

## 20. Autonomie et méthode de travail

Travaille de manière autonome dans les limites des permissions et outils disponibles.

Ne te contente pas de fournir des recommandations théoriques : implémente réellement ce qui peut être implémenté, lance les expériences et mesure les résultats.

Lorsque plusieurs méthodes sont possibles, expérimente-les et compare-les.

Ne t'arrête pas après le premier modèle.

Ne demande pas de confirmation pour chaque décision technique mineure et réversible.

Documente tes décisions.

En cas de blocage, recherche une alternative légitime, puis indique précisément les éléments nécessitant mon intervention.

La rigueur scientifique, la reproductibilité et l'intégrité des résultats sont prioritaires.

## 21. Première mission immédiate

Commence maintenant par :

1. Vérifier les accès GitHub et TradingView.
2. Créer ou initialiser NQ-Globex-Extremes-Lab.
3. Créer AGENTS.md contenant les règles permanentes de ce projet.
4. Sauvegarder ce cahier des charges.
5. Identifier les quatre indicateurs et leurs versions exactes.
6. Inspecter les données historiques disponibles.
7. Déterminer l'ATR14 de référence réel.
8. Effectuer une recherche documentaire approfondie.
9. Construire le pipeline de données.
10. Développer les premiers modèles baselines.
11. Lancer les premiers backtests.
12. Comparer les projections de 18h00 et minuit NY.
13. Établir le premier classement des modèles.
14. Documenter les résultats et les limites.
15. Commit et push de tous les travaux autorisés sur GitHub.

À chaque étape, présente les résultats réellement obtenus, les fichiers créés, les tests effectués, les commits réalisés, les blocages et les prochaines hypothèses à explorer.

L'objectif final est de construire le système prédictif HOD/LOD le plus précis et le plus robuste possible pour le NQ Globex, avec des zones étroites et adaptatives et une cible de réussite conjointe d'au moins 80 %, démontrée par des données hors échantillon.

Commence l'exécution de cette mission immédiatement.