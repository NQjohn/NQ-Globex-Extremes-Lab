# Échecs et incidents

2026-11-24 : git init refusé dans sandbox sur .git, réussi par autorisation d'exécution.
git ls-remote : DNS bloqué dans sandbox ; réussi hors sandbox, dépôt distant vide.
Premier accès natif TradingView : fenêtre minimisée puis géométrie inutilisable ;
abandonné au profit du navigateur intégré, conformément à la préférence utilisateur.
Source code locator par texte non trouvé : contrôle title inspecté puis source lue par UI.
Export 5m initial : 317 lignes, sans volume/sorties d'indicateurs. Insuffisant pour backtest.
Ces incidents sont des erreurs d'accès ou qualité, pas des échecs prédictifs mesurés.

EXP-20261124-001 tentative 1 : arrêt avant tout score, pandas merge_asof refusait
datetime64[us, UTC] vs datetime64[ns, UTC]. Correction : normalisation ns explicite
des clés temporelles. Aucun résultat ni manifeste n'avait été créé.
