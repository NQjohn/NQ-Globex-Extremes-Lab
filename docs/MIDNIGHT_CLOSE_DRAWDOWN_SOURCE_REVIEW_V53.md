# Full-prefix close-path drawdown/drawup — v53 source review

26 November 2026. Review only, for root consideration after the reported negative 059 audit and while 058 is still running. This document does not preempt 058 completion or authorize a new experiment. No source-price cache was decoded, no actual DD/DU values or availability counts were computed, no feature/model/config implementation was created, and no fit or score was run. The 30% joint coverage objective remains unachieved; no gain is assumed here.

## Finding: a distinct explicit summary, with substantial related information

Repository code, feature-group inventories and study protocols do not expose or test the exact pair of **full 18:00–00:00 five-minute close ordered maximum drawdown and drawup**. Searches covered drawdown/drawup/pullback/retracement/swing names and cumulative extrema operations, followed by direct formula/API review. The conclusion is bounded to the inspected repository: it is not a proof that all related information is absent, that a model cannot approximate these functions, or that the representation adds independent information.

The only named drawdown references found outside this proposal concerned the Nahom reaction study's inability to identify exact trade drawdown from OHLC bars. Those references do not supply a prefix close-path DD/DU predictor. This proposal is a statistical input summary, not trade drawdown, adverse/favorable excursion of an entry, a reaction label or an execution system.

| Existing representation or study | What is actually retained or used | Relation to the proposed pair |
|---|---|---|
| v8 market/context groups | Fixed 60/240/360-minute returns; observed high/low range and final position; prior range/body | Endpoint/range context is related, but the exact all-pairs ordered close excursion is not an explicit column. |
| v7 path context retained by022/v8 | High/low first and last touch ages, update counts, close-change RV/up/down RV, efficiency, skew, occupancy, last-hour return/RV | Rich overlap, including some order information. No running-close peak/trough DD/DU calculation appears in the helper or group. |
| v8 deviations | The largest absolute **fixed 60-minute** close-to-close move (`leg_sigma`) and projections from its endpoint | Related extremal-move feature, but fixed twelve-bar separation and absolute-move selection differ from all ordered pairs with arbitrary separation across the full prefix. |
| EXP023 hourly prefixes | Six hours, eight summaries per hour: endpoints, high/low/range, RV, volume share, efficiency | Interior five-minute closes and their complete order within each hour are not retained. No exact full-prefix DD/DU field is added. |
| EXP027/028 native texture | One/six-hour 5-second return correlation, reversal frequency, efficiency, RV/bipower, volume/occupancy and other summaries | Strongly related texture, from a different source resolution and an explicit 60-second nominal delay; no ordered maximum close excursion. Related inputs can already capture some of the proposed signal. |
| EXP040 aligned/DTW analogues | Six ordered hourly observations, four channels: close_z/range/RV/volume share | Approximate hourly trajectory similarity is already tested. It does not receive the raw 72 five-minute closes, and an hourly-close drawdown would omit within-hour close reversals. |
| EXP044–047 CNN/geometry variants | Temporal filters on the same 6×4 hourly summaries, with later physical-context additions | These do not restore the missing within-hour close sequence. No universal rejection of all ordered-path summaries follows from their results. |
| EXP029 Powell geometry | FVG/OB descriptors and later **already closed input** high/low traversal of candidate zones | Uses suffix cumulative highs/lows for zone status, not full-prefix close-only maximum excursion. No future-to-publication leakage is implied by those internal suffix names. |
| EXP042 and EXP057 future transport/transitions | Closed historical future excursion targets or simulated future block dynamics;057 current initialization is the 23:00–00:00aggregate signed body/range | Different stage and representation. This review does not reopen057's closed Markov/state/K/seed/path-budget branch. |
| EXP050 prior RV phase / EXP059 prior extrema clock | Previous completed session's variance allocation or first extrema-bar ranks | Different lag and statistic. Neither supplies current full-prefix close DD/DU. The reported negative 059 result does not settle this different current-prefix summary. |

