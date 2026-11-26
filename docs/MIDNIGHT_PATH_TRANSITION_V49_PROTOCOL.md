# EXP-20261126-057 — conditional future path transitions

26 November2026. Preimplementation protocol; no model fit or predictive score
has been calculated. Single hypothesis: future hourly price dynamics depend on
the previous block's signed body and range. A sequential empirical transition
model may differ from transporting a static historical extreme pair. The
contrast is conditional transitions versus independent transitions from the
SAME closed library. It adds no market data, current-label information, width
or publication. No30percent gain or independent confirmation is presumed.

Brownian v8 uses Gaussian increments with a global scale/path mixture;032changes
scale;042transports whole future excursion pairs. Neither updates conditional
scenario selection from an evolving simulated intraday state.040andCNNs use
prefix order to predict a final distribution. This experiment instead assembles
future blocks sequentially, potentially from different historical sessions.
Selecting one historical session for an entire path would reduce to a042-like
transport and is not the specified method.

## Frozen source and block definitions

Use original v8 snapshots, existing hash-fenced pre2025 all-contract5m cache,
and unchanged NQ calendar. No2025+bar is decoded. Builder checks source hashes
and every Parquet row-group timestamp maximum before decoding prices. Nominal
bar-end availability is inherited; no new60second delay or certified receipt
claim. No settlement, execution, order-flow or adjusted-roll interpretation.

Initial block is NY23:00→00:00: twelve exact closed5m bars available by query
cutoff. Its C=(last_close−first_open)/ATRq, U=(max_high−first_open)/ATRq,
D=(first_open−min_low)/ATRq. Last close must equal current anchor exactly;
high/low must lie within the existing observed prefix. No22:55price is needed.
This initial block is the only price path queried for the current session.

Future blocks start at00 and end at the frozen calendar end. Split at each
NY hour and at every calendar segment boundary; never merge15/30/45/60minute
blocks or bridge an internal pause with an interpolated path. Signature is
(NY start hour/minute, duration in minutes, calendar gap since previous block).
Index each transition by the EXACT pair previous_signature→current_signature.
The initial signature is initial_23:00_60m_gap0m. For example, an old16:15–16:30
pause creates16:00_15m_gap0m then16:30_30m_gap15m. The current template is
derived solely from known calendar/cutoff/end, not future observed completeness.

For a CLOSED donor session i, each future block stores the joint fourtuple:

```
G = (first_open_block - previous_block_last_close) / ATR_i
C = (last_close_block - first_open_block) / ATR_i
U = (max_high_block - first_open_block) / ATR_i
D = (first_open_block - min_low_block) / ATR_i
```

All four values stay paired, and ATR_i is the donor's own value known at00.
Require finite values, U,D>=0 and −D<=C<=U. Each block's prices must be finite
positive and its exact5m grid unique, same outright contract and available no
later than that block end. Compare UTC integer nanoseconds with no rounding or
tolerance; timestamp/contract filters precede numerical price access. Full
calendar signature order and initial-anchor/prefix identities must hold. G
represents an observed same-contract microgap or reopening gap, never raw-roll
TrueRange. It displaces the simulated next open explicitly; no price is invented
during an exchange closure. The next state is [C,U+D], excluding G.

## Monthly closed support and sampling

At the first valid forecast of each month, select the last504 SOURCE sessions
whose end<=fit_cutoff BEFORE quality inspection. Then require original v8
training_valid, finite positive publication ATR, valid initial and ALL future
blocks. Do not backfill rejected source dates with older acceptable sessions.
This differs from baseline022's last504valid training rows and is disclosed.
Every signature donor count means distinct sessions, never independent block
observations. Cache source dates, quality rejections, complete donor dates and
signature maps for that monthly fit; never silently slide support within month.
The metadata-only feasibility's first-calendar-midnight schedule was indicative;
actual fitting starts at the first valid runtime forecast like baseline.

For every transition signature needed by the current calendar, at least60
distinct closed donor sessions are required. Both new methods have exactly the
same support and use512equally weighted paths. Independent sampling chooses
uniformly among all N donors for that transition. Conditional sampling uses
Squared Euclidean distance d2=delta0**2+delta1**2 on previous [C,U+D]. No square
root is taken: cutoff and exact ties operate on d2, avoiding sqrt-induced
floating equalities. Scale each coordinate by donor IQR
(quantile.75−quantile.25), retaining spread if >1e−6 else1, exactly as040.
No scaler is fitted on query state, current future, or generated paths.
K_nominal=max(60,ceil(N/4)); this rule and the IQR scale are inspired by040,
without an optimality claim or K search. Tie handling deliberately differs from
040's exactK chronological tie break: require ALL computed distances finite,
otherwise whole-publication numerical fallback. Let d2_K be the K_nominal-th
smallest squared distance; retain EVERY donor with d2<=d2_K, exactly, with no epsilon.
Then K_actual>=K_nominal, and all retained donors have uniform mass1/K_actual.
Canonicalize retained IDs chronologically before inverseCDF sampling. Identical
states yield K_actual=N and bitwise identical paths/rendering to independent
sampling, avoiding a spurious chronological preference without covariate signal.
Record nominal/actual counts and boundary ties, not just nominal K.
Use vectorized512×N distance/mask computations and partition for the threshold
(equivalent to sorting for that value). Diagnostics aggregate per-transition
actual counts/ties as min/max/mean/histograms plus SHA of selected donor IDs and
the512scenarios; do not publish thousands of raw draws per publication.

