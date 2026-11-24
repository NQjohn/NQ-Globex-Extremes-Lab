# NQ-Globex-Extremes-Lab

Dernière relance : EXP-20261124-002, validation 2019–2024 sur données Databento locales.
Sur 1 551 séances, 1 474 prévisions à 18h et 1 473 à minuit ; meilleures couvertures
conjointes exploratoires W1 : 8,38 % et 10,06 %. Test final >=2025 non décodé et non évalué.
Voir [le rapport détaillé](reports/CALENDAR_ROLLOVERS_BACKTEST_V2.md) et
[l'audit du calendrier et des rollovers](docs/CALENDAR_ROLLOVER_AUDIT_V2.md).
Les jours fériés historiques restent partiellement certifiés ; 18 cibles sont incertaines.
Installer les dépendances de recherche avec `rtk proxy python -m pip install -e ".[dev,research]"`.

Recherche de zones HOD/LOD fixes à 18h et minuit New York. Aucun ordre de trading.
Cible : couverture **conjointe** hors échantillon >=80%, sous contrainte de largeur totale.
Statut : expérimental. Aucun modèle de production, aucune performance garantie.

## Exécuter

```powershell
rtk proxy python -m pytest -q
rtk proxy python -m src.cli audit --bars data/raw/bars.csv --calendar data/raw/calendar.csv --minutes 5 --as-of 2026-11-24T20:00:00Z --output results/audit_unique.json
rtk proxy python -m src.cli backtest --bars data/raw/bars.csv --calendar data/raw/calendar.csv --minutes 5 --as-of 2026-11-24T20:00:00Z --evaluation-start 2019-01-01 --final-test-start 2025-01-01 --output results/run_unique.json
```

Installer avec `rtk proxy python -m pip install -e ".[dev]"` si nécessaire.
Le calendrier doit contenir des segments CME vérifiés : aucun calendrier de semaine générique
n'est accepté dans le pipeline strict. Les données privées restent locales.
Voir docs/METHODOLOGY.md, docs/DATA_ACCESS.md, docs/VALIDATION_PROTOCOL.md,
reports/INITIAL_STATUS.md et le cahier des charges docs/MISSION_ORIGINAL.md.
