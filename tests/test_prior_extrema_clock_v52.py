"""Synthetic only: never open project market caches or generate real features."""
import copy
import json
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import scripts.build_prior_extrema_clock_v52 as builder
from src.data.cme_calendar import expected_grid
from src.features.prior_extrema_clock_v52 import (
    COLUMNS, SOURCE_COLUMNS, missing_features, make_extrema_profile, features_at, augment_rows,
)


def calendar(day='2022-01-03', pause=False, close='17:00', verified=True):
    date = pd.Timestamp(day)
    start = (date - pd.Timedelta(days=1) + pd.Timedelta(hours=18)).tz_localize('America/New_York').tz_convert('UTC')
    end = pd.Timestamp(day + ' ' + close, tz='America/New_York').tz_convert('UTC')
    segments = [(start, end)]
    if pause:
        segments = [(start, pd.Timestamp(day + ' 16:15', tz='America/New_York').tz_convert('UTC')),
                    (pd.Timestamp(day + ' 16:30', tz='America/New_York').tz_convert('UTC'), end)]
    return dict(session=day, start=start, end=end, segments=segments, is_open=True, verified=verified)


def snapshot(c, **updates):
    result = dict(session=c['session'], mode='globex_open', contract='NQ_A', end=c['end'], cutoff=c['start'],
                  training_valid=True, valid=True, hod=111., lod=89., atr=10.,
                  feature_source_latest=c['start'], features={'old': 3.})
    result.update(updates)
    return result


def bars(c):
    grid = expected_grid(c)
    return pd.DataFrame(dict(timestamp=grid, available_at=grid + pd.Timedelta(minutes=5),
                             contract='NQ_A', open=100., high=101., low=99., close=100.))


def distinctive(c):
    d = bars(c)
    d.loc[[21, 40], 'high'] = 150.
    d.loc[[60, 120], 'low'] = 50.
    return d


def test_exact_first_ties_and_midpoint_bar_rank_only():
    c = calendar()
    d = distinctive(c)
    profile = make_extrema_profile(d.sample(frac=1, random_state=7), c, snapshot(c))
    assert profile['available'] and profile['reason'] is None
    assert profile['expected_bars'] == profile['observed_bars'] == 276
    assert profile['features'] == dict(zip(COLUMNS, [1., 21.5 / 276, 60.5 / 276]))
    assert profile['high_bar_start'] == d.iloc[21].timestamp
    assert profile['low_bar_start'] == d.iloc[60].timestamp
    assert profile['high_tie_bars'] == profile['low_tie_bars'] == 2
    assert profile['source_latest'] == profile['available_at'] == c['end']
    assert not {'high', 'low', 'open', 'close'} & profile.keys()


def test_flat_session_has_first_tie_phases_without_zero_or_rv_rule():
    c = calendar()
    d = bars(c)
    d[['open', 'high', 'low', 'close']] = 100.
    p = make_extrema_profile(d, c, snapshot(c))
    assert p['available'] and p['features'] == dict(zip(COLUMNS, [1., .5 / 276, .5 / 276]))
    assert p['high_tie_bars'] == p['low_tie_bars'] == 276


def test_historical_pause_not_in_denominator_or_extrema():
    c = calendar('2020-01-06', pause=True)
    d = bars(c)
    after_pause = pd.Timestamp('2020-01-06 16:30', tz='America/New_York').tz_convert('UTC')
    d.loc[d.timestamp == after_pause, 'high'] = 150.
    poison = d.iloc[[0]].copy()
    poison['timestamp'] = c['segments'][0][1]
    poison['available_at'] = poison.timestamp + pd.Timedelta(minutes=5)
    poison[['open', 'high', 'low', 'close']] = np.nan
    p = make_extrema_profile(pd.concat([d, poison, poison], ignore_index=True), c, snapshot(c))
    assert p['available'] and p['ignored_pause_bars'] == 2 and p['outside_bars'] == 0
    assert p['expected_bars'] == 273 and p['high_bar_index'] == 267
    assert p['features'][COLUMNS[1]] == 267.5 / 273


@pytest.mark.parametrize('day', ['2022-03-14', '2022-11-07'])
def test_dst_and_early_close_use_actual_active_grid(day):
    c = calendar(day)
    p = make_extrema_profile(distinctive(c), c, snapshot(c))
    assert p['features'][COLUMNS[1]] == 21.5 / 276
    short = calendar('2024-11-29', close='13:15', verified=False)
    d = bars(short)
    d.loc[d.index[-1], 'high'] = 150.
    p = make_extrema_profile(d, short, snapshot(short))
    assert p['available'] and not p['calendar_verified'] and p['expected_bars'] == 231
    assert p['features'][COLUMNS[1]] == 230.5 / 231