Uniform tensor is recreated purely as
`np.random.RandomState(271828).random_sample((512,18))`.
Columns are chronological FUTURE block positions; initial is not a random slot.
Same tensor across publications, methods, caps and call orders. No mutable RNG,
multistart, redraw, alternate seed or path-budget comparison. More than18future
blocks is unsupported and causes whole-publication fallback, not truncation.
Choose index floor(u*N) or floor(u*K_actual) in canonical donor order.

For each selected G,C,U,D at query ATR a:

```
new_open  = previous_simulated_close + a*G
block_high = new_open + a*U
block_low  = new_open - a*D
new_close = new_open + a*C
next_state = [C, U+D]
```

Track cumulative high/low including the current observed prefix and initial
close. Final extensions are nonnegative differences beyond current observed
barriers, divided by a. The512paired scenarios have uniform weights. Compute
their four-state masses, Scott bandwidth/effective support and candidate grids
using original Scott rules, not an inherited source bandwidth. Kernel mass is
not a calibrated probability. Generated paths are model predictions, never
additional observed sessions or market data.

## Controls, fallback and numerical integrity

Six evaluations: path_baseline, path_independent and path_markov ×W1/W2, using
fixed_path_context with original022groups. self.baseline is an intact
SmoothRectangle(original022columns,'scott'). Call baseline.forecast for EVERY
valid publication/cap before new prediction, maintaining original monthly fit
cadence and exact fallback. A separate self.renderer uses a FixedPayload.samples
adapter; never overwrite baseline.model, y, w, prob, meta or key. Reusing path
scenarios across caps cannot alter RNG or monthly source support.

Whole-publication fallback copies genuine baseline output when current initial
is unavailable/invalid, any required transition support has fewer60donors,
calendar/template unsupported, or a simulated path is nonfinite/incoherent.
This includes nonpositive simulated prices, violated OHLC bounds, nonfinite
square/second-moment or projection arithmetic. Validate the whole scenario
batch before renderer; no magnitude threshold, clipping, path deletion, donor
redraw or partial-path retention. Record explicit fallback_reason and simulated
path count. A finite scenario batch still cannot certify global model accuracy.
Archive hash/snapshot mismatch or a future-access fence violation is an integrity
error that aborts, not an opportunistic data-quality fallback.
Unexpected schema/programming ValueErrors also abort. Only the named unsupported
calendar and insufficient transition support ValueErrors cause a fallback;
numerical failures retain their separately specified whole-batch handling.
Closed donors with nonfinite [C,U+D] are rejected as source quality before
building signature maps. A nonfinite IQR/scaler for a monthly map invalidates
that numerical library and triggers whole-publication numerical fallback;
it is never silently replaced by scale1. Active scenarios have their OWN
training_samples=complete donor sessions, calibration_samples0,
training_latest_end=latest selected closed source end, model_fit_cutoff=path
monthly fit cutoff, fallback=false. Baseline training metadata, if retained,
is prefixed; no max with a potentially missing neighbor-fit date is used.
The runtime also checks metadata-only template coverage from cutoff to header
end, strict ordered nonoverlapping blocks, exact clock/duration/gap signatures
and <=18future blocks. A truncated horizon cannot produce an active forecast.

Current future completeness, current training_valid, realized extrema and
outcomes are never read to choose support, initialize paths, or trigger fallback.
Future completeness is allowed only AFTER its donor session end for training
and after-close source diagnostics. Sparse partial calendar signatures therefore
use honest baseline fallback rather than full-hour substitution.

All1551eligible2019–24 sessions, including missing forecasts and23unknown
targets as failures. W1 total50points/zone, W2 total50*anchor/27000, ticks0.25,
single contiguous immutable zones unchanged. Primary contrast Markov minus
independent, W1 priority announced while reporting both caps and all methods.
Exact022baseline is mandatory. No post-score state/window/K/seed/path-count/
signature/cohort/kernel variants. If negative, close this transition branch.
Repeated validation remains exploratory, final2025+ closed, no production.
Risks: inadequate Markov state, omitted regime persistence, accumulated path
errors, coarse intrablock conditioning, artificial recombination and finite512
MonteCarlo approximation. Common uniforms reduce a permutation artifact, not
MonteCarlo error or dependence among scenarios. Blocks are not independent days.

## Private archive and proposed API contract

