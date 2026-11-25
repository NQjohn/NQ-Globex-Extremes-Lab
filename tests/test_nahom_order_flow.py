import pandas as pd
import pytest
from src.features.nahom import atp_levels, powell_events
from src.features.order_flow import book_features, trade_flow, databento_aggressor


def test_atp_cutoff_and_single_bar():
    end = pd.Timestamp('2024-01-10 01:00', tz='America/New_York')
    assert atp_levels(110, 100, 48, end, end-pd.Timedelta(hours=1)) is None
    assert atp_levels(110, 100, 1, end, end) is None
    assert atp_levels(110, 100, 48, end, end)['upper_1_5'] == 125
    with pytest.raises(ValueError):
        atp_levels(110, 100, 48, '2024-01-10', end)


def test_powell_prefix_invariance_and_strict_body():
    d = pd.DataFrame(dict(timestamp=pd.date_range('2024-01-10', periods=4, freq='5min', tz='UTC'),
        open=[101, 100, 105, 110], high=[102, 104, 110, 111],
        low=[99, 99, 104, 100], close=[100, 103, 109, 101]))
    z = powell_events(d)
    assert z.bull_ob.iloc[1] and z.bull_fvg.iloc[2]
    assert z.fvg_ce.iloc[2] == 103
    pd.testing.assert_frame_equal(z.iloc[:3], powell_events(d.iloc[:3]))
    assert z.available_at.iloc[2] == d.timestamp.iloc[3]
    d['contract'] = ['NQH4', 'NQH4', 'NQM4', 'NQM4']
    with pytest.raises(ValueError): powell_events(d)


def test_true_delta_and_unknown():
    assert [databento_aggressor(s) for s in ['B', 'A', 'N']] == [1, -1, 0]
    with pytest.raises(ValueError): databento_aggressor('X')
    assert trade_flow([(4, 1), (3, -1)])['delta'] == 1
    assert trade_flow([(4, 1), (3, 0)])['delta'] is None
    with pytest.raises(ValueError): trade_flow([(-1, 1)])


def test_microprice_and_visible_depth():
    z = book_features([(100, 3)], [(100.25, 1)])
    assert z['microprice'] == 100.1875 and z['depth_imbalance'] == .5
    with pytest.raises(ValueError): book_features([(101, 1)], [(100, 1)])
