# Partial cross-asset source preparation — v25

25November2026, before price extraction or performance. Bounded inventory
of14named local files checked only timestamp columns and schemas. ES/YM/RTY
candidates have no pre2025 observations; these cannot enrich2019–2024.
CFD EURUSD.P/XAUUSD/GER40 have partial2023–2024 timestamps. They are broker
bid quotes, not exchange futures, aggressor flow, or certified macro signals.

Sources: D:/Projets/luxalgo/data_cfd/blackbull_{eurusd_p,xauusd,ger40}_m1.parquet.
Provenance inspected in research/edge6/extract.py and research/fetch_ctrader.py
of that project: cTrader backtesting cache, millisecond UTC timestamps,
M1 bid OHLC. Do not redistribute the data or proprietary sources. Inventory
hashes identify local snapshots; no historical receipt timestamp certification.
The spread field is EXCLUDED because its fallback profile uses all timestamps.
Volume is excluded, never treated as exchange trading volume.

Before extracting OHLC, select pre2025 timestamps only. Reject NAS100/NQ and
all other symbols. Read only open/high/low/close and the UTC timestamp index.
Create a separate ignored pre2025 cache, preserving originals. Do not decode
any NQ final-test prices. Hash input and output; verify selected timestamps
and row counts. No new data purchase, request or platform connection.

M1 open timestamp plus60s bar duration plus60s assumed delivery lag must be
<=publication. This is a conservative assumption, not receipt evidence.
Features for each approved symbol, last6hours relative to NQ publication:
open-to-last-close log return bps; last60minute counterpart; RV bps from
adjacent1minute closes only; log(high/low) bps; close position in range;
count/359 coverage; staleness minutes from assumed availability. At least20
rows and latest assumed receipt<=10minutes old for price-derived features.
Otherwise those price features stay unknown. No forward fill across closure,
no complete midnight bar, no eventual daily OHLC, no synthetic missing quotes.
Empty prefix returns all unknown. Missing features never remove evaluation dates.

Partial era coverage may proxy date/regime and provides no independent
confirmation. GER40 closes overnight; missingness is observable, not a holiday
calendar certification. No cross-product TR/ATR or synthetic futures splice.
Keep original NQ caps, sources and all1551sessions. A model experiment must
be separately frozen before scores, with matched control, paired intervals,
all-session metrics and availability cohorts. This source preparation alone
claims no coverage improvement. Final2025+closed, no production activation.
