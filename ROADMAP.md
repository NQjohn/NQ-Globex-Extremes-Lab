# Feuille de route

- [x] Accès GitHub : dépôt privé existant NQjohn/NQ-Globex-Extremes-Lab.
- [x] Inspection TradingView via navigateur intégré ; exports officiels 5m et 1h.
- [x] Scaffold, pipeline strict, ATR, caps, baselines, métriques, tests.
- [ ] Audit complet calendrier CME historique, interruptions, jours fériés et données manquantes.
- [ ] Identités originales/version des quatre indicateurs ; ne pas assimiler les reconstructions.
- [ ] ATR de référence final validé sur calendrier audité.
- [ ] Backtests exploratoires sur historique réel local, puis validation stricte indépendante.
- [ ] Quantiles, distributions conjointes, ablations des quatre indicateurs, confluence.
- [ ] RF/boosting/ensembles uniquement si baselines insuffisantes ; sélection train/validation.
- [ ] Pareto largeur/couverture, régimes, événements macro point-in-time, bootstrap apparié.
- [ ] Test final après gel ; >=250 sessions puis validation prospective.
- [ ] Pine fidèle après validation ; ordonnanceur NY avec contrôle de fraîcheur.
