"""Synthetic CLOSE paths and metadata only; never read a real market cache."""
from copy import deepcopy
import json
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import scripts.build_close_drawdown_v53 as builder
from src.features.close_drawdown_v53 import COLUMNS, SOURCE_COLUMNS, close_drawdown_features, missing_features


def current(day='2022-01-04', **updates):
    cut = pd.Timestamp(day, tz='America/New_York')
    row = dict(session=day, mode='midnight', cutoff=cut, end=cut + pd.Timedelta(hours=17),
               contract='NQ_SYNTHETIC', atr=10., anchor=100., valid=True, training_valid=True,
               hod=111., lod=89., future_hod=111., future_lod=89.,
               feature_source_latest=cut, features={'old': 3.})
    row.update(updates)
    return row


def bars(row=None, closes=None):
    row = current() if row is None else row
    cut = row['cutoff']
    grid = pd.date_range(cut - pd.Timedelta(hours=6), periods=72, freq='5min')
    values = np.asarray([100., 110., 100., 90., 100.] + [100.] * 67) if closes is None else np.asarray(closes)
    return pd.DataFrame(dict(timestamp=grid, available_at=grid + pd.Timedelta(minutes=5),
                             contract=row['contract'], close=values))


class PoisonClose:
    def __float__(self):
        raise AssertionError('Unadmitted close converted')


def test_exact_close_only_excursions_and_provenance():
    row = current()
    d = bars(row)
    d['open'] = 'not decoded or prepended'
    d['high'] = d['low'] = d['volume'] = 'unused poison'
    f, meta = close_drawdown_features(d.sample(frac=1, random_state=4), row)
    assert f == dict(zip(COLUMNS, [1., 2., 1.]))
    assert meta['close_drawdown_source_latest'] == meta['close_drawdown_available_at'] == row['cutoff']
    assert meta['close_drawdown_grid_start'] == d.iloc[0].timestamp
    assert meta['close_drawdown_grid_end'] == d.iloc[-1].timestamp == row['cutoff'] - pd.Timedelta(minutes=5)
    assert meta['close_drawdown_contract'] == row['contract']
    assert meta['close_drawdown_bar_count'] == 72 and meta['close_drawdown_grid_complete'] is True
    assert meta['close_drawdown_reason'] is None


@pytest.mark.parametrize('kind', ['flat', 'rising', 'falling', 'reversed', 'random'])
def test_running_extrema_equal_all_ordered_pairs_and_range_identity(kind):
    if kind == 'flat':
        values = np.full(72, 100.)
    elif kind == 'rising':
        values = np.arange(100., 172.)
    elif kind == 'falling':
        values = np.arange(171., 99., -1.)
    elif kind == 'reversed':
        values = bars().close.to_numpy()[::-1]
    else:
        values = 100. + np.random.default_rng(73).normal(size=72).cumsum()
    f, _ = close_drawdown_features(bars(closes=values), current())
    down = max(values[i] - values[j] for i in range(72) for j in range(i, 72)) / 10.
    up = max(values[j] - values[i] for i in range(72) for j in range(i, 72)) / 10.
    assert f == dict(zip(COLUMNS, [1., down, up]))
    assert max(down, up) == (values.max() - values.min()) / 10.
    if kind == 'flat':
        assert down == up == 0.
    if kind == 'rising':
        assert down == 0. and up == 7.1
    if kind == 'falling':
        assert down == 7.1 and up == 0.
    if kind == 'reversed':
        assert down == 1. and up == 2.


@pytest.mark.parametrize('day', ['2022-03-14', '2022-11-07'])
def test_dst_and_arrow_microseconds_exact_instant_grid(tmp_path, day):
    row = current(day)
    d = bars(row)
    table = pa.Table.from_pandas(d, preserve_index=False)
    schema = pa.schema([pa.field(f.name, pa.timestamp('us', tz='UTC')) if f.name in ['timestamp', 'available_at'] else f for f in table.schema])
    path = tmp_path / 'synthetic.parquet'
    pq.write_table(table.cast(schema), path)
    source = builder.preflight_source(path)
    converted = source.read(columns=SOURCE_COLUMNS).to_pandas()
    assert close_drawdown_features(converted, row) == close_drawdown_features(d, row)


def test_future_midnight_bar_late_duplicate_foreign_and_outside_closes_unread():
    row = current()
    d = bars(row)
    pieces = [d]
    for kind in ['midnight', 'late', 'foreign', 'before']:
        x = d.iloc[[-1]].copy()
        x['close'] = pd.Series([PoisonClose()], index=x.index, dtype=object)
        if kind == 'midnight':
            x['timestamp'] = row['cutoff']
            x['available_at'] = row['cutoff'] + pd.Timedelta(minutes=5)
        elif kind == 'late':
            x['available_at'] = row['cutoff'] + pd.Timedelta(minutes=1)
        elif kind == 'foreign':
            x['contract'] = 'NQ_OTHER'
        else:
            x['timestamp'] = row['cutoff'] - pd.Timedelta(hours=6, minutes=5)
            x['available_at'] = x.timestamp + pd.Timedelta(minutes=5)
        pieces.append(x)
    assert close_drawdown_features(pd.concat(pieces, ignore_index=True), row) == close_drawdown_features(d, row)


