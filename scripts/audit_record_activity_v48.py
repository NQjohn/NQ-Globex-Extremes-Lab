"""Independent source-record activity audit; records are not trade counts."""
import hashlib
import json
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXP = 'EXP-20261126-056'
FIELDS = ['record_activity_available', 'record_activity_coverage', 'record_activity_level', 'record_activity_concentration']


def read(name):
    return json.loads((ROOT/name).read_text())


def sha(name):
    with (ROOT/name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def selected_records(current, records):
    """Filter chronology/contract BEFORE reading any record-count field."""
    cut = pd.Timestamp(current['cutoff'])
    if current['mode'] != 'midnight':
        return [], []
    start = (pd.Timestamp(current['session'])-pd.Timedelta(days=1)+pd.Timedelta(hours=18)).tz_localize('America/New_York').tz_convert('UTC')
    expected = []
    t = start
    while t+pd.Timedelta(minutes=5) <= cut:
        expected.append(t)
        t += pd.Timedelta(minutes=5)
    assert len(expected) == 72
    selected = [r for r in records if r.contract == current.get('contract')
        and start <= r.timestamp < cut and r.available_at <= cut
        and r.timestamp+pd.Timedelta(minutes=5) <= cut]
    return expected, selected


def manual_activity(current, records):
    """Return independent values plus source structure diagnostics."""
    assert current['session'] < '2025-01-01'
    f = dict(zip(FIELDS, [0., None, None, None]))
    expected, selected = selected_records(current, records)
    detail = dict(expected_count=len(expected), observed_count=len(selected), duplicate_count=0,
        unexpected_count=0, source_latest=None, reason='no_current_closed_prefix')
    if not expected:
        return f, detail
    lookup = {r.timestamp: r for r in selected}
    detail['duplicate_count'] = len(selected)-len(lookup)
    detail['unexpected_count'] = len(set(lookup)-set(expected))
    on_grid = [r for r in selected if r.timestamp in expected]
    detail['observed_count'] = len(set(r.timestamp for r in on_grid))
    f[FIELDS[1]] = detail['observed_count']/72
    detail['source_latest'] = max((r.available_at for r in selected), default=None)
    if detail['duplicate_count']:
        detail['reason'] = 'duplicate_timestamp'
        return f, detail
    if detail['unexpected_count']:
        detail['reason'] = 'non_grid_timestamp'
        return f, detail
    if any(r.available_at != r.timestamp+pd.Timedelta(minutes=5) for r in on_grid):
        detail['reason'] = 'availability_not_barend'
        return f, detail
    if sorted(lookup) != expected:
        detail['reason'] = 'incomplete_grid'
        return f, detail
    values = [lookup[t].printed_seconds for t in expected]
    if not all(v is not None and math.isfinite(v) and 0 <= v <= 300 and float(v).is_integer() for v in values):
        detail['reason'] = 'invalid_record_count'
        return f, detail
    total = math.fsum(float(v) for v in values)
    squares = math.fsum(float(v)*float(v) for v in values)
    f[FIELDS[0]] = 1.
    f[FIELDS[2]] = total/(72*300)
    f[FIELDS[3]] = 72*squares/(total*total)-1 if total else None
    detail['reason'] = 'available' if total else 'available_zero_total_concentration_unknown'
    return f, detail


def reference_features(row, records):
    features, detail = manual_activity(row, records)
    return features, dict(record_activity_source_latest=detail['source_latest'],
        record_activity_available_at=detail['source_latest'], record_activity_observed_slots=detail['observed_count'],
        record_activity_expected_slots=detail['expected_count'] if row['mode'] == 'midnight' else None,
        record_activity_reason=detail['reason'])


def masked(row, kind):
    f = dict(row['features'])
    if kind == 'blank':
        f.update(dict.fromkeys(FIELDS))
    elif kind == 'quality':
        for key in FIELDS[2:]:
            if f.get(key) is not None:
                f[key] = 0.
    return {**row, 'features': f}


def verify_feature_lineage(manifest, fm):
    import pyarrow.parquet as pq
    from scripts.verify_midnight_target30_v9 import verify_features, check_fences, timestamp
    assert fm['rows'] == 4130 and fm['new_columns'] == FIELDS
    assert fm['holdout_price_rows_read'] == manifest['holdout_price_rows_read'] == 0
    assert fm['decoded_columns'] == ['timestamp', 'available_at', 'contract', 'printed_seconds']
    assert fm['price_columns_decoded'] == fm['volume_columns_decoded'] == fm['target_fields_used_for_features'] == 0
    assert fm['receive_time_certified'] is fm['unique_seconds_certified'] is fm['is_transaction_count'] is False
    assert sha(fm['feasibility']) == fm['feasibility_sha256']
    assert read(fm['feasibility'])['source_sha256'] == fm['bar_cache_sha256']
    assert sha(fm['input']) == fm['input_sha256']
    assert sha(fm['output']) == fm['output_sha256'] == manifest['feature_input_sha256']
    assert str(Path(fm['output'])).replace('\\', '/') == str(Path(manifest['feature_input'])).replace('\\', '/')
    assert sha(fm['parent_feature_manifest']) == fm['parent_manifest_sha256']
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'], feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'], holdout_price_rows_read=0))
    for name, key in [('bar_cache', 'bar_cache_sha256'), ('feature_groups', 'feature_groups_sha256'),
        ('parent_feature_groups', 'parent_feature_groups_sha256'), ('protocol', 'protocol_sha256')]:
        assert sha(fm[name]) == fm[key]
    for name, digest in fm['code_files_sha256'].items():
        assert sha(name) == digest
    assert read(fm['feature_groups']) == {**read(fm['parent_feature_groups']), 'record_activity': FIELDS}
    source = pq.ParquetFile(ROOT/fm['bar_cache'])
    index = source.schema_arrow.names.index('timestamp')
    for i in range(source.num_row_groups):
        stats = source.metadata.row_group(i).column(index).statistics
        assert stats is not None and stats.has_min_max
        assert pd.Timestamp(stats.max) < pd.Timestamp('2025-01-01T00:00Z')
    assert source.metadata.num_rows == fm['source_rows']
    bars = source.read(columns=['timestamp', 'available_at', 'contract', 'printed_seconds']).to_pandas()
    wall = bars.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    bars['_session'] = (wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups = {s: list(g.drop(columns='_session').itertuples(index=False)) for s, g in bars.groupby('_session')}
    old, new = read(fm['input']), read(fm['output'])
    assert len(old) == len(new) == 4130
    counts = {}; maximum_error = 0.
    for original, row in zip(old, new):
        assert original['session'] == row['session'] < '2025-01-01'
        for key, value in original.items():
            if key == 'features':
                assert all(row[key][k] == v for k, v in value.items())
                assert set(row[key]) == set(value)|set(FIELDS)
            else:
                assert row[key] == value, (row['session'], key, 'Legacy changed')
        expected, metadata = reference_features(original, groups.get(original['session'], []))
        for key, value in expected.items():
            actual = row['features'][key]
            if value is None:
                assert actual is None
            else:
                error = abs(actual-value)
                maximum_error = max(maximum_error, error)
                assert error < 1e-12, (row['session'], key, actual, value)
        for key, value in metadata.items():
            if isinstance(value, pd.Timestamp):
                assert pd.Timestamp(row[key]) == value
            else:
                assert row[key] == value, (row['session'], key, row[key], value)
        check_fences(row, timestamp(row['cutoff']), ('record activity', row['session']))
        mode = counts.setdefault(row['mode'], dict(rows=0, available=0, reasons={}))
        mode['rows'] += 1; mode['available'] += int(expected[FIELDS[0]] == 1)
        reason = metadata['record_activity_reason']
        mode['reasons'][reason] = mode['reasons'].get(reason, 0)+1
    assert counts == fm['counts_by_mode'] and counts['globex_open']['available'] == 0
    result = dict(rows_reconstructed=4130, counts_by_mode=counts, max_feature_absolute_error=maximum_error,
        independent_dictionary_grid=True, count_values_read_after_grid_guards=True,
        decoded_market_columns=['timestamp', 'available_at', 'contract', 'printed_seconds'],
        price_columns_decoded=0, volume_columns_decoded=0, holdout_price_rows_read=0,
        disclosure='Arrow I/O shared; exact dictionary grid, coverage, count validation, scalar sums/squares, masks and source metadata independently reconstructed; counts are OHLCV1s records, not trades')
    (ROOT/'results/RECORD_ACTIVITY_V48_FEATURE_VERIFICATION.json').write_text(json.dumps(result, indent=2)+'\n')
    eligible = [r for r in new if r['mode'] == 'midnight' and '2019-01-01' <= r['session'] <= '2024-12-31']
    assert len(eligible) == 1551
    return fm, eligible


def main():
    from threadpoolctl import threadpool_limits
    from experiments.run_extensions_v7 import publication_query
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth, manual_candidates, manual_scores
    cfg = read('configs/midnight_record_activity_v48.json')
    run = read(f'results/{EXP}.json')
    assert cfg == run['config']
    data = [r for r in read(cfg['feature_input']) if r['mode'] == 'midnight']
    for row in data:
        assert row['session'] < '2025-01-01'
        for key in ['cutoff', 'end', 'feature_source_latest']:
            if row.get(key) is not None:
                row[key] = pd.Timestamp(row[key])
        quality = masked(row, 'quality')
        assert [row['features'][k] is None for k in FIELDS] == [quality['features'][k] is None for k in FIELDS]
        assert [row['features'][k] for k in FIELDS[:2]] == [quality['features'][k] for k in FIELDS[:2]]
    groups = read(cfg['feature_groups_file'])
    columns = [c for group in cfg['feature_sets']['activity_context'] for c in groups[group]]
    journals = {kind: {wm: {r['session']: r for r in read(
        f'data/processed/{EXP}_midnight_activity_{kind}__activity_context_{wm}_journal.json')}
        for wm in ['W1', 'W2']} for kind in ['baseline', 'blank', 'quality', 'values']}
    originals = {wm: {r['session']: r for r in read(
        f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')}
        for wm in ['W1', 'W2']}
    controls = 0
    for wm in ['W1', 'W2']:
        assert set(journals['baseline'][wm]) == set(originals[wm])
        for sid, row in journals['baseline'][wm].items():
            old = originals[wm][sid]
            for field in ['hod_zone', 'lod_zone', 'width_cap', 'state_probabilities', 'predictive_rectangle_mass']:
                assert np.array_equal(row.get(field), old.get(field)), (wm, sid, field, '022 baseline')
            controls += 1
    count = 0; maximum_error = 0.
    with threadpool_limits(limits=1):
        for kind in ['blank', 'quality', 'values']:
            model = SmoothRectangle(columns, 'scott')
            prepared = [masked(r, kind) for r in data]
            for i, current in enumerate(prepared):
                if not cfg['evaluation_start'] <= current['session'] <= cfg['evaluation_end']:
                    continue
                history = [r for r in prepared[:i] if r['end'] <= current['cutoff'] and r['training_valid']][-504:]
                if not current['valid'] or len(history) < 60:
                    continue
                query = publication_query(current)
                for wm in ['W1', 'W2']:
                    prediction = model.forecast(history, query, wm)
                    stored = journals[kind][wm][current['session']]
                    for key in ['hod_zone', 'lod_zone', 'width_cap', 'state_probabilities']:
                        assert np.array_equal(prediction[key], stored[key]), (kind, wm, current['session'], key)
                    bandwidth = manual_bandwidth(model.y, model.w, current['atr'])
                    assert np.allclose(bandwidth, stored['kernel_bandwidth_atr'], rtol=0, atol=1e-12)
                    high, low = manual_candidates(model.y, model.w, query, wm)
                    scores = manual_scores(model.y, model.w, bandwidth, query, wm, high, low)
                    u, v = np.unravel_index(np.argmax(scores), scores.shape)
                    assert stored['hod_zone'][0] == float(high[u]) and stored['lod_zone'][1] == float(low[v])
                    error = abs(float(scores[u, v])-stored['predictive_rectangle_mass'])
                    maximum_error = max(maximum_error, error)
                    assert error < 1e-12
                    assert stored['record_activity_mode'] == kind
                    assert stored['record_activity_context_available'] == bool(data[i]['features'][FIELDS[0]] == 1)
                    for field in ['record_activity_is_transaction_count', 'record_activity_unique_seconds_certified', 'record_activity_receipts_certified']:
                        assert stored[field] is False
                    count += 1
            print('record activity replay', kind, count, flush=True)
    assert count == 9270 and controls == 3102
    result = dict(experiment_id=EXP, matched_outputs_recomputed=count, baseline022_exact_rows=controls,
        max_rectangle_mass_error=maximum_error, holdout_price_rows_read=0,
        disclosure='Forest fitting and labels shared; quality/missingness masks, count-grid feature arithmetic and Scott candidates/CDF independently checked')
    (ROOT/f'results/{EXP}_ACTIVITY_VERIFICATION.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