def test_arrow_microseconds_and_timezone_metadata_do_not_change_grid(tmp_path):
    c = calendar()
    d = distinctive(c)
    path = tmp_path / 'synthetic.parquet'
    table = pa.Table.from_pandas(d, preserve_index=False)
    schema = pa.schema([pa.field(f.name, pa.timestamp('us', tz='UTC')) if f.name in ['timestamp', 'available_at'] else f for f in table.schema])
    pq.write_table(table.cast(schema), path)
    source = builder.preflight_source(path)
    converted = source.read(columns=SOURCE_COLUMNS).to_pandas()
    converted['timestamp'] = converted.timestamp.dt.tz_convert('America/New_York')
    assert make_extrema_profile(converted, c, snapshot(c)) == make_extrema_profile(d, c, snapshot(c))


@pytest.mark.parametrize('failure,reason', [
    ('missing', 'prior_grid_incomplete'), ('duplicate', 'prior_duplicate_source_bars'),
    ('extra', 'prior_unexpected_source_bars'), ('availability', 'prior_bar_availability_invalid'),
    ('price_nan', 'prior_prices_invalid'), ('price_zero', 'prior_prices_invalid'),
    ('incoherent', 'prior_OHLC_incoherent'), ('nanosecond', 'prior_unexpected_source_bars'),
])
def test_invalid_prior_source_is_missing_not_fabricated_zero(failure, reason):
    c = calendar()
    d = distinctive(c)
    if failure == 'missing':
        d = d.iloc[1:]
    elif failure == 'duplicate':
        d = pd.concat([d, d.iloc[[0]]], ignore_index=True)
    elif failure in ['extra', 'nanosecond']:
        extra = d.iloc[[0]].copy()
        delta = pd.Timedelta(minutes=1) if failure == 'extra' else pd.Timedelta(nanoseconds=1)
        extra['timestamp'] += delta
        extra['available_at'] += delta
        d = pd.concat([d, extra], ignore_index=True)
    elif failure == 'availability':
        d.loc[d.index[0], 'available_at'] += pd.Timedelta(minutes=1)
    elif failure == 'price_nan':
        d.loc[d.index[0], 'high'] = np.nan
    elif failure == 'price_zero':
        d.loc[d.index[0], 'low'] = 0.
    else:
        d.loc[d.index[0], 'high'] = 99.
    p = make_extrema_profile(d, c, snapshot(c))
    assert not p['available'] and p['reason'] == reason and p['features'] == missing_features()


def test_actual_previous_calendar_session_selected_before_quality_no_backfill():
    older = calendar('2022-01-07')
    prior = calendar('2022-01-10')
    current = calendar('2022-01-11')
    good = make_extrema_profile(distinctive(older), older, snapshot(older))
    invalid = make_extrema_profile(distinctive(prior), prior, snapshot(prior, training_valid=False))
    query = snapshot(current, mode='midnight', cutoff=pd.Timestamp(current['session'], tz='America/New_York'))
    class Profiles(dict):
        def get(self, key, *args):
            assert key == prior['session'], 'Older good/current/future profile inspected'
            return super().get(key, *args)
    f, meta = features_at(query, [older, prior, current], Profiles({older['session']: good, prior['session']: invalid}))
    assert f == missing_features() and meta['prior_extrema_clock_source_session'] == prior['session']
    assert meta['prior_extrema_clock_reason'] == 'prior_training_invalid'
    f, meta = features_at(query, [older, prior, current], Profiles({older['session']: good}))
    assert f == missing_features() and meta['prior_extrema_clock_reason'] == 'prior_profile_missing'


def test_same_contract_roll_guard_never_searches_older_matching_contract():
    older, prior, current = [calendar(day) for day in ['2022-01-07', '2022-01-10', '2022-01-11']]
    profiles = {c['session']: make_extrema_profile(distinctive(c), c, snapshot(c)) for c in [older, prior]}
    profiles[older['session']]['contract'] = 'NQ_B'
    f, meta = features_at(snapshot(current, contract='NQ_B'), [older, prior, current], profiles)
    assert f == missing_features() and meta['prior_extrema_clock_source_session'] == prior['session']
    assert meta['prior_extrema_clock_reason'] == 'prior_contract_mismatch'


def test_weekend_closed_calendar_and_future_profile_poison():
    prior, current = calendar('2022-03-11'), calendar('2022-03-14')
    closed = {**calendar('2022-03-12'), 'is_open': False}
    p = make_extrema_profile(distinctive(prior), prior, snapshot(prior))
    class Profiles(dict):
        def get(self, key, *args):
            assert key == prior['session'], 'Future or closed profile accessed'
            return super().get(key, *args)
    query = snapshot(current, mode='midnight', cutoff=pd.Timestamp(current['session'], tz='America/New_York'))
    a, am = features_at(query, [prior, closed, current], Profiles({prior['session']: p}))
    poisoned = {**query, 'hod': object(), 'lod': object(), 'future_hod': object(), 'atr': None, 'valid': False, 'training_valid': False}
    b, bm = features_at(poisoned, [prior, closed, current], Profiles({prior['session']: p}))
    assert a == b and am == bm and a[COLUMNS[0]] == 1.