@pytest.mark.parametrize('failure,reason', [
    ('missing', 'incomplete_or_non_grid_prefix'), ('duplicate', 'duplicate_source_bars'),
    ('extra', 'incomplete_or_non_grid_prefix'), ('nanosecond', 'incomplete_or_non_grid_prefix'),
    ('late', 'incomplete_or_non_grid_prefix'), ('early_available', 'availability_not_barend'),
    ('nan', 'invalid_close_prices'), ('zero', 'invalid_close_prices'), ('negative', 'invalid_close_prices'),
])
def test_admission_failures_are_missing_not_zero_or_repaired(failure, reason):
    row = current()
    d = bars(row)
    if failure == 'missing':
        d = d.iloc[1:]
    elif failure == 'duplicate':
        d = pd.concat([d, d.iloc[[0]]], ignore_index=True)
    elif failure in ['extra', 'nanosecond']:
        extra = d.iloc[[0]].copy()
        delta = pd.Timedelta(minutes=1) if failure == 'extra' else pd.Timedelta(nanoseconds=1)
        extra['timestamp'] += delta
        extra['available_at'] += delta
        extra['close'] = pd.Series([PoisonClose()], index=extra.index, dtype=object)
        d = pd.concat([d, extra], ignore_index=True)
    elif failure == 'late':
        d.loc[d.index[-1], 'available_at'] += pd.Timedelta(minutes=1)
    elif failure == 'early_available':
        d.loc[d.index[0], 'available_at'] -= pd.Timedelta(minutes=1)
    else:
        d.loc[d.index[0], 'close'] = {'nan': np.nan, 'zero': 0., 'negative': -1.}[failure]
    f, meta = close_drawdown_features(d, row)
    assert f == missing_features() and meta['close_drawdown_reason'] == reason


@pytest.mark.parametrize('atr', [None, 0., -1., np.nan, np.inf, True])
def test_invalid_original_atr_precedes_source_close_access(atr):
    d = bars()
    d['close'] = [PoisonClose() for _ in range(72)]
    f, meta = close_drawdown_features(d, current(atr=atr))
    assert f == missing_features() and meta['close_drawdown_reason'] == 'invalid_original_ATR'
    assert meta['close_drawdown_bar_count'] is None


def test_numerical_overflow_not_clipped_and_known_zeros_stay_known():
    f, meta = close_drawdown_features(bars(), current(atr=1e-308))
    assert f == missing_features() and meta['close_drawdown_reason'] == 'nonfinite_normalized_excursion'
    f, _ = close_drawdown_features(bars(closes=[100.] * 72), current())
    assert f == dict(zip(COLUMNS, [1., 0., 0.]))


def test_current_labels_validity_and_future_fields_do_not_gate_context():
    row = current()
    class Snapshot(dict):
        def __getitem__(self, key):
            assert key in {'cutoff', 'session', 'mode'}, 'Current outcome/quality accessed'
            return super().__getitem__(key)
        def get(self, key, *args):
            assert key in {'contract', 'atr'}, 'Current outcome/quality accessed'
            return super().get(key, *args)
    poison = Snapshot({**row, 'valid': False, 'training_valid': False, 'hod': PoisonClose(),
                       'lod': PoisonClose(), 'future_hod': PoisonClose(), 'future_lod': PoisonClose()})
    assert close_drawdown_features(bars(), poison) == close_drawdown_features(bars(), row)


def test_globex_missing_no_older_path_and_cutoff_guards():
    row = current(mode='globex_open', cutoff=pd.Timestamp('2022-01-03T18:00', tz='America/New_York'))
    d = bars()
    d['close'] = [PoisonClose() for _ in range(72)]
    f, meta = close_drawdown_features(d, row)
    assert f == missing_features() and meta['close_drawdown_grid_start'] is None
    assert meta['close_drawdown_reason'] == 'not_midnight'
    f, meta = close_drawdown_features(bars().iloc[:0], current())
    assert f == missing_features() and meta['close_drawdown_bar_count'] == 0
    with pytest.raises(ValueError, match='Midnight NY'):
        close_drawdown_features(bars(), current(cutoff=current()['cutoff'] + pd.Timedelta(minutes=5)))
    with pytest.raises(ValueError, match='Timezone-aware'):
        close_drawdown_features(bars(), current(cutoff=pd.Timestamp('2022-01-04')))
    with pytest.raises(ValueError, match='Final reserve'):
        close_drawdown_features(bars(), current('2025-01-01'))


