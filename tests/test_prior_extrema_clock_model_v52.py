"""Synthetic temporal guards and matched controls; no market file access."""
from copy import deepcopy

import pandas as pd
import pytest

from src.features.prior_extrema_clock_v52 import COLUMNS
from src.models.prior_extrema_clock_v52 import PriorExtremaClockRectangle, check_clock
from src.models.smooth_rectangle_v12 import SmoothRectangle


def row(day):
    cut = pd.Timestamp(day, tz='America/New_York')
    end = cut - pd.Timedelta(hours=7)
    return dict(mode='midnight', session=day, cutoff=cut, end=cut + pd.Timedelta(hours=17), contract='FAKE',
        features=dict(zip(['x', *COLUMNS], [3., 1., .25, .75])),
        prior_extrema_clock_source_end=end, prior_extrema_clock_available_at=end,
        prior_extrema_clock_source_latest=end, prior_extrema_clock_source_contract='FAKE',
        prior_extrema_clock_expected_bars=240, prior_extrema_clock_observed_bars=240)


def test_matched_masking_and_no_mutation():
    current = row('2020-03-10')
    before = deepcopy(current)
    expected = {'baseline': [None]*3, 'blank': [None]*3,
                'quality': [1., 0., 0.], 'values': [1., .25, .75]}
    for kind, values in expected.items():
        model = PriorExtremaClockRectangle(['x', *COLUMNS], kind)
        assert [model.mask(current)['features'][c] for c in COLUMNS] == values
        assert model.rule == 'scott'
        assert model.model.columns == (['x'] if kind == 'baseline' else ['x', *COLUMNS])
    assert current == before
    absent = deepcopy(current)
    absent['features'].update(dict(zip(COLUMNS, [0., None, None])))
    assert PriorExtremaClockRectangle(COLUMNS, 'quality').mask(absent)['features'] == absent['features']


def test_closed_source_grid_contract_and_phase_fences():
    current = row('2020-03-10')
    check_clock(current)
    for field, value in [('source_latest', current['cutoff'] + pd.Timedelta(seconds=1)),
                         ('source_end', pd.NaT), ('source_contract', 'OTHER'),
                         ('observed_bars', 239)]:
        bad = {**current, 'prior_extrema_clock_' + field: value}
        with pytest.raises(ValueError):
            check_clock(bad)
    for value in [None, float('nan'), 0., 1., -.2]:
        bad = deepcopy(current)
        bad['features'][COLUMNS[1]] = value
        with pytest.raises(ValueError):
            check_clock(bad)
    with pytest.raises(ValueError, match='reserve'):
        check_clock(row('2025-01-02'))


def test_delegation_both_caps_and_current_outcome_poison(monkeypatch):
    current = row('2020-03-10')
    history = [row(day.strftime('%Y-%m-%d')) for day in pd.date_range('2019-12-01', periods=60)]
    def poison():
        raise AssertionError('Current outcome is unavailable')
    seen = []
    def original(self, h, q, cap):
        seen.append((h, q, cap))
        return {'metadata': {}}
    monkeypatch.setattr(SmoothRectangle, 'forecast', original)
    model = PriorExtremaClockRectangle(['x', *COLUMNS], 'quality')
    for cap in ['W1', 'W2']:
        result = model.forecast(history, {**current, 'hod': poison, 'lod': poison}, cap)
        assert seen[-1][2] == cap
        assert seen[-1][1]['features'][COLUMNS[1]] == 0.
        assert result['metadata']['prior_extrema_clock_mode'] == 'quality'
    with pytest.raises(ValueError, match='Future training labels'):
        model.forecast([{**history[0], 'end': current['cutoff'] + pd.Timedelta(seconds=1)},
                        *history[1:]], current, 'W1')
