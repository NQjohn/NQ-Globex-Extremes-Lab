"""Independent prior-calendar selection, boundary arithmetic and Scott replay.

Calendar generation, forest fitting and Arrow I/O are shared. Selection uses
timestamp dictionaries and an independently expanded segment grid; signed gap,
masks and candidate/CDF arithmetic are reconstructed separately.
"""
import hashlib
import json
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
EXP = 'EXP-20261126-055'
FIELDS = ['intersession_gap_available', 'intersession_gap_closed_hours', 'intersession_gap_signed_atr']


def read(name):
    return json.loads((ROOT/name).read_text())


def sha(name):
    with (ROOT/name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def independent_grid(calendar_row):
    grid = []
    for start, end in sorted(calendar_row['segments'], key=lambda pair: pair[0]):
        t = pd.Timestamp(start)
        while t+pd.Timedelta(minutes=5) <= pd.Timestamp(end):
            grid.append(t)
            t += pd.Timedelta(minutes=5)
    return grid


def reference_features(current, calendar, bars, daily):
    """No quality/backfill choice may precede the latest closed calendar choice."""
    cut = pd.Timestamp(current['cutoff'])
    sid = current['session']
    assert sid < '2025-01-01'
    f = dict(zip(FIELDS, [0., None, None]))
    meta = dict(intersession_gap_prior_session=None, intersession_gap_prior_contract=None,
        intersession_gap_prior_end=None, intersession_gap_current_start=None,
        intersession_gap_source_latest=None, intersession_gap_available_at=None,
        intersession_gap_calendar_verified=None, intersession_gap_reason='calendar_missing')
    now = next((c for c in calendar if c['session'] == sid and c['is_open']), None)
    if now is None:
        return f, meta
    start = pd.Timestamp(now['start'])
    meta['intersession_gap_current_start'] = start
    closed = [c for c in calendar if c['is_open'] and pd.Timestamp(c['end']) <= start]
    if not closed:
        meta['intersession_gap_reason'] = 'no_prior_session'
        return f, meta
    prior = max(closed, key=lambda c: pd.Timestamp(c['end']))
    end = pd.Timestamp(prior['end'])
    assert end <= start <= cut
    meta.update(intersession_gap_prior_session=prior['session'], intersession_gap_prior_end=end,
        intersession_gap_calendar_verified=bool(now['verified'] and prior['verified']))
    f[FIELDS[1]] = (start-end).total_seconds()/3600
    snapshot = daily.get(prior['session'])
    if snapshot is None:
        meta['intersession_gap_reason'] = 'prior_snapshot_missing'
        return f, meta
    assert snapshot['session'] == prior['session'] and snapshot['mode'] == 'globex_open'
    assert pd.Timestamp(snapshot['end']) == end
    meta['intersession_gap_prior_contract'] = snapshot.get('contract')
    if not snapshot.get('training_valid'):
        meta['intersession_gap_reason'] = 'prior_training_invalid'
        return f, meta
    contract = current.get('contract')
    if contract is None or snapshot.get('contract') != contract:
        meta['intersession_gap_reason'] = 'contract_mismatch'
        return f, meta
    visible = [r for r in bars if r.contract == contract and r.available_at <= cut]
    old = [r for r in visible if r.timestamp >= pd.Timestamp(prior['start']) and r.available_at <= end]
    grid = independent_grid(prior)
    grid_instants = set(grid)
    segments = sorted(prior['segments'], key=lambda pair: pair[0])
    pauses = [(pd.Timestamp(left), pd.Timestamp(right)) for (_, left), (right, _) in zip(segments, segments[1:])]
    if any(r.timestamp not in grid_instants and not any(left <= r.timestamp < right for left, right in pauses) for r in old):
        meta['intersession_gap_reason'] = 'prior_duplicate_or_unexpected'
        return f, meta
    old = sorted([r for r in old if r.timestamp in grid_instants], key=lambda r: r.timestamp)
    lookup = {r.timestamp: r for r in old}
    if len(lookup) != len(old):
        meta['intersession_gap_reason'] = 'prior_duplicate_or_unexpected'
        return f, meta
    if [r.timestamp for r in old] != grid:
        meta['intersession_gap_reason'] = 'prior_grid_incomplete'
        return f, meta
    if any(r.available_at != r.timestamp+pd.Timedelta(minutes=5) for r in old):
        meta['intersession_gap_reason'] = 'prior_availability_invalid'
        return f, meta
    if not old or old[-1].timestamp != end-pd.Timedelta(minutes=5):
        meta['intersession_gap_reason'] = 'prior_end_bar_missing'
        return f, meta
    first = [r for r in visible if r.timestamp == start]
    if len(first) != 1:
        meta['intersession_gap_reason'] = 'current_open_bar_missing_or_duplicate'
        return f, meta
    first = first[0]
    if first.available_at != start+pd.Timedelta(minutes=5):
        meta['intersession_gap_reason'] = 'current_availability_invalid'
        return f, meta
    latest = max([r.available_at for r in old]+[first.available_at])
    assert latest <= cut
    meta['intersession_gap_source_latest'] = latest
    meta['intersession_gap_available_at'] = latest
    atr, opening, closing = current.get('atr'), first.open, old[-1].close
    if not all(v is not None and math.isfinite(v) and v > 0 for v in [atr, opening, closing]):
        meta['intersession_gap_reason'] = 'invalid_atr_or_boundary_price'
        return f, meta
    gap = (float(opening)-float(closing))/float(atr)
    if not math.isfinite(gap):
        meta['intersession_gap_reason'] = 'numeric_invalid'
        return f, meta
    f[FIELDS[0]], f[FIELDS[2]] = 1., gap
    meta['intersession_gap_reason'] = 'available'
    return f, meta


def masked(row, kind):
    f = dict(row['features'])
    if kind == 'blank':
        f.update(dict.fromkeys(FIELDS))
    elif kind == 'quality' and f.get(FIELDS[2]) is not None:
        f[FIELDS[2]] = 0.
    return {**row, 'features': f}


def verify_feature_lineage(manifest, fm):
    from src.data.cme_calendar import build_calendar, calendar_rows_for_csv
    from scripts.verify_midnight_target30_v9 import verify_features, check_fences, timestamp, normalized
    assert fm['rows'] == 4130 and fm['new_columns'] == FIELDS
    assert fm['holdout_price_rows_read'] == manifest['holdout_price_rows_read'] == 0
    assert fm['receive_time_certified'] is False and fm['is_official_settlement'] is False
    assert sha(fm['input']) == fm['input_sha256']
    assert sha(fm['output']) == fm['output_sha256'] == manifest['feature_input_sha256']
    assert normalized(fm['output']) == normalized(manifest['feature_input'])
    assert sha(fm['parent_feature_manifest']) == fm['parent_manifest_sha256']
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'], feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'], holdout_price_rows_read=0))
    for name, key in [('bar_cache', 'bar_cache_sha256'), ('calendar', 'calendar_sha256'),
        ('feature_groups', 'feature_groups_sha256'), ('parent_feature_groups', 'parent_feature_groups_sha256'),
        ('protocol', 'protocol_sha256')]:
        assert sha(fm[name]) == fm[key]
    for name, digest in fm['code_files_sha256'].items():
        assert sha(name) == digest
    assert read(fm['feature_groups']) == {**read(fm['parent_feature_groups']), 'intersession_gap': FIELDS}
    source = pq.ParquetFile(ROOT/fm['bar_cache'])
    index = source.schema_arrow.names.index('timestamp')
    for i in range(source.num_row_groups):
        stats = source.metadata.row_group(i).column(index).statistics
        assert stats is not None and stats.has_min_max
        assert pd.Timestamp(stats.max) < pd.Timestamp('2025-01-01T00:00Z')
    assert source.metadata.num_rows == fm['source_rows']
    calendar = build_calendar()
    pd.testing.assert_frame_equal(calendar_rows_for_csv(calendar).reset_index(drop=True),
        pd.read_csv(ROOT/fm['calendar']).reset_index(drop=True), check_dtype=False)
    records = calendar.to_dict('records')
    old, new = read(fm['input']), read(fm['output'])
    assert len(old) == len(new) == 4130
    daily = {r['session']: r for r in old if r['mode'] == 'globex_open'}
    bars = source.read(columns=['timestamp', 'available_at', 'contract', 'open', 'close']).to_pandas()
    local = bars.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    bars['_session'] = (local+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups = {s: list(g.drop(columns='_session').itertuples(index=False)) for s, g in bars.groupby('_session')}
    counts = {}; maximum_error = 0.
    for original, row in zip(old, new):
        assert original['session'] == row['session'] < '2025-01-01'
        for key, value in original.items():
            if key == 'features':
                assert all(row[key][k] == v for k, v in value.items())
                assert set(row[key]) == set(value)|set(FIELDS)
            else:
                assert row[key] == value, (row['session'], key, 'Legacy changed')
        now = next((c for c in records if c['session'] == original['session'] and c['is_open']), None)
        prior = max((c for c in records if c['is_open'] and now is not None
            and pd.Timestamp(c['end']) <= pd.Timestamp(now['start'])),
            key=lambda c: pd.Timestamp(c['end']), default=None)
        # Only these two sessions can intersect the declared boundary domains.
        domain = groups.get(original['session'], [])+([] if prior is None else groups.get(prior['session'], []))
        expected, metadata = reference_features(original, records, domain, daily)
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
        check_fences(row, timestamp(row['cutoff']), ('intersession gap', row['session']))
        mode = counts.setdefault(row['mode'], dict(rows=0, available=0, reasons={}))
        mode['rows'] += 1
        mode['available'] += int(expected[FIELDS[0]] == 1)
        reason = metadata['intersession_gap_reason']
        mode['reasons'][reason] = mode['reasons'].get(reason, 0)+1
    assert counts == fm['counts_by_mode'] and counts['globex_open']['available'] == 0
    result = dict(rows_reconstructed=4130, counts_by_mode=counts, max_feature_absolute_error=maximum_error,
        selection_before_quality_without_backfill=True, independent_segment_grid=True,
        source_footer_fences_before_price_decoding=True, holdout_price_rows_read=0,
        disclosure='Calendar generation and Arrow I/O shared; latest calendar choice, grid expansion, boundary selection, arithmetic and metadata independently reconstructed')
    (ROOT/'results/INTERSESSION_GAP_V47_FEATURE_VERIFICATION.json').write_text(json.dumps(result, indent=2)+'\n')
    eligible = [r for r in new if r['mode'] == 'midnight' and '2019-01-01' <= r['session'] <= '2024-12-31']
    assert len(eligible) == 1551
    return fm, eligible


def main():
    from threadpoolctl import threadpool_limits
    from experiments.run_extensions_v7 import publication_query
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth, manual_candidates, manual_scores
    cfg = read('configs/midnight_intersession_gap_v47.json')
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
    columns = [c for group in cfg['feature_sets']['gap_context'] for c in groups[group]]
    journals = {kind: {wm: {r['session']: r for r in read(
        f'data/processed/{EXP}_midnight_gap_{kind}__gap_context_{wm}_journal.json')}
        for wm in ['W1', 'W2']} for kind in ['baseline', 'blank', 'quality', 'values']}
    originals = {wm: {r['session']: r for r in read(
        f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')}
        for wm in ['W1', 'W2']}
    controls = 0
    for wm in ['W1', 'W2']:
        assert set(journals['baseline'][wm]) == set(originals[wm])
        for sid, r in journals['baseline'][wm].items():
            old = originals[wm][sid]
            for field in ['hod_zone', 'lod_zone', 'width_cap', 'state_probabilities', 'predictive_rectangle_mass']:
                assert np.array_equal(r.get(field), old.get(field)), (wm, sid, field, '022 baseline')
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
                    assert stored['intersession_gap_mode'] == kind
                    assert stored['intersession_gap_context_available'] == bool(data[i]['features'][FIELDS[0]] == 1)
                    assert stored['intersession_gap_is_official_settlement'] is False
                    assert stored['intersession_gap_receipts_certified'] is False
                    count += 1
            print('intersession gap replay', kind, count, flush=True)
    assert count == 9270 and controls == 3102
    result = dict(experiment_id=EXP, matched_outputs_recomputed=count, baseline022_exact_rows=controls,
        max_rectangle_mass_error=maximum_error, holdout_price_rows_read=0,
        disclosure='Forest fitting and source labels shared; quality/missingness masks, feature source selection/arithmetic and Scott candidate/CDF checks reconstructed independently')
    (ROOT/f'results/{EXP}_GAP_VERIFICATION.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
