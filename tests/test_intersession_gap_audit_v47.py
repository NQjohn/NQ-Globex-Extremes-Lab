"""Synthetic tests of independent gap source selection and masks."""
from types import SimpleNamespace
import pandas as pd
import pytest
from scripts.audit_intersession_gap_v47 import FIELDS, reference_features, independent_grid, masked


def fixture():
    start = pd.Timestamp('2024-01-02T23:00Z')
    end = start-pd.Timedelta(hours=1)
    prior = dict(session='2024-01-02', is_open=True, start=end-pd.Timedelta(minutes=10), end=end,
        segments=[(end-pd.Timedelta(minutes=10), end)], verified=True)
    now = dict(session='2024-01-03', is_open=True, start=start, end=start+pd.Timedelta(hours=23),
        segments=[(start, start+pd.Timedelta(hours=23))], verified=True)
    current = dict(session=now['session'], cutoff=start+pd.Timedelta(hours=6), contract='NQH4', atr=10., features={})
    bars = [SimpleNamespace(timestamp=t, available_at=t+pd.Timedelta(minutes=5), contract='NQH4',
        open=120. if t == start else 100., close=100.) for t in [end-pd.Timedelta(minutes=10), end-pd.Timedelta(minutes=5), start]]
    daily = {prior['session']: dict(session=prior['session'], mode='globex_open', end=end,
        training_valid=True, contract='NQH4')}
    return current, [prior, now], bars, daily


def test_boundary_math_and_scale():
    current, calendar, bars, daily = fixture()
    f, meta = reference_features(current, calendar, bars, daily)
    assert list(f.values()) == [1., 1., 2.]
    assert meta['intersession_gap_prior_session'] == '2024-01-02'
    assert meta['intersession_gap_source_latest'] <= current['cutoff']
    current['atr'] = 20.
    assert reference_features(current, calendar, bars, daily)[0][FIELDS[2]] == 1.


def test_no_last_good_backfill():
    current, calendar, bars, daily = fixture()
    older = {**calendar[0], 'session': '2024-01-01', 'end': calendar[0]['end']-pd.Timedelta(days=1)}
    calendar.insert(0, older)
    daily[older['session']] = {**daily['2024-01-02'], 'session': older['session'], 'end': older['end']}
    daily['2024-01-02']['training_valid'] = False
    f, meta = reference_features(current, calendar, bars, daily)
    assert f[FIELDS[0]] == 0 and f[FIELDS[1]] == 1
    assert meta['intersession_gap_prior_session'] == '2024-01-02'
    assert meta['intersession_gap_reason'] == 'prior_training_invalid'


def test_roll_and_missing_boundary_not_filled():
    current, calendar, bars, daily = fixture()
    current['contract'] = 'NQM4'
    assert reference_features(current, calendar, bars, daily)[1]['intersession_gap_reason'] == 'contract_mismatch'
    current['contract'] = 'NQH4'
    f, m = reference_features(current, calendar, bars[1:], daily)
    assert f[FIELDS[0]] == 0 and m['intersession_gap_reason'] == 'prior_grid_incomplete'


def test_future_post_end_poison_and_open_cutoff():
    current, calendar, bars, daily = fixture()
    before = reference_features(current, calendar, bars, daily)
    bars.append(SimpleNamespace(timestamp=calendar[0]['end'], available_at=calendar[0]['end']+pd.Timedelta(minutes=5),
        contract='NQH4', open=float('nan'), close=float('nan')))
    assert reference_features(current, calendar, bars, daily) == before
    current['cutoff'] = calendar[1]['start']
    f, meta = reference_features(current, calendar, bars, daily)
    assert f[FIELDS[0]] == 0 and f[FIELDS[1]] == 1
    assert meta['intersession_gap_reason'] == 'current_open_bar_missing_or_duplicate'


def test_duplicate_and_delayed_boundary_invalid():
    current, calendar, bars, daily = fixture()
    assert reference_features(current, calendar, bars+[bars[0]], daily)[1]['intersession_gap_reason'] == 'prior_duplicate_or_unexpected'
    bars[-1].available_at += pd.Timedelta(seconds=1)
    assert reference_features(current, calendar, bars, daily)[1]['intersession_gap_reason'] == 'current_availability_invalid'


def test_segment_grid_ignores_internal_pause():
    a = pd.Timestamp('2024-01-01T00:00Z')
    row = dict(segments=[(a, a+pd.Timedelta(minutes=10)), (a+pd.Timedelta(minutes=20), a+pd.Timedelta(minutes=25))])
    assert independent_grid(row) == [a, a+pd.Timedelta(minutes=5), a+pd.Timedelta(minutes=20)]


def test_masks_preserve_quality_and_missingness():
    row = dict(features=dict(zip(FIELDS, [1., 49., -2.])))
    quality = masked(row, 'quality')
    assert list(quality['features'].values()) == [1., 49., 0.]
    assert list(row['features'].values()) == [1., 49., -2.]
    row['features'][FIELDS[2]] = None
    assert masked(row, 'quality')['features'][FIELDS[2]] is None
    assert all(masked(row, 'blank')['features'][f] is None for f in FIELDS)


def test_arrow_representation_roundtrip_preserves_exact_instants(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    current, calendar, bars, daily = fixture()
    original = reference_features(current, calendar, bars, daily)
    frame = pd.DataFrame([vars(r) for r in bars])
    for column in ['timestamp', 'available_at']:
        frame[column] = frame[column].astype('datetime64[ns, UTC]')
    path = tmp_path/'synthetic_bars.parquet'
    pq.write_table(pa.Table.from_pandas(frame, preserve_index=False), path)
    actual = pq.ParquetFile(path).read().to_pandas()
    records = [SimpleNamespace(**r) for r in actual.to_dict('records')]
    assert reference_features(current, calendar, records, daily) == original
    # A different datetime resolution representing exactly the same instant is
    # acceptable; this does not authorize moving a timestamp onto the grid.
    for column in ['timestamp', 'available_at']:
        actual[column] = actual[column].astype('datetime64[us, UTC]')
    records = [SimpleNamespace(**r) for r in actual.to_dict('records')]
    assert reference_features(current, calendar, records, daily) == original


def test_one_nanosecond_off_grid_is_rejected():
    current, calendar, bars, daily = fixture()
    bars[0].timestamp += pd.Timedelta(nanoseconds=1)
    f, meta = reference_features(current, calendar, bars, daily)
    assert f[FIELDS[0]] == 0
    assert meta['intersession_gap_reason'] == 'prior_duplicate_or_unexpected'
