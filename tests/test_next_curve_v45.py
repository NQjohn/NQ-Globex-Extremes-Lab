"""Synthetic causal/quality tests; never decode licensed prices."""
import math
import pandas as pd
import pytest
from src.features.next_curve_v45 import COLUMNS, VALUE_COLUMNS, curve_features, augment_rows


def fixture():
    start = pd.Timestamp('2024-01-01T23:00Z')  # 18NY
    row = dict(session='2024-01-02', mode='midnight', contract='NQH4',
        cutoff='2024-01-02T05:00Z', atr=10., features={'legacy': 7}, label=None)
    five = []
    native = []
    for minute, gap in [(0, 10.), (10, 20.)]:
        t = start+pd.Timedelta(minutes=minute)
        for symbol, close, volume in [('NQH4', 100., 20), ('NQM4', 100.+gap, 10)]:
            five.append(dict(timestamp=t, available_at=t+pd.Timedelta(minutes=5),
                contract=symbol, last_event=t+pd.Timedelta(seconds=42), close=close, volume=volume))
        native.append(dict(session=row['session'], contract='NQH4', timestamp=t+pd.Timedelta(seconds=40), close=100.))
    return row, pd.DataFrame(five), pd.DataFrame(native), start


def test_partial_physical_scale_and_no_fill():
    row, five, native, start = fixture()
    f, meta = curve_features(row, five, native, start)
    assert f[COLUMNS[0]] == 1 and f[COLUMNS[1]] == 2/71
    assert [f[k] for k in VALUE_COLUMNS[:3]] == [2., 1.5, 1.]
    assert f[VALUE_COLUMNS[3]] == pytest.approx(math.log(.5))
    assert meta['next_curve_aligned_count'] == 2
    assert f[COLUMNS[2]] == (pd.Timestamp(row['cutoff'])-(native.timestamp.max()+pd.Timedelta(seconds=5))).total_seconds()/60
    row['atr'] *= 2
    g, _ = curve_features(row, five, native, start)
    assert [g[k] for k in VALUE_COLUMNS[:3]] == [1., .75, .5]


def test_native_absence_not_zero_filled():
    row, five, native, start = fixture()
    f, meta = curve_features(row, five, native.iloc[:1], start)
    assert meta['next_curve_aligned_count'] == 1 and f[COLUMNS[1]] == 1/71
    assert f[VALUE_COLUMNS[0]] == 1 and f[VALUE_COLUMNS[2]] is None


@pytest.mark.parametrize('column,value,reason', [('close', float('nan'), 'invalid_price'),
    ('close', 0, 'invalid_price'), ('volume', -1, 'invalid_volume'), ('volume', float('inf'), 'invalid_volume')])
def test_invalid_aligned_observation_invalidates_whole_values(column, value, reason):
    row, five, native, start = fixture()
    five[column] = five[column].astype(float)
    five.loc[1, column] = value
    f, meta = curve_features(row, five, native, start)
    assert f[COLUMNS[0]] == 0 and all(f[k] is None for k in VALUE_COLUMNS)
    assert f[COLUMNS[1]] == 2/71 and f[COLUMNS[2]] is not None
    assert meta['next_curve_reason'] == reason


def test_zero_volume_ratio_unknown_only():
    row, five, native, start = fixture()
    five.loc[five.contract == 'NQM4', 'volume'] = 0
    f, _ = curve_features(row, five, native, start)
    assert f[COLUMNS[0]] == 1 and f[VALUE_COLUMNS[0]] == 2 and f[VALUE_COLUMNS[-1]] is None


def test_bad_atr_keeps_metadata():
    row, five, native, start = fixture()
    row['atr'] = None
    f, meta = curve_features(row, five, native, start)
    assert f[COLUMNS[0]] == 0 and f[COLUMNS[1]] == 2/71
    assert all(f[k] is None for k in VALUE_COLUMNS) and meta['next_curve_reason'] == 'invalid_atr'


