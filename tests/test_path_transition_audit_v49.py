"""Synthetic independent path geometry, guards, exact ties and composition."""
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest
from scripts.audit_path_transition_v49 import (INITIAL, independent_blocks, independent_initial,
    independent_future, exact_block, closed_rows_before_quality, independent_scaler,
    independent_neighbor_ids, independent_paths)


def fixture():
    cut = pd.Timestamp('2024-01-02T05:00Z')
    header = dict(session='2024-01-02', contract='NQH4', cutoff=cut, end=cut+pd.Timedelta(minutes=10),
        anchor=100., atr=10., observed=[102., 98.])
    calendar = dict(end=header['end'], segments=[(cut-pd.Timedelta(hours=6), header['end'])])
    records = []
    for i in range(-12, 2):
        t = cut+pd.Timedelta(minutes=5*i)
        o, h, l, c = (99., 102., 98., 100.) if i < 0 else (101., 104., 100., 103.)
        records.append(SimpleNamespace(timestamp=t, available_at=t+pd.Timedelta(minutes=5), contract='NQH4',
            open=o, high=h, low=l, close=c))
    return header, calendar, records


def test_initial_and_joint_fourtuple():
    header, calendar, records = fixture()
    initial = independent_initial(header, records)
    assert [initial[k] for k in ['C', 'U', 'D']] == [.1, .3, .1]
    future = independent_future(header, calendar, records)
    assert [future[0][k] for k in ['G', 'C', 'U', 'D']] == [.1, .2, .3, .1]


def test_calendar_pause_and_duration_signature():
    cut = pd.Timestamp('2020-01-02T05:00Z')
    a = pd.Timestamp('2020-01-02T21:15Z'); b = a+pd.Timedelta(minutes=15)
    calendar = dict(segments=[(cut, a), (b, b+pd.Timedelta(minutes=30))])
    specs = independent_blocks({'cutoff': cut}, calendar)
    assert [s['signature'] for s in specs[-2:]] == ['16:00_15m_gap0m', '16:30_30m_gap15m']


def test_exact_grid_before_price_access_and_one_ns_rejected():
    header, _, records = fixture()
    records[0].timestamp += pd.Timedelta(nanoseconds=1)
    records[0].open = None
    with pytest.raises(ValueError, match='grid'):
        exact_block(header, records, pd.Timestamp(header['cutoff'])-pd.Timedelta(hours=1), header['cutoff'])


def test_closed_guard_and504before_quality():
    cut = pd.Timestamp('2024-01-01T00:00Z')
    rows = []
    for i in range(600):
        end = cut-pd.Timedelta(days=600-i)
        rows.append(SimpleNamespace(header=dict(session=end.strftime('%Y-%m-%d'), end=end), closed_payload=lambda cutoff: {'valid': False}))
    def poison(cutoff):
        raise AssertionError('Unclosed future accessed')
    rows.append(SimpleNamespace(header=dict(session='2024-01-02', end=cut+pd.Timedelta(days=1)), closed_payload=poison))
    selected = closed_rows_before_quality(rows, cut)
    assert len(selected) == 504 and selected[0][0] is rows[96]


def test_exact_boundary_ties_are_all_included_and_canonical():
    x = np.column_stack([np.r_[np.zeros(59), np.ones(3), np.full(58, 2.)], np.zeros(120)])
    ids, nominal, ties = independent_neighbor_ids(x, [0, 0], [1, 1])
    assert nominal == 60 and ties == 3 and np.array_equal(ids, np.arange(62))


def test_nonfinite_distances_rejected():
    with pytest.raises(FloatingPointError):
        independent_neighbor_ids(np.full((60, 2), 1e308), [-1e308, 0], [1, 1])


def test_iqr_boundary_floor():
    x = np.array([[0, 0], [0, 0], [1e-6, 2e-6], [1e-6, 2e-6]])
    _, scale = independent_scaler(x)
    assert scale[0] == 1 and scale[1] == 2e-6


@pytest.mark.parametrize('n,constant', [(60, False), (120, True)])
def test_kn_equals_n_and_constant_states_identity(n, constant):
    header = dict(anchor=1000., atr=1., observed=[1000., 1000.])
    initial = dict(C=0., U=0., D=0.)
    specs = [dict(signature='a')]
    x = np.zeros((n, 2)) if constant else np.arange(n*2).reshape(n, 2)
    y = np.column_stack([np.arange(n)/100, np.zeros(n), np.ones(n), np.ones(n)])
    lib = {(INITIAL, 'a'): dict(x=x, y=y, scale=np.ones(2))}
    a = independent_paths(header, initial, specs, lib, 'independent')
    b = independent_paths(header, initial, specs, lib, 'markov')
    assert a[0].tobytes() == b[0].tobytes() and np.array_equal(a[1], b[1])


