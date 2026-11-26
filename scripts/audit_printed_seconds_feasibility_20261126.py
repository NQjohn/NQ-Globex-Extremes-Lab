"""Metadata/count-only OHLCV1s record occupancy feasibility, never trade counts."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'data/processed/databento_5m_all_contracts_2017_2024.parquet'
SNAPSHOTS = 'data/processed/market_math_examples_v8.json'
CODE = 'scripts/audit_printed_seconds_feasibility_20261126.py'
OUTPUT = 'data/manifests/printed_seconds_feasibility_20261126.json'
AGGREGATOR = 'scripts/rebuild_databento_preholdout.py'


def sha(name):
    with (ROOT/name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def histogram(values):
    return {str(k): int(v) for k, v in pd.Series(values).value_counts().sort_index().items()}


def main():
    assert sha(SOURCE) == '02a7109680991c9d3a76acf4b69b9077474511d3eacd19592ccb632d5ba10353'
    assert sha(SNAPSHOTS) == '0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    file = pq.ParquetFile(ROOT/SOURCE)
    index = file.schema_arrow.names.index('timestamp')
    for i in range(file.num_row_groups):
        stats = file.metadata.row_group(i).column(index).statistics
        assert stats is not None and stats.has_min_max
        assert pd.Timestamp(stats.max) < pd.Timestamp('2025-01-01T00:00Z')
    columns = ['timestamp', 'available_at', 'contract', 'printed_seconds']
    bars = file.read(columns=columns).to_pandas()
    assert len(bars) == 873000
    values = bars.printed_seconds.to_numpy(dtype=float)
    valid = np.isfinite(values) & (values >= 0) & (values <= 300) & (values == np.floor(values))
    local = bars.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    bars['_session'] = (local+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups = {s: g for s, g in bars.groupby('_session')}
    snapshots = [{k: row[k] for k in ['session', 'contract', 'cutoff']}
        for row in json.loads((ROOT/SNAPSHOTS).read_text())
        if row['mode'] == 'midnight' and '2019-01-01' <= row['session'] < '2025-01-01']
    assert len(snapshots) == 1551
    observed = []; per_session = []; duplicates = invalid = non_grid = 0
    availability_invalid = 0
    for row in snapshots:
        cut = pd.Timestamp(row['cutoff'])
        start = (pd.Timestamp(row['session'])-pd.Timedelta(days=1)+pd.Timedelta(hours=18)).tz_localize('America/New_York').tz_convert('UTC')
        grid = set(pd.date_range(start, cut-pd.Timedelta(minutes=5), freq='5min'))
        assert len(grid) == 72
        g = groups.get(row['session'], bars.iloc[:0])
        g = g[(g.contract == row['contract']) & (g.timestamp >= start) & (g.timestamp < cut)
            & (g.available_at <= cut) & (g.timestamp+pd.Timedelta(minutes=5) <= cut)]
        non_grid += int((~g.timestamp.isin(grid)).sum())
        g = g[g.timestamp.isin(grid)]
        duplicates += int(g.timestamp.duplicated().sum())
        availability_invalid += int((g.available_at != g.timestamp+pd.Timedelta(minutes=5)).sum())
        nums = g.printed_seconds.to_numpy(dtype=float)
        good = np.isfinite(nums) & (nums >= 0) & (nums <= 300) & (nums == np.floor(nums))
        invalid += int((~good).sum())
        observed.extend(nums[good].tolist())
        per_session.append(dict(year=row['session'][:4], observed_slots=int(g.timestamp.nunique()),
            valid_records=int(good.sum()), records_sum=float(nums[good].sum()), invalid_records=int((~good).sum())))
    d = pd.DataFrame(per_session)
    assert len(observed) == int(d.valid_records.sum())
    # The exact aggregator expression counts retained OHLCV1s source records.
    aggregator = (ROOT/AGGREGATOR).read_text()
    assert "printed_seconds=('ts_event','size')" in aggregator
    manifest = dict(version='printed_seconds_feasibility_20261126',
        source=SOURCE, source_sha256=sha(SOURCE), source_rows=len(bars), decoded_columns=columns,
        source_schema={f.name: str(f.type) for f in file.schema_arrow},
        source_footer_fences_before_decoding=True,
        aggregation_code=AGGREGATOR, aggregation_code_sha256=sha(AGGREGATOR),
        definition="groupby(timestamp,symbol,instrument_id) aggregation printed_seconds=('ts_event','size'); partial row groups later summed",
        interpretation='Number of retained OHLCV1s source records, not trades, aggressor events or unique-second proof',
        uniqueness_limit='No original1s records decoded here; ts_event duplicates/unique-second equivalence not established by a size count alone',
        source_valid_integer_0_to_300_rows=int(valid.sum()), source_invalid_rows=int((~valid).sum()),
        source_valid_count_histogram=histogram(values[valid]),
        snapshots=SNAPSHOTS, snapshots_sha256=sha(SNAPSHOTS), snapshot_fields_used=['session', 'mode', 'contract', 'cutoff'],
        cohort_sessions=1551, expected_slots_per_session=72, expected_slot_total=1551*72,
        eligible_observed_unique_slots=int(d.observed_slots.sum()),
        missing_expected_slots=int(1551*72-d.observed_slots.sum()),
        sessions_observed_any=int((d.observed_slots > 0).sum()), sessions_observed_all72=int((d.observed_slots == 72).sum()),
        observed_slots_per_session_histogram=histogram(d.observed_slots),
        eligible_valid_count_rows=len(observed), eligible_invalid_count_rows=invalid,
        eligible_duplicate_timestamp_rows=duplicates, eligible_non_grid_rows=non_grid,
        eligible_availability_not_barend_rows=availability_invalid,
        eligible_valid_count_histogram=histogram(observed),
        eligible_valid_count_quantiles={str(k): float(v) for k, v in pd.Series(observed).quantile([0, .25, .5, .75, 1]).items()},
        eligible_valid_record_count_sum=int(sum(observed)),
        by_year={str(y): dict(sessions=len(g), observed_slots=int(g.observed_slots.sum()),
            valid_records=int(g.valid_records.sum()), invalid_records=int(g.invalid_records.sum()),
            valid_record_count_sum=int(g.records_sum.sum())) for y, g in d.groupby('year')},
        existing_usage_review=dict(direct_printed_seconds_features_found=False,
            existing_diagnostic_usage='scripts/audit_residual_v3.py outside_events only',
            related_existing_features=['log_volume_360', 'path_volume_tail_share', 'native_1h_coverage', 'native_6h_coverage'],
            redundancy_limit='Native5s occupancy and existing volume/path information may overlap; no redundancy or predictive test performed'),
        availability_policy='Source bar-end only; no measured receipt latency; all72 slots use available_at<=cut and barstart+5min<=cut',
        missing_policy='Absent bars remain missing, never interpreted as zero trading or zero source records',
        code=CODE, code_sha256=sha(CODE), price_columns_decoded=0, volume_columns_decoded=0,
        target_fields_used=0, holdout_price_rows_read=0, fits=0, predictive_scores=0)
    raw = (json.dumps(manifest, indent=2, allow_nan=False)+'\n').encode()
    path = ROOT/OUTPUT
    if path.exists():
        assert path.read_bytes() == raw, 'Immutable count feasibility differs'
    else:
        path.write_bytes(raw)
    print(json.dumps({k: manifest[k] for k in ['source_invalid_rows', 'cohort_sessions',
        'eligible_observed_unique_slots', 'missing_expected_slots', 'sessions_observed_all72',
        'eligible_invalid_count_rows', 'eligible_duplicate_timestamp_rows', 'eligible_valid_count_quantiles']}, indent=2))
    print('manifest_sha256', sha(OUTPUT))


if __name__ == '__main__':
    main()
