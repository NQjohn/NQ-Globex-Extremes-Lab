import pandas as pd
import pytest
from src.models.nahom_confluence import centers, powell_levels, completed_ranges
from src.evaluation.level_precision import precision, reaction_bounds


def test_cutoff_gate_snap_and_rank():
    t = pd.Timestamp('2024-01-10T05:00Z')
    r = [dict(high=110., low=100., available_at=t-pd.Timedelta(hours=24))]
    events = [dict(side='hod', price=130., available_at=t),
              dict(side='lod', price=80., available_at=t)]
    assert centers('atp_control', r, events, t, 4)[0] == {'hod': 125., 'lod': 85.}
    assert centers('atp_powell_gate', r, events, t, 4)[0] is None
    assert centers('atp_powell_rank', r, events, t, 4)[0] == {'hod': 130., 'lod': 80.}
    assert centers('atp_powell_snap', r, events, t, 12)[0] == {'hod': 130., 'lod': 80.}
    assert centers('powell_only', r, events, t-pd.Timedelta(seconds=1), 4)[0] is None
    assert centers('atp_control', [dict(r[0], available_at=t+pd.Timedelta(seconds=1))], [], t, 4)[0] is None


def test_complete_night_and_confirmation_times():
    stamps = pd.date_range('2024-01-09 20:00', periods=48, freq='5min', tz='America/Chicago')
    d = pd.DataFrame(dict(timestamp=stamps.tz_convert('UTC'), open=101., high=102., low=100., close=101.))
    ranges = completed_ranges(d)
    assert ranges[0]['available_at'] == pd.Timestamp('2024-01-10 01:00', tz='America/New_York')
    assert completed_ranges(d.iloc[:-1]) == []
    d.loc[0, ['open', 'close']] = [102., 100.]
    d.loc[1, ['high', 'close']] = [104., 103.]
    events = powell_levels(d)
    assert events[0]['price'] == 100.
    assert events[0]['available_at'] == stamps[2]


def test_precision_counts_missing_forecasts():
    rows = [dict(hod=100., lod=80., hod_zone=[74.,124.], lod_zone=[57.,107.]),
            dict(hod=100., lod=80., hod_zone=None, lod_zone=None)]
    p = precision(rows)
    assert p['within_points']['1']['joint_count'] == 0
    assert p['within_points']['2']['joint_rate'] == .5


def test_reaction_ohlc_order_uncertainty_and_bounds():
    d = pd.DataFrame(dict(timestamp=pd.date_range('2024-01-10', periods=3, freq='5s', tz='UTC'),
                          open=[99.,101.,96.], high=[102.,104.,105.], low=[99.,95.,89.], close=[101.,96.,90.]))
    r = reaction_bounds(d, 100., 'hod', 99.)
    assert r['status'] == 'reaction_observed'
    assert r['adverse_lower'] == 4. and r['adverse_upper'] == 5.
    d.loc[0, 'low'] = 89.
    assert reaction_bounds(d, 100., 'hod', 99.)['status'] == 'contact_bar_order_ambiguous'
    d.loc[0, 'open'] = 101.
    assert reaction_bounds(d, 100., 'hod', 99.)['status'] == 'gap_contact_order_ambiguous'
