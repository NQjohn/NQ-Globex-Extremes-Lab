"""Small synthetic tests of independent residual-stage audit helpers."""
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest
from scripts.audit_residual_curve_v46 import (BASE_FIELDS, CURVE_FIELDS, aligned_curve,
    closed_support, manual_vector, manual_matrix, manual_query, manual_leaf_weights, translated_support)


def known():
    return dict(session='2024-01-02', cutoff='2024-01-02T05:00Z', contract='NQH4',
        anchor=100., atr=10., observed=[102., 98.], hod_zone=[104., 106.],
        lod_zone=[94., 96.], width_cap=4., predictive_rectangle_mass=.25)


def test_future_truth_not_accessed_and_last252():
    k = known()
    closed = SimpleNamespace(known=k, end=pd.Timestamp('2024-01-01T23:00Z'),
        closed_truth=lambda cut: (110., 90.))
    def poison(cut):
        raise AssertionError('Future truth accessed')
    future = SimpleNamespace(known={**k, 'session': '2024-01-03'},
        end=pd.Timestamp('2024-01-03T23:00Z'), closed_truth=poison)
    rows = closed_support([closed, future], pd.Timestamp(k['cutoff']))
    assert len(rows) == 1 and np.array_equal(rows[0][1], [.5, -.5])
    assert len(closed_support([closed]*260, pd.Timestamp(k['cutoff']))) == 252


def test_join_fence_before_feature_access():
    k = known()
    class Poison(dict):
        def __getitem__(self, key):
            if key == 'features':
                raise AssertionError('Feature values accessed before time guard')
            return super().__getitem__(key)
    snapshot = Poison(**k, end='2024-01-02T22:00Z', next_curve_source_latest='2024-01-02T05:01Z')
    with pytest.raises(ValueError, match='Future'):
        aligned_curve(k, snapshot['end'], snapshot)


@pytest.mark.parametrize('field,value', [('contract', 'NQM4'), ('atr', 11.), ('observed', [103., 98.])])
def test_join_identity(field, value):
    k = known()
    snapshot = {**k, 'end': '2024-01-02T22:00Z', 'features': {}}
    snapshot[field] = value
    with pytest.raises(ValueError, match='mismatch'):
        aligned_curve(k, snapshot['end'], snapshot)


def test_vectors_quality_preserves_missingness():
    k = known(); original = dict.fromkeys(BASE_FIELDS, 1.)
    curve = dict(zip(CURVE_FIELDS, [1., .5, 5., 2., None, -1., None]))
    base = manual_vector(k, original, kind='baseline')
    actual = manual_vector(k, original, curve, 'values')
    quality = manual_vector(k, original, curve, 'quality')
    assert len(base) == 12 and len(actual) == 19 and actual[:12] == base
    assert quality[12:15] == actual[12:15]
    assert quality[15:] == [0., None, 0., None]
    assert [v is None for v in quality] == [v is None for v in actual]


def test_matrix_query_and_weights():
    med, x = manual_matrix([[1, None], [3, 4], [5, 8]])
    assert np.array_equal(med, [3, 6]) and np.array_equal(x[0], [1, 6, 0, 1])
    assert np.array_equal(manual_query([None, 4], med), [[3, 4, 1, 0]])
    w = manual_leaf_weights([[1, 1], [1, 2], [3, 2]], [1, 2])
    assert np.array_equal(w, [.25, .5, .25])


def test_support_unchanged_before_weights():
    y = translated_support(known(), [[.5, -.5], [0, 0]], 10.)
    assert np.allclose(y, [[.8, .8], [.3, .3]])
