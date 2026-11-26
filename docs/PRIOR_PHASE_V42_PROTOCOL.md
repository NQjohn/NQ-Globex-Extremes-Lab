# v42 — last-closed-session realized-variance phase shares

Freeze this feature builder, tests and protocol before generation. The parent
will launch the builder only after that freeze. This phase calculates no new
predictive score and does not imply that the target of 30 percent is attained
or attainable. All current targets, quality flags, forecasts and caps stay fixed.

## Source identity and admission

Use the immutable v8 `market_math_examples_v8.json` and its original pre-2025
all-contract five-minute bar cache. Verify hashes against the v8 feature
manifest. Rebuild only the existing product calendar with its pinned dependency
and compare all open segments to the frozen v2 CSV; do not change a calendar
flag or declare a holiday newly certified. Preserve all 4,130 input snapshots,
their order, all legacy fields and feature values, including unknown targets.

For each publication, select the latest actually closed **open calendar
session**, requiring its declared end<=current cutoff before inspecting its
quality. This is not a search through the previously admitted daily records.
Then require that selected session's original globex_open snapshot is
training_valid, reproducing the v8 daily-admission gate, and that its selected
contract equals the current snapshot's contract. The original gate includes
ATR/input and capture-quality restrictions; this feature does not relax them.
If any requirement fails, retain that latest session in the metadata, set
availability to zero and leave all three shares missing. Never substitute an
older valid or matching-contract session, including at rollover.

## Bar domain, completeness and causality

For a prior profile, first restrict the selected contract to bars whose start
is no earlier than the declared calendar start and whose available_at is no
later than the declared calendar end. This matches the v8 candidate time domain.
Post-end observations cannot change the prior profile's quality or availability
at end: they are excluded before duplicate, coverage and variance checks.

Within this domain, exclude only the documented internal gap between calendar
segments, such as the 16:15–16:30 NY pause before 28 June 2021. Record that
intentional exclusion separately. Require an exact, sorted expected five-minute
grid for the selected contract, with no duplicates or unexpected starts in
the candidate domain, and available_at==timestamp+five minutes for every used
bar. No extra threshold, interpolation, synthetic bar or alternative contract
repairs a failure. Open/close must be finite and positive; total RV must be
finite and strictly positive. An invalid latest profile remains missing.

## Exact variance and phase convention

Reuse v8 `src.features.market_math.log_increments` on the complete ordered
calendar-filtered session. A row uses log(current close / previous row close)
only when the two starts differ by exactly five minutes and the contract is
the same. Otherwise, including the first bar and reopening after the internal
pause, use log(current close / current open). No close difference crosses a
raw contract change, maintenance gap or missing interval. No TR, current ATR,
theoretical volatility or new price adjustment is computed.

Square each increment and sum across the entire prior session for the RV
denominator, exactly as the v8 daily RV definition. Assign each squared
increment by its **current bar's start timestamp in America/New_York**:

1. 18:00–00:00;
2. 00:00–09:30;
3. 09:30–16:00;
4. 16:00–declared session end.

Thus the increment for the row starting at 09:30 is assigned to the third bin,
even when it uses the adjacent 09:25 row's close. The bins are clock phases,
not a claim about an official cash-market or venue-specific session. DST uses
IANA New York conversion. Early closures truncate the expected grid: a phase
with no scheduled bars contributes zero RV and a zero share, not invented data.
The three explicit shares divide their phase RV by full-session RV; 18:00–00:00
is implicit as one minus their sum, subject only to floating-point tolerance.
Zero total RV produces missing shares, never a uniform substitute.

## Features, metadata and output

Exactly four new feature columns form group `prior_phase`:

- `prior_phase_available`: numeric 1 or 0;
- `prior_phase_00_0930_share`;
- `prior_phase_0930_1600_share`;
- `prior_phase_1600_end_share`.

An unavailable profile is `[0,null,null,null]`. No age, volume or phase-level RV
magnitude is added as a covariate. The separately frozen model protocol defines
the matched controls; the feature cache itself keeps the actual values and
missingness without masking or model selection.

Per-row metadata records prior_phase_source_session, source_contract,
source_end, source_latest, available_at, reason, expected_bars, observed_bars,
outside_bars, ignored_pause_bars and calendar_verified, all with the
`prior_phase_` prefix. Source_latest is the actual maximum available_at of the
applicable expected-grid bars, even if the prior quality gate is invalid; it is
null if no such source bars exist and is always<=declared end. Outside_bars
counts only unexpected starts within the candidate time domain, not post-close
observations or intentionally excluded internal-pause bars.

Available_at is nominally the selected prior session end, including when its
quality is invalid and availability is zero. It is not a certified receipt
timestamp. Source_end and source_latest must be no later than the current cutoff.
The original feature_source_latest field is preserved exactly; the added
metadata provides the new source's separate publication fence.

Private output: `data/processed/prior_phase_examples_v42.json`.
Feature groups: `configs/prior_phase_feature_groups_v42.json`.
Public hashes/counts: `data/manifests/prior_phase_features_v42.json`.
Writes are deterministic and byte-immutable. Hash original input/manifest/bar
cache, original/new groups, calendar CSV/generator, code and this protocol.
Record availability and missing reasons by publication mode and source-profile
admission counts, with zero final-price rows read. Do not publish raw bars or
licensed derived snapshots. No model score is part of this feature build.

## Verification and limits

Pure fixtures cover exact phase allocation, NY DST, early close truncation,
the pre-2021 pause and gap-safe returns, latest-invalid-session missingness,
same-contract rollover rejection without older substitution, current-label
poison, unclosed-current-profile rejection, post-end poison invariance, exact
source coverage, duplicates, in-domain extras, bar availability, zero RV,
legacy row/quality preservation, immutable writes and the final-test fence.
The parent independently rebuilds the source grid, returns and shares before
any performance result is accepted.

The product calendar's partial holiday certification and original v8 input,
ATR proxy, capture-quality and timestamp assumptions remain inherited. This
does not certify historical receipt or reinterpret a supplier gap as a halt.
Final NQ 2025+ stays closed; no production activation follows.
