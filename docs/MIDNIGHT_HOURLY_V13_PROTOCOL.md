# EXP-20261125-023 — ordered six-hour prefix

Frozen before scores, 25 November 2026. Hypothesis: aggregate range/volatility
summaries lose the order of early Globex moves. Six explicitly ordered hourly
contexts may distinguish reversal, trend and volatility acceleration causally.

Each hour from cutoff-6h to cutoff has eight features: open-close return, range,
high/low/close distances to the known anchor, RV of within-hour open/close moves,
share of total observed six-hour volume, signed path efficiency. Price units
are divided by the existing past-only ATR. Twelve exact, unique closed five-minute
bars required per hour; otherwise that hour is missing, never filled with prices.
Bars must match the row's outright contract, bar_end<=hour_end and
available_at<=cutoff. No differences across contracts or roll gaps.

Compare two feature sets: base+market+external+hourly (compressed context), and
the full prior deviations context plus hourly (incremental contribution).
Two fixed estimators: original leaf_forest and smooth_scott from 022; unchanged
128 trees, depth6, leaf20, maxfeatures.8, monthly refits, train504, min60,
fallback nearest neighbors below180. Scott kernel, atoms and candidate grid
unchanged. Eight results: two estimators × two contexts × two caps.

W1=50 points total per zone; W2=50*anchor/27000. Single contiguous immutable
tick.25 zone per extreme. All1551 eligible 2019–2024 rows; missing forecasts
and23 unknown targets fail. Test final2025+ closed, no new raw source opened.
Use only the frozen pre-2025 cache; track hashes and preserve legacy features.

Tests before scores: cutoff poison including midnight-start candle, different
contract poison, missing/delayed/duplicate bars, expected hour order, exact formulas.
Independently recompute all new features and legacy lineage after construction.
Report all metrics and paired temporal block differences versus both original
013/009 and latest022 references. Validation repeatedly consulted; no independent
confirmation or production activation. Negative results retained.
