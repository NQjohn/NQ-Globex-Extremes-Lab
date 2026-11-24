# NQ-Globex-Extremes-Lab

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