Input v8 is unchanged. Separate private archive:
`data/processed/path_transition_archive_v49.json`.
Public aggregate manifest:
`data/manifests/path_transition_archive_v49.json`.
It binds actual source/input/calendar/code/protocol SHA256, row/signature/quality
counts and holdout fences. It contains no raw licensed prices. Dedicated runtime
attributes path_archive_sha256, path_archive_manifest_sha256, path_source_manifest
must not masquerade as generic1551expert source_manifest/library_sha256.

The runtime constructor indexes session/mode/contract/cutoff/end headers only,
verifies bytes/provenance hashes and rejects duplicate/final-reserve headers;
numeric publication headers are inspected only for a requested current or
already-closed source row. It does not inspect future numeric
payloads, future completeness, training_valid or outcomes. A guarded row accessor
checks end<=fit_cutoff BEFORE reading any private_future field. Current query
can access only known_initial and calendar. Initial validity must be independent
of private_future validity; even a missing entire future cannot invalidate an
otherwise known initial. The builder records2065rows including invalid/incomplete
ones, preserving the source-date window and reasons.

Minimal row schema (all numerical prices stay private):

```json
{
  "header": {
    "session": "2019-01-03", "mode": "midnight", "contract": "NQH9",
    "cutoff": "2019-01-03T00:00:00-05:00", "end": "2019-01-03T17:00:00-05:00",
    "anchor": 10000.0, "atr": 100.0, "observed": [10020.0, 9980.0]
  },
  "known_initial": {
    "available": true, "reason": null,
    "signature": "initial_23:00_60m_gap0m",
    "C": 0.01, "U": 0.03, "D": 0.02,
    "close": 10000.0, "high": 10002.0, "low": 9997.0,
    "source_latest": "2019-01-03T00:00:00-05:00"
  },
  "calendar": {
    "future_blocks": [{"signature": "00:00_60m_gap0m",
      "start": "2019-01-03T00:00:00-05:00", "end": "2019-01-03T01:00:00-05:00"}]
  },
  "private_future": {
    "available_at": "2019-01-03T17:00:00-05:00", "training_valid": true,
    "complete": true, "reason": null,
    "blocks": [{"signature": "00:00_60m_gap0m", "G": 0.005,
      "C": 0.02, "U": 0.04, "D": 0.01,
      "source_latest": "2019-01-03T01:00:00-05:00"}]
  }
}
```

This is a TRUNCATED SYNTHETIC schema example, not a complete actual17hour
calendar row or a licensed observation. It shows units: initial first_open9999,
close10000, high10002, low9997; future open10000.5, close10002.5, high10004.5,
low9999.5. A real row must contain the complete exact calendar block list and
matching future list, or private_future.complete=false. Never accept this
truncated example as a complete production archive.

Proposed pure interfaces for implementation review:

```
calendar_blocks(header, calendar_record) -> ordered initial + future signatures
known_initial(header, source_metadata_and_prices) -> known_initial record
closed_future(header, source_metadata_and_prices) -> private_future record
closed_payload(archive_row, fit_cutoff) -> private_future  # guard BEFORE access
fit_transition_library(closed_rows, fit_cutoff) -> monthly signature maps/scalers
simulate_paths(current, archive_row, library, kind, uniforms=UNIFORMS) -> paired extensions + diagnostics
PathTransitionRectangle(columns, kind, archive_rows=None, root=None)
```

Fit metadata: actual first monthly fit cutoff, latest closed source end,
selected504source session hash/count, rejected quality counts, complete donor
session hash/count, per-transition N/K/scalers, archive/provenance SHA, initial
validity, template signatures, tensor hash, simulated_paths512, K_nominal versus
K_actual and included boundary ties, numeric validity,
fallback/reason, source-policy difference from baseline and uncalibrated scenario
mass disclosure. No realized-state diagnosis affects fitting.
Runtime metadata names include path_mode, path_fit_cutoff,
path_training_latest_end, path_initial_source_latest, path_archive_sha256,
path_archive_manifest_sha256, path_fallback_reason (None active), and
path_simulated_paths. path_transition_diagnostics contains aggregate counts,
ties and scalers per transition; path_choices_sha256 and path_scenarios_sha256
bind canonical draws and scenario arrays without thousands of raw journal draws.

Before model freeze: synthetic fourtuple/composition/pause and OHLC invariants;
G exclusion from next state; exact K_actual=N path/render identity including
constant states and finite-distance guards; exact boundary-tie inclusion and canonical ID
sampling; cap/method/call-order RNG invariance; poisoned current/future outcomes
and future numeric archive with fresh constructors; last504selection before
quality; monthly supports; initial/private-future independence; whole-batch
numerical fallback with no redraw/clipping; exact baseline, caps/ticks and
separate renderer cache. Independent audit reconstructs source blocks/guards,
closed supports, scalers/neighbor IDs, scenario composition and renderer grids/
CDF; shared forest/Scott steps disclosed. Source-code freeze precedes archive
generation; archive lineage/hash freeze precedes any057performance calculation.
