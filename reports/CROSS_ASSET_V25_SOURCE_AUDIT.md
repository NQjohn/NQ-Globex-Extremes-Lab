# Cross-asset source audit — v25

25November2026. Timestamp/schema audit only; zero price columns decoded,
zero NQ final-test observations accessed.14named files inventoried, bounded
local search, not a proof of absence of other historical data.

| Candidate | Pre2025 timestamps | Earliest timestamp | Decision |
|---|---:|---|---|
| ES local CSV/Parquet, five files | 0 | 2025-05-14 or later | No2019–2024 feature source |
| YM local CSV, two files | 0 | 2025-05-14 or later | No2019–2024 feature source |
| RTY local CSV, two files | 0 | 2025-05-14 or later | No2019–2024 feature source |
| EURUSD Pepperstone CSV, two files | 0 | 2026-07-13 | No2019–2024 feature source |
| EURUSD.P BlackBull M1 | 500382 | 2023-08-08 | Partial-period candidate |
| XAUUSD BlackBull M1 | 492533 | 2023-08-09 | Partial-period candidate |
| GER40 BlackBull M1 | 357655 | 2023-04-24 | Partial-period candidate |

Source schema and file hashes: data/manifests/cross_asset_inventory_v25.json.
The source extractor describes broker M1 bid bars from cTrader's backtesting
cache with UTC timestamps. Receipt vintages and source licensing are not
certified by this inspection. No data or source redistribution authorized.
CFDs are not substitutes for exchange futures or exchange flow.

The extractor fills missing spreads with a time-of-day median over its full
history. Spread therefore cannot be a causal feature here; exclude it and
volume entirely. Only approved pre2025 OHLC may later be extracted under
docs/CROSS_ASSET_V25_SOURCE_PROTOCOL.md. A separate source cache and an
experiment freeze are still required before model evaluation.

Synthetic helper tests verify publication minus duration/delivery fences,
future-price poisoning, exclusion of spread/volume, unknown/stale prefixes,
and final-reserve/wrong-symbol rejection. These are correctness tests, not
empirical forecasting results. No new joint coverage is reported by this audit.
Full test suite:198passed, including2new cross-asset helper tests.
Current references remain18.7621%W1 and5.9317%W2;30%not achieved.

Subsequent preparation, before033 scores: separate pre2025 OHLC caches were
extracted for the three approved assets,1,350,570rows. Full reconstruction
verified4130feature rows with all legacy fields preserved. Usable eligible
midnight price contexts:351EURUSD,358gold,1GER40. GER40 is excluded from033
model context before performance evaluation. Source caches remain ignored;
only manifests and aggregate diagnostics are versioned.200tests pass.