def test_future_poison_and_midnight_bar_excluded():
    row, five, native, start = fixture()
    expected = curve_features(row, five, native, start)
    poison = five.iloc[[1]].copy()
    poison['timestamp'] = pd.Timestamp(row['cutoff'])
    poison['available_at'] = poison.timestamp+pd.Timedelta(minutes=5)
    poison['last_event'] = poison.timestamp
    poison['contract'] = 'NQM24'  # An alias outside causal domain cannot invalidate.
    poison['close'] = float('nan')
    actual = curve_features(row, pd.concat([five, poison]), native, start)
    assert expected == actual


def test_lag60_excludes_2355_and_accepts_2350():
    row, five, native, start = fixture()
    extra = []
    anchors = []
    for minute in [350, 355]:
        t = start+pd.Timedelta(minutes=minute)
        for c in ['NQH4', 'NQM4']:
            extra.append(dict(timestamp=t, available_at=t+pd.Timedelta(minutes=5), contract=c,
                last_event=t+pd.Timedelta(seconds=299), close=120., volume=1))
        anchors.append(dict(session=row['session'], contract='NQH4', timestamp=t+pd.Timedelta(seconds=295), close=100.))
    f, m = curve_features(row, pd.concat([five, pd.DataFrame(extra)]), pd.concat([native, pd.DataFrame(anchors)]), start)
    assert m['next_curve_aligned_count'] == 3
    assert pd.Timestamp(m['next_curve_source_available_at']) <= pd.Timestamp(row['cutoff'])
    assert f[COLUMNS[2]] == 5.


@pytest.mark.parametrize('kind', ['alias', 'five_duplicate', 'native_duplicate'])
def test_ambiguity_and_duplicates_invalidate(kind):
    row, five, native, start = fixture()
    if kind == 'alias':
        z = five.iloc[[1]].copy(); z['contract'] = 'NQM24'; five = pd.concat([five, z])
    if kind == 'five_duplicate':
        five = pd.concat([five, five.iloc[[1]]])
    if kind == 'native_duplicate':
        native = pd.concat([native, native.iloc[[0]]])
    f, _ = curve_features(row, five, native, start)
    assert f[COLUMNS[0]] == 0 and all(f[k] is None for k in VALUE_COLUMNS)


def test_globex_and_legacy_pure():
    row, five, native, start = fixture()
    row['mode'] = 'globex_open'
    out = augment_rows([row], five, native, {row['session']: start})[0]
    assert out['features'][COLUMNS[0]] == 0 and all(out['features'][k] is None for k in COLUMNS[1:])
    assert row['features'] == {'legacy': 7}
    assert all(out[k] == v for k, v in row.items() if k != 'features')


def test_native_wrong_contract_and_wrong_session_not_anchor():
    row, five, native, start = fixture()
    native['contract'] = 'NQM4'
    f, _ = curve_features(row, five, native, start)
    assert f[COLUMNS[0]] == 0 and f[COLUMNS[1]] == 0


def test_provided_availability_lag_and_source_latest():
    row, five, native, start = fixture()
    cut = pd.Timestamp(row['cutoff'])
    five.loc[:1, 'available_at'] = cut-pd.Timedelta(seconds=30)
    f, m = curve_features(row, five, native, start)
    assert m['next_curve_aligned_count'] == 1 and f[COLUMNS[1]] == 1/71
    five.loc[2:, 'available_at'] = cut-pd.Timedelta(seconds=60)
    _, m = curve_features(row, five, native, start)
    assert pd.Timestamp(m['next_curve_source_available_at']) == cut


@pytest.mark.parametrize('contract', [None, 'ESZ4', ''])
def test_missing_or_invalid_front_contract(contract):
    row, five, native, start = fixture()
    row['contract'] = contract
    f, m = curve_features(row, five, native, start)
    assert f[COLUMNS[0]] == 0 and m['next_curve_reason'] == 'invalid_front_contract'


@pytest.mark.parametrize('index', [0, 1])
def test_last_event_bounds_both_contracts(index):
    row, five, native, start = fixture()
    five.loc[index, 'last_event'] = five.loc[index, 'timestamp']+pd.Timedelta(minutes=5)
    f, m = curve_features(row, five, native, start)
    assert f[COLUMNS[0]] == 0 and m['next_curve_reason'] == 'invalid_last_event'
