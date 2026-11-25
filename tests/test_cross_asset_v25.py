import numpy as np
import pandas as pd
import pytest
from src.features.cross_asset_v25 import cross_asset_features,NAMES


def bars():
    index=pd.date_range('2024-01-03T23:00Z',periods=420,freq='min')
    x=1.+np.arange(len(index))/100000
    return pd.DataFrame(dict(open=x,high=x+.0001,low=x-.0001,close=x+.00001,
        spread=np.arange(len(x)),volume=1),index=index)


def test_cutoff_lag_future_poison_and_spread_exclusion():
    b=bars();cut=pd.Timestamp('2024-01-04T05:00Z')
    f,t=cross_asset_features(b,cut,'EURUSD');p=b.copy()
    # Even the23:59NY bar is unreceived under the frozen60s assumption.
    p.loc[p.index>=cut-pd.Timedelta(minutes=1),['open','high','low','close']]=1e20
    p['spread']=np.inf;p['volume']=np.nan
    ff,tt=cross_asset_features(p,cut,'EURUSD')
    assert f==ff and t==tt==cut
    assert f['cross_eurusd_coverage_360']==1
    assert f['cross_eurusd_staleness_minutes']==0
    assert 0<=f['cross_eurusd_position_360']<=1
    assert set(f)=={'cross_eurusd_'+n for n in NAMES}


def test_missing_stale_and_time_guards():
    b=bars();cut=pd.Timestamp('2024-01-04T05:00Z')
    f,t=cross_asset_features(b.iloc[:0],cut,'XAUUSD')
    assert t is None and all(np.isnan(v) for v in f.values())
    f,t=cross_asset_features(b.iloc[:300],cut,'GER40')
    assert f['cross_ger40_staleness_minutes']>10 and np.isnan(f['cross_ger40_return_360_bps'])
    with pytest.raises(ValueError,match='Final reserve'):cross_asset_features(b,'2025-01-01T00:00Z','EURUSD')
    with pytest.raises(ValueError,match='Unapproved'):cross_asset_features(b,cut,'NAS100')
    with pytest.raises(ValueError,match='Naive'):cross_asset_features(b,'2024-01-04','EURUSD')