def test_prior_label_values_not_read_and_late_source_poison_excluded():
    c = calendar()
    d = distinctive(c)
    class Snapshot(dict):
        def __getitem__(self, key):
            assert key in {'session', 'mode', 'end'}, 'Prior outcome value accessed'
            return super().__getitem__(key)
        def get(self, key, *args):
            assert key in {'contract', 'training_valid'}, 'Prior outcome value accessed'
            return super().get(key, *args)
    source = Snapshot(snapshot(c))
    baseline = make_extrema_profile(d, c, source)
    late = d.iloc[[-1]].copy()
    late['available_at'] += pd.Timedelta(hours=1)
    late[['open', 'high', 'low', 'close']] = np.nan
    future = late.copy()
    future['timestamp'] = c['end']
    assert make_extrema_profile(pd.concat([d, late, future], ignore_index=True), c, source) == baseline


def test_profile_own_availability_fence_and_publication_bounds():
    prior, current = calendar('2022-01-03'), calendar('2022-01-04')
    p = make_extrema_profile(distinctive(prior), prior, snapshot(prior))
    bad = {**p, 'source_latest': prior['end'] + pd.Timedelta(minutes=5)}
    with pytest.raises(ValueError, match='Future prior'):
        features_at(snapshot(current), [prior, current], {prior['session']: bad})
    final = calendar('2025-01-01')
    with pytest.raises(ValueError, match='Final reserve'):
        features_at(snapshot(final), [], {})
    with pytest.raises(ValueError, match='Timezone-aware'):
        features_at({**snapshot(current), 'cutoff': pd.Timestamp('2022-01-04')}, [], {})


def test_legacy_rows_quality_and_both_modes_preserved_without_extra_source_fields():
    prior, current = calendar('2022-01-03'), calendar('2022-01-04')
    rows = []
    for c in [prior, current]:
        for mode in ['globex_open', 'midnight']:
            cutoff = c['start'] if mode == 'globex_open' else pd.Timestamp(c['session'], tz='America/New_York')
            rows.append(snapshot(c, mode=mode, cutoff=cutoff))
    rows[-1].update(training_valid=False, valid=False, hod=None, lod=None)
    old = copy.deepcopy(rows)
    d = pd.concat([distinctive(prior), distinctive(current)], ignore_index=True)
    d['volume'] = 'unused volume poison'
    d['future_hod'] = 'unused target poison'
    output, audit = builder.reconstruct(rows, d, [prior, current])
    assert rows == old and len(output) == len(rows) == 4
    for before, after in zip(old, output):
        for key, value in before.items():
            if key == 'features':
                assert all(after[key][k] == v for k, v in value.items())
            else:
                assert after[key] == value
    assert output[-1]['features'][COLUMNS[0]] == 1.
    assert output[-1]['prior_extrema_clock_source_end'] <= output[-1]['cutoff']
    assert audit['legacy_rows_and_values_preserved'] and audit['latest_calendar_selection_before_quality']
    assert all(audit['availability_by_mode'][mode]['rows'] == 2 for mode in ['globex_open', 'midnight'])
    with pytest.raises(AssertionError, match='Already augmented'):
        augment_rows(output, [prior, current], {})


def test_final_footer_fence_and_missing_statistics_precede_price_decode(tmp_path):
    final = tmp_path / 'final.parquet'
    pq.write_table(pa.Table.from_pandas(bars(calendar('2025-01-01'))), final)
    with pytest.raises(ValueError, match='Final reserve'):
        builder.preflight_source(final)
    no_stats = tmp_path / 'no_stats.parquet'
    pq.write_table(pa.Table.from_pandas(bars(calendar())), no_stats, write_statistics=False)
    with pytest.raises(ValueError, match='footer statistics'):
        builder.preflight_source(no_stats)


def test_builder_requires_frozen_code_before_any_source_read(monkeypatch):
    actual_guard = builder.verify_phase_a_freeze
    monkeypatch.setattr(sys, 'argv', ['builder', '--phase-a-freeze', 'a' * 40])
    def guard(commit):
        raise ValueError('Synthetic Phase-A guard')
    def forbidden(*args, **kwargs):
        raise AssertionError('Source accessed before Phase-A gate')
    monkeypatch.setattr(builder, 'verify_phase_a_freeze', guard)
    monkeypatch.setattr(builder, 'read', forbidden)
    monkeypatch.setattr(builder, 'preflight_source', forbidden)
    with pytest.raises(ValueError, match='Phase-A guard'):
        builder.main()
    with pytest.raises(ValueError, match='full Phase-A'):
        actual_guard('HEAD')


