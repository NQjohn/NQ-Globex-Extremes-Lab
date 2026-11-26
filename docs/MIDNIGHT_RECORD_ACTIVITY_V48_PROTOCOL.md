# EXP-20261126-056 — observed record activity and temporal concentration

26 November2026. Single hypothesis: the level and uneven distribution of
retained OHLCV1s records across the current prefix may add a regime descriptor
beyond price and total volume. Price paths and total volume can be identical
while the number and temporal concentration of retained records differ. This
does not identify a causal participation mechanism, liquidity, aggressor flow,
sentiment or future volatility; no gain or30percent result is assumed.

Source: existing hash-frozen pre2025 Databento5m cache. The aggregator's
printed_seconds=('ts_event','size') counts retained source OHLCV1s records, not
transactions and not certified distinct seconds. Feasibility manifest
printed_seconds_feasibility_20261126.json inspected only timestamps/contracts/
record counts: all873000source counts integers0..300,1545complete validation
prefixes, no duplicate/non-grid eligible bars. This metadata exercise used no
price, volume, target, fit or predictive score. It establishes extractability,
not predictive novelty. Native5s coverage and volume features may overlap;
these original features do not directly expose OHLCV1s record counts or their
interbar concentration, but no independent explanatory contribution is proven.

Builder checks the existing parent snapshot hash and source cache hash, then
every Parquet timestamp row-group maximum before decoding even counts. Missing
footer statistics or2025+ timestamps abort. Decode only timestamp, available_at,
contract and printed_seconds, never price/volume or original1s data. The pure
feature helper reads no targets, ATR, anchor, prices or volume. Input snapshots
are copied for legacy preservation; their labels never enter feature formulas.

For midnight, take exactly72expected5m bars over [cutoff−6hours,cutoff), same
outright contract as the snapshot. Require barend<=cut and available_at<=cut,
no duplicates/non-grid timestamps, and available_at exactly timestamp+5minutes.
Full ordered grid equality uses UTC integer nanoseconds, never metadata dtype
equality or a timestamp rounding tolerance. Numeric record counts are read only
after these fences and complete-grid checks. Counts must be finite integers
in0..300. No filling, clipping or later contract substitution; absent source
records are not zero trading. Globex_open explicitly has no current closed
prefix and all context values are missing. Original nominal5m bar-end
availability is inherited, no additional60second assumption or receipt
certification is introduced.

Four columns form record_activity:

| Column | Exact formula |
|---|---|
| record_activity_available | One for admissible full72count grid; zero otherwise |
| record_activity_coverage | Unique observed on-grid timestamps/72, including when values unavailable; None at globex_open |
| record_activity_level | sum(n)/(72*300) |
| record_activity_concentration | 72*sum(n*n)/sum(n)^2−1 |

Concentration is the population CV² between these fixed5m counts: zero for
uniform positive counts,71when all records occur in one bar. All-zero valid
counts give level0 and concentrationNone, with availability1. No alternate
window, tail share, count/volume ratio, transform, clipping or threshold is
tested. Own source_latest/available_at metadata records maximum retained visible
availability<=cut, even if source quality later fails; observed/expected slots
and reason are recorded. Preserve legacy feature_source_latest and every
existing field/value for all4130source rows. Historical snapshots use their own
publication fences. Source/calendar/receipt uncertainty remains inherited.

Four methods ×W1/W2, original022deviations plus four columns:

| Method | Context handling |
|---|---|
| activity_baseline | Remove four columns; exact022control |
| activity_blank | Four None columns |
| activity_quality | True availability/coverage; known level/concentration→0, retaining every None |
| activity_values | True level/concentration |

Main contrast values−quality preserves all quality and missingness. Blank minus
baseline measures dimension/RNG effects; quality minus blank combines coverage,
availability and missingness. W1 priority is declared before scores; all methods
and both caps must be reported on ALL1551sessions, never selecting an activity
subgroup. No native027additional context, curve/gap features, residual-stage
change or selector is added. Original Scott and leaf forest remain exact022:
monthly fits, last504closed training rows, min60, existing neighbor fallback
below180;128trees/depth6/leaf20/maxfeatures.8/seed271828. W1 total50points and
W2 total50*anchor/27000 per zone, ticks0.25, immutable contiguous zones unchanged.
Missing forecasts and23unknown targets fail; final2025+ closed, no production.
Repeated validation is exploratory; kernel masses are not calibrated success
probabilities. If negative, close this activity branch: no window/frequency/
threshold/ratio/source-stage ablations follow.

Two freezes: source code/tests/protocol before builder main; independent
dictionary reconstruction and legacy lineage, real cache/manifest/model hashes,
then feature/config freeze before any score. Builder is separate and not run
during code preparation. Synthetic tests cover formulas, identical total with
different concentration, scaling, zero totals, missing/duplicate/off-grid/delayed
and foreign-contract bars, future/target/price/volume poison, UTCns Arrow reader,
immutable augmentation, exact022parity, equal control missingness, input
invariance, source fences, monthly forest cache and caps/ticks. Parent runs
full suite and independent source/model/output verification before reporting;
shared forest/Scott replay must be disclosed.
