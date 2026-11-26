"""Calendar fixtures only; no source-cache generation or performance evaluation."""
import json
from pathlib import Path
import pytest
from src.features.planned_bea_v44 import COLUMNS, planned_bea_features, augment_rows

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def schedules():
    return json.loads((ROOT/'configs/planned_bea_schedules_v44.json').read_text())


def features(day, schedules):
    return planned_bea_features(day, day+'T00:00:00-05:00', schedules)[0]


def test_literal_facts_and_month_anomalies(schedules):
    assert sum(len(c[k]) for c in schedules['years'].values() for k in ['GDP', 'PIO']) == 72
    for y, absent, double in [('2019', '02', '03'), ('2021', '09', '10'), ('2022', '11', '12')]:
        dates = schedules['years'][y]['PIO']
        assert sum(v[5:7] == absent for v in dates) == 0
        assert sum(v[5:7] == double for v in dates) == 2
    assert schedules['years']['2019']['PIO'][:3] == ['2019-01-31', '2019-03-01', '2019-03-29']
    assert schedules['years']['2021']['PIO'][8:10] == ['2021-10-01', '2021-10-29']
    assert schedules['years']['2022']['PIO'][-2:] == ['2022-12-01', '2022-12-23']


def test_event_and_between_multiple_dates(schedules):
    f = features('2021-10-01', schedules)
    assert [f['planned_bea_PIO_'+s] for s in ['today', 'days_until', 'days_since']] == [1, 0, 0]
    f = features('2021-10-15', schedules)
    assert f['planned_bea_PIO_days_until'] == 14
    assert f['planned_bea_PIO_days_since'] == 14


def test_no_cross_year_and_cap(schedules):
    f = features('2021-01-01', schedules)
    assert f['planned_bea_PIO_days_since'] is None
    assert features('2021-12-31', schedules)['planned_bea_PIO_days_until'] is None
    assert features('2021-08-28', schedules)['planned_bea_PIO_days_until'] == 31


def test_missing_year(schedules):
    f, known = planned_bea_features('2020-05-01', '2020-05-01T00:00Z', schedules)
    assert known is None and f['planned_bea_known'] == 0
    assert all(f[c] is None for c in COLUMNS[1:])


def test_publication_gate_before_date_access():
    class Poison(dict):
        def __getitem__(self, key):
            if key != 'conservative_known_at':
                raise AssertionError('Future dates accessed')
            return super().__getitem__(key)
    cfg = {'years': {'2021': Poison(conservative_known_at='2021-01-02T00:00Z')}}
    f, known = planned_bea_features('2021-01-01', '2021-01-01T00:00Z', cfg)
    assert known is None and f['planned_bea_known'] == 0


def test_known_at_exact_boundary(schedules):
    _, before = planned_bea_features('2021-01-01', '2021-01-01T04:59:59Z', schedules)
    _, equal = planned_bea_features('2021-01-01', '2021-01-01T05:00:00Z', schedules)
    assert before is None and equal is not None


def test_legacy_preserved_and_pure(schedules):
    row = {'session': '2021-10-01', 'cutoff': '2021-10-01T00:00:00-04:00',
        'features': {'old': 42}, 'label': None, 'feature_source_latest': '2021-09-30T23:55:00-04:00'}
    output = augment_rows([row], schedules)[0]
    assert row['features'] == {'old': 42}
    for key, value in row.items():
        assert (output[key] if key != 'features' else {'old': output[key]['old']}) == value
    assert output['planned_bea_source_known_at'] == '2021-01-01T00:00:00-05:00'


def test_final_reserve_closed(schedules):
    with pytest.raises(AssertionError):
        augment_rows([{'session': '2025-01-01', 'cutoff': '2025-01-01T00:00Z', 'features': {}}], schedules)