Sources inspected: `src/features/extension_context.py`, `src/features/market_math.py`, `src/features/hourly_prefix_v13.py`, `src/features/native_texture_v18.py`, `src/features/powell_geometry_v20.py`, `src/models/sequence_analogue_v32.py`, `src/models/temporal_coverage_v36.py`, `src/models/path_transition_v49.py`; their feature-group JSON inventories; `scripts/build_indicator_features.py`, `scripts/build_market_math_v8.py`; and the corresponding 023/027/029/040/044/045/050/057/059 protocols. Legacy snapshot/closed-ATR timing was checked in `src/data/audited_dataset.py`. No cached price row was needed for this review.

## Exact proposed statistic and its limits

At NY midnight let c0, …, c71 be the closes of the 72 completed five-minute bars whose **start times** are 18:00, 18:05, …, 23:55. In particular, c0 is the first bar's close at 18:05; the session opening price is **not** prepended as a 73rd observation. The last bar closes at the publication boundary. The bar starting 00:00 is future and is not included, even if its data exist in a retrospective file.

For i≤j over these closes, define:

    DD = max(close_i − close_j)
    DU = max(close_j − close_i)

Including i=j makes both statistics nonnegative. This preserves observable close order and does not invent the order of a bar's high and low. It ignores intrabar excursions and can understate finer-resolution path excursions; no tick-path or trade-performance interpretation follows. There is no interpolation, entry/exit, stop, take-profit or order placement.

DD and DU are **not independent new information dimensions**: `max(DD, DU)` equals `max(closes) − min(closes)`. At least one direction spans the full close range, depending on ordering; the other summarizes the largest opposite-direction move. Existing observed OHLC range, close position and extrema timing are strongly related. The claim is only that this explicit low-dimensional summary might be easier for the unchanged forecaster to use, not that it supplies new observations or is mathematically independent of existing features.

Proposed feature group, exactly three columns, names subject to root approval before any implementation:

    close_path_available
    close_path_max_drawdown_atr = DD / original_publication_ATR
    close_path_max_drawup_atr   = DU / original_publication_ATR

The ATR is the existing snapshot's finite positive closed-session ATR/proxy, with its original policy and limitations. No new ATR, reference volatility, current daily range or revised history is calculated. Units are nonnegative raw ATR multiples, not percentages/log returns, with no winsorization, threshold, clipping, cap or quantile transform. Flat paths legitimately yield `[1,0,0]`; a monotone path legitimately has one zero excursion. Missing context yields `[0,None,None]`, never fabricated zero excursions.

## Source feasibility and admission to freeze later

The existing pre2025 five-minute source schema already contains timestamps, nominal availability, outright contract and close; this is structural feasibility, not a new validation of actual completeness. A future builder would need only the allowlist `timestamp`, `available_at`, `contract`, `close`. There is no reason to decode high/low or volume for a close-only statistic.

Before any real numerical decode, root must approve a detailed Phase A protocol and freeze source/helper/builder/tests and planned predictor settings. The builder must bind the exact original v8/parent/source/calendar hashes and prove the entire Parquet source's pre2025time scope from footer metadata before decoding close values. This review itself does not run a footer/source scan or generate new hashes. Raw licensed bars remain private; no new download or TradingView access is needed.

At each eligible midnight use only the current snapshot's already selected outright contract and actual product-calendar session. Require the calendar's complete 18:00–00:00active grid to equal exactly 72 unique five-minute starts; preserve its certification flags rather than promoting them. A future unsupported/closed/partial prefix is missing, not compressed into 72 observations or replaced with bars from an older session. Historical 16:15–16:30pauses are outside this proposed prefix, but the product calendar must still be checked rather than assumed from weekdays. NY-aware/DST conversion and exact UTC-nanosecond grid comparison must be explicit.

