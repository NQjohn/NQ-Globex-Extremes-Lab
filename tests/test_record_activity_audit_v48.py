"""Synthetic activity audit tests, with no licensed values or fitting."""
from types import SimpleNamespace
import pandas as pd
import pytest
from scripts.audit_record_activity_v48 import FIELDS, manual_activity, masked


def fixture(count=100):
    start = pd.Timestamp('2024-01-01T23:00Z')
    current = dict(session='2024-01-02', mode='midnight', cutoff=start+pd.Timedelta(hours=6), contract='NQH4')
    records = [SimpleNamespace(timestamp=start+pd.Timedelta(minutes=5*i),
        available_at=start+pd.Timedelta(minutes=5*(i+1)), contract='NQH4', printed_seconds=count) for i in range(72)]
    return current, records


def test_level_concentration_and_no_price_inputs():
    current, records = fixture()
    f, detail = manual_activity(current, records)
    assert list(f.values()) == [1., 1., 1/3, 0.]
    assert detail['observed_count'] == 72
    records[0].printed_seconds = 200
    f, _ = manual_activity(current, records)
    assert f[FIELDS[2]] == 7300/21600
    assert f[FIELDS[3]] == pytest.approx(72*(71*100**2+200**2)/7300**2-1)


def test_all_zero_observed_is_available():
    current, records = fixture(0)
    assert list(manual_activity(current, records)[0].values()) == [1., 1., 0., None]


def test_missing_not_zero_filled_and_grid_before_value_access():
    current, records = fixture()
    class Poison:
        def __init__(self, record):
            self.timestamp, self.available_at, self.contract = record.timestamp, record.available_at, record.contract
        @property
        def printed_seconds(self):
            raise AssertionError('Count read before full-grid guard')
    records = [Poison(r) for r in records[:-1]]
    f, detail = manual_activity(current, records)
    assert list(f.values()) == [0., 71/72, None, None]
    assert detail['reason'] == 'incomplete_grid'


@pytest.mark.parametrize('value', [-1, 301, .5, None, float('nan'), float('inf')])
def test_invalid_count_keeps_coverage(value):
    current, records = fixture()
    records[0].printed_seconds = value
    f, detail = manual_activity(current, records)
    assert list(f.values()) == [0., 1., None, None]
    assert detail['reason'] == 'invalid_record_count'


def test_duplicate_and_one_nanosecond_rejected():
    current, records = fixture()
    assert manual_activity(current, records+[records[0]])[0][FIELDS[0]] == 0
    records[0].timestamp += pd.Timedelta(nanoseconds=1)
    assert manual_activity(current, records)[0][FIELDS[0]] == 0


def test_future_and_other_contract_poison_ignored():
    current, records = fixture()
    expected = manual_activity(current, records)
    poison = SimpleNamespace(timestamp=current['cutoff'], available_at=current['cutoff']+pd.Timedelta(minutes=5),
        contract='NQH4', printed_seconds=float('nan'))
    wrong = SimpleNamespace(timestamp=records[0].timestamp, available_at=records[0].available_at,
        contract='NQM4', printed_seconds=float('nan'))
    assert manual_activity(current, records+[poison, wrong]) == expected


def test_open_has_no_current_closed_prefix():
    current, records = fixture()
    current['mode'] = 'globex_open'
    assert list(manual_activity(current, records)[0].values()) == [0., None, None, None]


def test_masks_preserve_missingness():
    row = dict(features=dict(zip(FIELDS, [1., 1., .25, None])))
    assert list(masked(row, 'quality')['features'].values()) == [1., 1., 0., None]
    assert all(masked(row, 'blank')['features'][k] is None for k in FIELDS)
    assert row['features'][FIELDS[2]] == .25