def test_builder_preserves_every_legacy_field_row_order_and_flag():
    rows = []
    for day in ['2022-01-04', '2022-01-05']:
        rows.extend([current(day, mode='globex_open', cutoff=pd.Timestamp(day, tz='America/New_York') - pd.Timedelta(hours=6)),
                     current(day)])
    rows[-1].update(valid=False, training_valid=False, hod=None, lod=None)
    old = deepcopy(rows)
    d = pd.concat([bars(current(day)) for day in ['2022-01-04', '2022-01-05']], ignore_index=True)
    d['high'] = d['volume'] = 'unused source column'
    output, counts = builder.reconstruct(rows, d)
    assert rows == old and len(output) == 4
    for before, after in zip(old, output):
        for key, value in before.items():
            assert all(after[key][k] == v for k, v in value.items()) if key == 'features' else after[key] == value
    assert counts['globex_open']['available'] == 0 and counts['midnight']['available'] == 2
    assert output[-1]['features'][COLUMNS[0]] == 1. and output[-1]['hod'] is None
    with pytest.raises(ValueError, match='Already augmented'):
        builder.reconstruct(output, d)


def test_all_row_groups_footer_fenced_before_price_decode(tmp_path):
    valid = bars(current('2024-12-31'))
    final = bars(current('2025-01-01'))
    path = tmp_path / 'synthetic-final.parquet'
    pq.write_table(pa.Table.from_pandas(pd.concat([valid, final], ignore_index=True)), path, row_group_size=72)
    with pytest.raises(ValueError, match='Final reserve'):
        builder.preflight_source(path)
    no_stats = tmp_path / 'synthetic-no-stats.parquet'
    pq.write_table(pa.Table.from_pandas(valid), no_stats, write_statistics=False)
    with pytest.raises(ValueError, match='footer statistics'):
        builder.preflight_source(no_stats)
    with pytest.raises(ValueError, match='Final reserve'):
        builder.reconstruct([], final)


def test_main_freeze_guard_precedes_real_source_io(monkeypatch):
    actual = builder.verify_phase_a_freeze
    monkeypatch.setattr(sys, 'argv', ['builder', '--phase-a-freeze', 'a' * 40])
    def guard(commit):
        raise ValueError('Synthetic Phase-A gate')
    def forbidden(*args, **kwargs):
        raise AssertionError('Source accessed before freeze')
    monkeypatch.setattr(builder, 'verify_phase_a_freeze', guard)
    monkeypatch.setattr(builder, 'read', forbidden)
    monkeypatch.setattr(builder, 'preflight_source', forbidden)
    with pytest.raises(ValueError, match='Phase-A gate'):
        builder.main()
    with pytest.raises(ValueError, match='full Phase-A'):
        actual('813dead')


@pytest.mark.parametrize('change,accepted', [('groups_CRLF', True), ('groups_value', False),
                                         ('groups_space', False), ('groups_bare_CR', False), ('code_CRLF', False)])
def test_only_parent_groups_metadata_has_narrow_EOL_equivalence(tmp_path, monkeypatch, change, accepted):
    monkeypatch.setattr(builder, 'ROOT', tmp_path)
    monkeypatch.setattr(builder, 'CODE_FILES', ['helper.py'])
    monkeypatch.setattr(builder, 'PROTOCOL', 'protocol.md')
    monkeypatch.setattr(builder, 'PARENT_GROUPS', 'groups.json')
    frozen = {'helper.py': b'pass\n', 'protocol.md': b'Frozen\n', 'groups.json': b'{"g": ["x"]}\n'}
    for name, raw in frozen.items():
        (tmp_path / name).write_bytes(raw)
    if change == 'groups_CRLF':
        (tmp_path / 'groups.json').write_bytes(frozen['groups.json'].replace(b'\n', b'\r\n'))
    elif change == 'groups_value':
        (tmp_path / 'groups.json').write_bytes(frozen['groups.json'].replace(b'"x"', b'"y"'))
    elif change == 'groups_space':
        (tmp_path / 'groups.json').write_bytes(frozen['groups.json'].replace(b': ', b':  '))
    elif change == 'groups_bare_CR':
        (tmp_path / 'groups.json').write_bytes(frozen['groups.json'].replace(b'\n', b'\r'))
    else:
        (tmp_path / 'helper.py').write_bytes(b'pass\r\n')
    monkeypatch.setattr(builder.subprocess, 'check_output', lambda cmd, cwd: frozen[cmd[2].split(':', 1)[1]])
    if accepted:
        transport = builder.verify_phase_a_freeze('a' * 40)
        assert transport['groups.json']['CRLF_to_LF_bytes_equal'] is True
        assert transport['groups.json']['raw_bytes_exact'] is False
    else:
        with pytest.raises(ValueError, match='frozen artifact differs'):
            builder.verify_phase_a_freeze('a' * 40)


def test_immutable_source_writes(tmp_path, monkeypatch):
    monkeypatch.setattr(builder, 'ROOT', tmp_path)
    value = {'features': missing_features()}
    builder.immutable_json('synthetic.json', value)
    raw = (tmp_path / 'synthetic.json').read_bytes()
    builder.immutable_json('synthetic.json', deepcopy(value))
    assert (tmp_path / 'synthetic.json').read_bytes() == raw
    assert json.loads(raw) == value
    with pytest.raises(ValueError, match='Immutable rebuild'):
        builder.immutable_json('synthetic.json', {})