def test_jump_explicit_and_excluded_from_next_state():
    header = dict(anchor=1000., atr=1., observed=[1000., 1000.])
    initial = dict(C=0., U=0., D=0.)
    specs = [dict(signature='a'), dict(signature='b')]
    first = dict(x=np.zeros((60, 2)), y=np.tile([10., 0., 0., 0.], (60, 1)), scale=np.ones(2))
    second = dict(x=np.vstack([np.zeros((60, 2)), np.tile([10., 0.], (60, 1))]),
        y=np.vstack([np.tile([0., 0., 0., 0.], (60, 1)), np.tile([100., 0., 0., 0.], (60, 1))]), scale=np.ones(2))
    y, choices, _ = independent_paths(header, initial, specs, {(INITIAL, 'a'): first, ('a', 'b'): second},
        'markov', uniforms=np.zeros((512, 18)))
    assert np.array_equal(y[:, 0], np.full(512, 10.))
    assert np.array_equal(choices[:, 1], np.zeros(512))


def test_whole_simulation_numeric_failure_no_path_drop():
    header = dict(anchor=1., atr=1., observed=[1., 1.])
    lib = {(INITIAL, 'a'): dict(x=np.zeros((60, 2)), y=np.tile([-2., 0., 0., 0.], (60, 1)), scale=np.ones(2))}
    with pytest.raises(FloatingPointError):
        independent_paths(header, dict(C=0., U=0., D=0.), [dict(signature='a')], lib, 'independent')


def test_batched_oracle_matches_scalar_oracle():
    from scripts.audit_path_transition_v49 import batched_independent_paths
    rng = np.random.RandomState(7); n = 120
    header = dict(anchor=1000., atr=10., observed=[1002., 998.])
    initial = dict(C=.01, U=.1, D=.1)
    specs = [dict(signature='a'), dict(signature='b')]
    lib = {}
    for pair in [(INITIAL, 'a'), ('a', 'b')]:
        c = rng.normal(0, .05, n)
        y = np.column_stack([rng.normal(0, .01, n), c, np.maximum(c, 0)+.1, np.maximum(-c, 0)+.1])
        lib[pair] = dict(x=rng.normal(size=(n, 2)), y=y, scale=np.ones(2))
    for kind in ['independent', 'markov']:
        a = independent_paths(header, initial, specs, lib, kind)
        b = batched_independent_paths(header, initial, specs, lib, kind)
        assert a[0].tobytes() == b[0].tobytes() and np.array_equal(a[1], b[1])


def test_guard_before_private_payload_and_full_horizon():
    from scripts.audit_path_transition_v49 import guarded_future, template_valid
    class Poison(dict):
        def __getitem__(self, key):
            if key == 'private_future':
                raise AssertionError('Future payload accessed')
            return super().__getitem__(key)
    header, calendar, _ = fixture()
    future = Poison(header=header)
    with pytest.raises(ValueError, match='Unclosed'):
        guarded_future(future, header['cutoff'])
    specs = independent_blocks(header, calendar)
    row = dict(header=header, known_initial=dict(signature=INITIAL), calendar=dict(future_blocks=specs))
    assert template_valid(row)
    row['calendar']['future_blocks'][0]['end'] -= pd.Timedelta(minutes=5)
    row['calendar']['future_blocks'][0]['signature'] = '00:00_5m_gap0m'
    assert not template_valid(row)


def test_initial_independent_of_unknown_future_and_invalid_prefix():
    from scripts.audit_path_transition_v49 import reference_archive_row
    header, calendar, records = fixture()
    original = dict(header, mode='midnight', training_valid=True)
    complete = reference_archive_row(original, calendar, records)
    incomplete = reference_archive_row(original, calendar, records[:-1])
    assert complete['known_initial'] == incomplete['known_initial']
    assert complete['private_future']['complete'] and not incomplete['private_future']['complete']
    original['observed'] = None
    assert reference_archive_row(original, calendar, records)['known_initial']['reason'] == 'invalid_prefix_snapshot'


def test_closed_source_timestamp_bound_is_each_block_end():
    from scripts.audit_path_transition_v49 import reference_archive_row, independent_library
    header, calendar, records = fixture()
    row = reference_archive_row(dict(header, mode='midnight', training_valid=True), calendar, records)
    row['private_future']['blocks'][0]['source_latest'] = header['end']+pd.Timedelta(seconds=1)
    with pytest.raises(AssertionError):
        independent_library([row], header['end'])


def test_numeric_fallback_needs_independent_failure():
    from scripts.audit_path_transition_v49 import prove_numeric_fallback
    header = dict(anchor=1000., atr=1., observed=[1000., 1000.])
    initial = dict(C=0., U=0., D=0.)
    entry = dict(x=np.zeros((60, 2)), y=np.tile([0., 0., 1., 1.], (60, 1)), scale=np.ones(2))
    own = dict(numerical_error=None, transitions={INITIAL+' -> a': entry})
    with pytest.raises(AssertionError, match='simulation succeeded'):
        prove_numeric_fallback('numerical_simulation', header, initial, [dict(signature='a')], own, 'independent', 'W1')