def test_immutable_writes_and_pre2025_reconstruct_guard(tmp_path, monkeypatch):
    monkeypatch.setattr(builder, 'ROOT', tmp_path)
    builder.immutable_json('synthetic.json', {'features': missing_features()})
    raw = (tmp_path / 'synthetic.json').read_bytes()
    builder.immutable_json('synthetic.json', {'features': missing_features()})
    assert (tmp_path / 'synthetic.json').read_bytes() == raw
    with pytest.raises(AssertionError, match='Immutable rebuild'):
        builder.immutable_json('synthetic.json', {})
    assert json.loads(raw)['features'] == missing_features()
    with pytest.raises(ValueError, match='Final reserve'):
        builder.reconstruct([], bars(calendar('2025-01-01')), [])


@pytest.mark.parametrize('change,accepted', [
    ('metadata_LF', True),
    ('calendar_CRLF', True), ('calendar_value', False), ('calendar_bare_CR', False),
    ('calendar_space', False), ('calendar_quote_only', False),
    ('code_CRLF', False), ('protocol_CRLF', False), ('groups_CRLF', True),
    ('groups_value', False), ('groups_space_only', False), ('groups_bare_CR', False),
])
def test_freeze_line_endings_exception_is_only_two_declared_metadata_files(tmp_path, monkeypatch, change, accepted):
    monkeypatch.setattr(builder, 'ROOT', tmp_path)
    monkeypatch.setattr(builder, 'CODE_FILES', ['helper.py'])
    monkeypatch.setattr(builder, 'PROTOCOL', 'protocol.md')
    monkeypatch.setattr(builder, 'PARENT_GROUPS', 'groups.json')
    frozen = {'helper.py': b'pass\n', 'protocol.md': b'Frozen protocol\n',
              'groups.json': b'{"group": ["x"]}\n',
              builder.CALENDAR: b'session,verified\n2022-01-03,True\n'}
    for name, raw in frozen.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    calendar_path = tmp_path / builder.CALENDAR
    if change == 'metadata_LF':
        pass
    elif change == 'calendar_CRLF':
        calendar_path.write_bytes(frozen[builder.CALENDAR].replace(b'\n', b'\r\n'))
    elif change == 'calendar_value':
        calendar_path.write_bytes(frozen[builder.CALENDAR].replace(b'True', b'False'))
    elif change == 'calendar_bare_CR':
        calendar_path.write_bytes(frozen[builder.CALENDAR].replace(b'\n', b'\r'))
    elif change == 'calendar_space':
        calendar_path.write_bytes(frozen[builder.CALENDAR].replace(b'True', b' True'))
    elif change == 'calendar_quote_only':
        # Parsed cells agree, but quote normalization is NOT authorized.
        calendar_path.write_bytes(frozen[builder.CALENDAR].replace(b'True', b'"True"'))
    elif change == 'groups_value':
        (tmp_path / 'groups.json').write_bytes(frozen['groups.json'].replace(b'"x"', b'"y"'))
    elif change == 'groups_space_only':
        # JSON semantic equivalence alone cannot authorize different bytes.
        (tmp_path / 'groups.json').write_bytes(frozen['groups.json'].replace(b': ', b':  '))
    elif change == 'groups_bare_CR':
        (tmp_path / 'groups.json').write_bytes(frozen['groups.json'].replace(b'\n', b'\r'))
    else:
        name = {'code_CRLF': 'helper.py', 'protocol_CRLF': 'protocol.md', 'groups_CRLF': 'groups.json'}[change]
        (tmp_path / name).write_bytes(frozen[name].replace(b'\n', b'\r\n'))
    def git_blob(command, cwd):
        assert command[:2] == ['git', 'show'] and cwd == tmp_path
        return frozen[command[2].split(':', 1)[1]]
    monkeypatch.setattr(builder.subprocess, 'check_output', git_blob)
    if accepted:
        transport = builder.verify_phase_a_freeze('a' * 40)
        assert set(transport) == {builder.CALENDAR, builder.PARENT_GROUPS}
        assert all(record['CRLF_to_LF_bytes_equal'] and record['parsed_contents_exact'] for record in transport.values())
        assert all(len(record['git_blob_sha256']) == len(record['working_file_sha256']) == 64 for record in transport.values())
    else:
        with pytest.raises(ValueError, match='Phase-A frozen artifact differs'):
            builder.verify_phase_a_freeze('a' * 40)