Filter timestamp to the prefix, contract to the selected outright and `available_at <= cutoff` **before** numerical close inspection. Require nominal availability equal to each bar start plus five minutes, all 72 bars present, no duplicate or unexpected in-prefix starts, and finite strictly positive closes. The last accepted 23:55 bar must close at the cutoff. No forward fill, delayed-bar substitution, cross-contract difference, current 00:00 bar, or query-time use of completed-session HOD/LOD/future completeness is allowed. Snapshot-anchor parity, when known, should be independently checked as lineage integrity, not used to fabricate a missing close.

Do not gate the new context on current full-session `training_valid`, realized state, final HOD/LOD or future target quality. Preserve the original current validity/labels and forecast admission. An unknown current target can coexist with a fully observed prefix. Source availability/count/reason are causal metadata and quality-control inputs, not retrospective bad-day exclusions. Nominal bar-end availability remains an inherited assumption, not a certified historical delivery receipt. Finite/positive ATR and normalized-value arithmetic checks must be fixed before generation; numerical failure yields documented missing context without post-score clipping or retuning.

Actual source counts, available contexts, feature hashes and source-quality overlaps are **unknown in this review**. Existing calendar/holiday certification, source adjustment/contract selection, ATR proxy and receipt limits remain. The same exact current contract throughout the prefix prevents raw-roll-gap excursion calculations; this does not certify every vendor adjustment or historic timestamp.

## Falsifiable matched test, if root approves a later protocol

One bounded question: does adding this full-prefix close-excursion pair improve ALL-session joint HOD/LOD coverage under the unchanged 022 Scott/deviations model, beyond matched dimensionality and availability effects?

The proposed plan is baseline/blank/quality/values ×W1/W2, eight evaluations. Baseline removes the new group and must reproduce original 022 exactly. Blank retains the dimensions but masks all three fields to None. Quality retains the true availability flag and the exact missingness of both values, replacing each known excursion with zero. Values retains the actual three fields. Primary values-minus-quality isolates the pair's numeric content with equal dimensions/missingness; quality-minus-blank and blank-minus-baseline diagnose availability and feature-dimension/forest effects. A values-versus-baseline difference alone is not an attribution test.

No model change is proposed: original 128 trees/depth 6/leaf 20/maxfeatures 0.8/seed 271828, monthly refits, last 504 closed valid training rows, min 60 and existing neighbor fallback, original Scott bandwidth/placement and original targets. All 1,551 eligible 2019–2024 sessions remain the denominator; missing predictions and 23 unknown targets remain failures. Keep immutable total widths W1=50 points and W2=50×anchor/27000, 0.25 ticks, one contiguous zone per extreme. Final NQ 2025+ remains closed; no production activation.

Before any scores, independently reconstruct all original fields and new values, source timing/contracts/grids, known zeros versus missing values, and exact 022 control. Synthetic checks should include ordered versus reversed close paths, flat/monotone/tied paths, the `max(DD,DU)=close_range` identity, direct quadratic all-pairs versus a linear running-extrema calculation, future/current-target/foreign-contract poison, last 23:55 versus forbidden 00:00 bars, missing/duplicate/delayed/off-grid bars, ATR arithmetic, own provenance and legacy preservation. Source generation then needs its own independent hash/count audit and second freeze before fitting.

After the bounded experiment, report both caps, all fixed methods, all-session metrics and paired temporal intervals, with selection/repeated-validation limits. If negative, close this summary branch. There will be no alternative prefix length, rolling window, lag, earlier cutoff, high/low-based surrogate, intrabar ordering rule, source resolution, clock variant, feature ratio/imbalance, target stage, kernel or width grid selected from its results. Any positive finding is still exploratory and would need independent/prospective validation, not immediate activation.

## Review decision

No exact duplicate test was identified, so there is no demonstrated duplicate that automatically closes the proposal. It is a defensible **candidate representation** for root review, with limited novelty and plausible redundancy. Its feasibility is conditional on the future frozen source admission and independent reconstruction; it is not evidence that the pair predicts extremes or can reach 30%. No implementation, experiment identifier, price decode, new feature cache or fit/score is authorized by this review.
