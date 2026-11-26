"""Synthetic-only causal and matched-control checks; no real source files."""
from copy import deepcopy
from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

from src.data.cpi_headline_v51 import NY, ReleaseEvent
from src.features.cpi_context_v51 import COLUMNS, augment_rows, cpi_features
from src.models.cpi_context_v51 import CPIContextRectangle, check_cpi
from src.models.smooth_rectangle_v12 import SmoothRectangle


def poison():
    raise AssertionError('Unreachable payload read')


def event(month, initial, day=None, value='-9.7', proven=True):
    return ReleaseEvent(month, date.fromisoformat(initial), date.fromisoformat(day or initial),
                        lambda: Decimal(value), terminal_day_proven=proven)


def row(day='2020-03-10'):
    cut = datetime.fromisoformat(day).replace(tzinfo=NY)
    return dict(mode='midnight', session=day, cutoff=cut,
                end=cut + timedelta(hours=17), features={'x': 2.})


def test_gate_before_rows_events_and_future_payload():
    class PoisonRows:
        def __deepcopy__(self, memo):
            poison()
    with pytest.raises(ValueError, match='pending'):
        augment_rows(PoisonRows(), None)
    with pytest.raises(ValueError, match='pending'):
        cpi_features(None, None)
    future = ReleaseEvent('2020-02', date(2020, 3, 10), date(2020, 3, 10), poison)
    f, p = cpi_features(row()['cutoff'], [future], global_audit_passed=True)
    assert list(f.values()) == [0., None, None]
    assert p['cpi_available_at'] is None
    prior = event('2020-01', '2020-02-12')
    a = cpi_features(row()['cutoff'], [prior], global_audit_passed=True)
    b = cpi_features(row()['cutoff'], [prior, future], global_audit_passed=True)
    assert a == b  # Future event existence cannot create a missingness/availability signal.


def test_lazy_resolution_reissue_age_old_month_and_dst():
    events = [event('2020-01', '2020-02-12'), event('2020-02', '2020-03-06'),
              event('2020-01', '2020-02-12', '2020-03-08', value='99.9'),
              event('2020-02', '2020-03-06', '2020-03-09', value='-0.0')]
    f, p = cpi_features(row()['cutoff'], events, global_audit_passed=True)
    assert f == dict(zip(COLUMNS, [1., 4., -0.0]))
    assert p['cpi_reference_month'] == '2020-02'
    assert p['cpi_available_at'] == '2020-03-10T00:00:00-04:00'
    p['cpi_global_audit_passed'] = True
    check_cpi({**row(), **p, 'features': f})
    # Unknown current version is an error, never an unavailable flag or older good release.
    with pytest.raises(ValueError, match='positively proven'):
        cpi_features(row()['cutoff'], events[:-1] + [event('2020-02', '2020-03-06',
                     '2020-03-09', proven=False)], global_audit_passed=True)


def test_augmentation_immutability_missing_controls_and_signed_units():
    source = [row()]
    before = deepcopy(source)
    result = augment_rows(source, [event('2020-02', '2020-03-06')], global_audit_passed=True)
    assert source == before
    assert result[0]['features'][COLUMNS[2]] == -9.7
    assert result[0]['features'][COLUMNS[1]] == 4
    for kind in ('baseline', 'blank', 'quality', 'values'):
        model = CPIContextRectangle(['x', *COLUMNS], kind)
        masked = model.mask(result[0])
        assert result[0]['features'][COLUMNS[2]] == -9.7
        expected = {'baseline': [None]*3, 'blank': [None]*3,
                    'quality': [1., 0., 0.], 'values': [1., 4., -9.7]}[kind]
        assert [masked['features'][k] for k in COLUMNS] == expected
        if kind == 'baseline':
            assert model.model.columns == ['x']
        assert model.rule == 'scott'
    with pytest.raises(ValueError, match='overwritten'):
        augment_rows(result, [], global_audit_passed=True)


def test_quality_retains_missingness_and_masks_numeric_age_and_rate():
    known = augment_rows([row()], [event('2020-02', '2020-03-06')], global_audit_passed=True)[0]
    absent = augment_rows([row()], [], global_audit_passed=True)[0]
    q = CPIContextRectangle(['x', *COLUMNS], 'quality')
    for r in [known, absent]:
        original = r['features']
        masked = q.mask(r)['features']
        assert [masked[k] is None for k in COLUMNS] == [original[k] is None for k in COLUMNS]
        assert masked[COLUMNS[0]] == original[COLUMNS[0]]
    other = deepcopy(known)
    other['features'].update({COLUMNS[1]: 300., COLUMNS[2]: 88.8})
    assert q.mask(other)['features'] == q.mask(known)['features']


def test_causal_fences_before_unchanged_rectangle_call(monkeypatch):
    current = augment_rows([row()], [event('2020-02', '2020-03-06')], global_audit_passed=True)[0]
    history = []
    for days in range(60, 0, -1):
        old = row((current['cutoff'].date()-timedelta(days=days)).isoformat())
        initial = old['cutoff'].date()-timedelta(days=4)
        reference = (initial.replace(day=1)-timedelta(days=1)).strftime('%Y-%m')
        history.append(augment_rows([old], [event(reference, initial.isoformat())],
                                    global_audit_passed=True)[0])
    seen = []
    def inherited(self, h, q, wm):
        seen.append((h, q, wm))
        return {'metadata': {}, 'sentinel': 'unchanged Scott rectangle'}
    monkeypatch.setattr(SmoothRectangle, 'forecast', inherited)
    model = CPIContextRectangle(['x', *COLUMNS], 'quality')
    for wm in ('W1', 'W2'):
        out = model.forecast(history, {**current, 'hod': poison, 'lod': poison}, wm)
        assert out['sentinel'] == 'unchanged Scott rectangle'
        assert seen[-1][1]['features'][COLUMNS[1]] == 0.
        assert seen[-1][2] == wm
    with pytest.raises(ValueError, match='Future training labels'):
        model.forecast([{**history[0], 'end': current['cutoff']+timedelta(seconds=1)},
                        *history[1:]], current, 'W1')
    bad = deepcopy(current)
    bad['cpi_available_at'] = current['cutoff']+timedelta(days=1)
    with pytest.raises(ValueError, match='Future'):
        model.forecast(history, bad, 'W1')
    with pytest.raises(ValueError, match='proof'):
        model.forecast(history, {**current, 'cpi_global_audit_passed': False}, 'W1')


def test_provenance_tampering_and_final_reserve_fail_closed():
    known = augment_rows([row()], [event('2020-02', '2020-03-06')], global_audit_passed=True)[0]
    for patch, message in [
        ({'cpi_available_at': 'NaT'}, 'Finite CPI provenance'),
        ({'cpi_initial_release_date': '2019-03-06', 'cpi_reference_month': '2019-02'}, 'age cannot reset'),
        ({'cpi_reference_month': '2020-03'}, 'reference month'),
        ({'session': '2025-01-01', 'cpi_global_audit_passed': False}, 'Final reserve'),
        ({'cutoff': datetime(2025, 1, 1, tzinfo=NY), 'cpi_global_audit_passed': False}, 'Final reserve'),
    ]:
        with pytest.raises(ValueError, match=message):
            check_cpi({**known, **patch})
