# v40 phase A — causal state-probability archive

Prepared before executing the archive builder. This phase produces no zones,
coverage scores, model selection or production activation. Run the main entry
point only after code, tests and this protocol have been frozen. It prepares a
private intermediate archive for separately frozen later research; it does not
establish that 30 percent joint coverage is achieved or achievable.

## Immutable inputs and output

Use the original v8 feature cache, SHA256
`0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4`.
It contains 4,130 snapshots, including all 2,065 midnight sessions 2017–2024.
Keep all 2,065 midnight rows and all absences. Final NQ 2025+ remains closed.
Use exactly the 022 deviations groups: base, market, external, path, liquidity,
deviations, with the original configured column order. No new input or indicator
source is introduced. Existing bar provenance and input hashes are verified.

Private output: `data/processed/state_probability_archive_v40.json`.
Public aggregate manifest: `data/manifests/state_probability_archive_v40.json`.
The archive contains no raw prices, features, zones or proprietary source.
It remains private because it is derived from the licensed research inputs.
Both artifacts have byte-immutable deterministic JSON writes: an existing file
must exactly match the rebuilt bytes. No runtime timestamps or unrelated Git
HEAD values enter the artifacts. Source-code and protocol hashes do enter.

## Generation before 2019

For each 2017–2018 midnight row, first require a historical row's end to be no
later than the current cutoff, then inspect training_valid and keep the last
504 qualifying rows. Minimum history is 60.
Publication requires the current input-valid flag, independently of its future
target certification. Use `MonthlyDistribution` with `leaf_forest`, the exact
022 parameters: 128 trees, depth 6, leaf 20, max_features .8, seed 271828,
n_jobs 1 and monthly refitting. Its existing under-180 neighbor fallback stays
unchanged. Compute samples and the four state probabilities only; no Scott
rectangle rendering, zones or predictive metric is needed.

The current query passes through the runner's publication sanitization, removing
HOD, LOD, future extrema, realized state and target-certification information.
Only historical closed labels can fit the sampler. Publication-time features
retain their recorded source fence. The label of the current row is attached
only after its probability-generation branch has finished.

## Copying 2019–2024 without refitting

Use the two immutable 022 `smooth_scott__deviations` journals for W1 and W2.
Verify their hashes against the original 022 journal manifest. Copy probabilities
and training metadata; never refit an old validation probability. Require all
1,551 session identities and source snapshot fields to match. Probabilities,
training cutoff/end, sample and calibration counts, fallback and reason must
agree between both caps. Zones are not copied or compared between caps.

## Archive semantics

Each row contains only session, mode, contract, cutoff, end,
label_available_at, forecast_available_at, feature_source_latest,
forecast_available, state_probabilities, realized_state, state_certifiable,
training_latest_end, model_fit_cutoff, reason and source. The source is
`generated_pre2019` or `immutable_022`.

The probabilities are a four-element vector or null. The physical realized state
requires finite existing HOD/LOD and a finite observed prefix compatible with
those extrema. It does not require usable ATR, features or source.training_valid.
Compute int(HOD>observed_H+1e-9)+2*int(LOD<observed_L-1e-9) directly in price
units. When ATR is finite and positive, assert equality with the existing
states(target_pairs) convention. Unknown labels, an absent prefix or incompatible
extrema produce a null state. Source.training_valid remains unchanged and still
gates historical sampler fitting. No current label is supplied to the model.
Label availability is nominally end; it represents a usable state label only
when state_certifiable is true. This does not newly admit an extreme target,
alter source capture-quality flags or change any coverage denominator.

Forecast availability is a separate boolean. A missing forecast can still have
a certifiable realized state; a publication can have an uncertifiable label.
The counts distinguish those cases. They are archive counts, not an assertion
of the global number of uncertain extreme targets or a coverage calculation.
No missing forecast becomes a synthetic uniform vector.

forecast_available_at is nominally cutoff even on rows with no forecast. It is
an explicit timing assumption, not evidence of receipt or publication delivery.
The availability boolean must always be consulted. Historic receipt timestamps
remain uncertified. All training ends and fit cutoffs are checked against the
publication fence. No completed midnight-start candle is introduced.

## Manifest and verification

Hash the source cache, its feature and bar provenance, original feature groups
and configuration, the reference journal manifest, both reference journals,
builder/model/helper code and this protocol. Verify the bar-cache binary hash
without decoding price rows. Record counts by generation/copy phase, separate
forecast and label availability, both width-parity counts, closed-history and
feature-source fences, archive hash, uncertified receipts and zero final-price
rows. Never fabricate a receipt timestamp, label, bar, source hash or performance.

Before running main: pure-helper fixtures test closed-history selection,
sanitized current-label poison, validation no-refit copying and width/source
parity, missing-forecast versus unknown-label semantics, price-free row schema,
holdout guard and byte-immutable reconstruction. Pure helpers accept small
fixtures without imposing real-data row counts; main alone enforces 2,065 and
1,551. Full-suite verification and the actual freeze are recorded by the parent
before phase A is launched.

Inherited calendar, ATR-proxy, capture-quality and external-vintage limitations
remain. This archive is a technical intermediate, not independent validation.
Caps and all existing forecasts remain unchanged; the final test stays closed.
