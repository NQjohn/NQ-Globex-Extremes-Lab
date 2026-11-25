import numpy as np
import pandas as pd
import pytest
from src.features.powell_geometry_v20 import powell_geometry,COLUMNS


def fixture():
    cut=pd.Timestamp('2024-01-10T00:00',tz='America/New_York')
    t=pd.date_range(cut-pd.Timedelta(minutes=15),periods=4,freq='5min')
    bars=pd.DataFrame(dict(timestamp=t,available_at=t+pd.Timedelta(minutes=5),contract='NQH4',
        open=[101,100,105,110],high=[102,104,110,111],low=[99,99,104,100],close=[100,103,109,101]))
    q=dict(mode='midnight',cutoff=cut,contract='NQH4',atr=10.,anchor=109.)
    return bars,q


def test_formed_at_third_close_and_only_closed_mitigation():
    bars,q=fixture();f,stamp=powell_geometry(bars,q)
    assert len(f)==30 and stamp==q['cutoff']
    assert f['powell_fvg_bull_count24']==1
    assert f['powell_fvg_bull_active80']==1
    assert f['powell_fvg_bull_nearest_z']==pytest.approx(-.6)
    assert f['powell_fvg_bull_nearest_width']==.2
    after,_=powell_geometry(bars,{**q,'cutoff':q['cutoff']+pd.Timedelta(minutes=5)})
    assert after['powell_fvg_bull_active80']==0
    before,_=powell_geometry(bars,{**q,'cutoff':q['cutoff']-pd.Timedelta(seconds=1)})
    assert np.isnan(before['powell_fvg_bull_count24'])


def test_future_and_foreign_contract_poison():
    bars,q=fixture();f,stamp=powell_geometry(bars,q)
    poison=bars.copy();poison.loc[3,['open','high','low','close']]=1e12
    foreign=bars.assign(contract='NQM4',high=1e12,low=-1e12)
    g,other=powell_geometry(pd.concat([poison,foreign]),{**q,'hod':1e20,'lod':-1e20})
    for k in COLUMNS:
        assert (np.isnan(f[k]) and np.isnan(g[k])) or f[k]==g[k]
    assert stamp==other


def test_gap_and_delayed_source_do_not_create_patterns():
    bars,q=fixture();bars.loc[1,'available_at']=q['cutoff']+pd.Timedelta(seconds=1)
    f,_=powell_geometry(bars,q)
    assert np.isnan(f['powell_fvg_bull_count24'])
    bars,q=fixture();bars.loc[0,'timestamp']-=pd.Timedelta(minutes=5)
    f,_=powell_geometry(bars,q)
    assert f['powell_fvg_bull_count24']==0
    f,t=powell_geometry(bars,{**q,'mode':'globex_open'})
    assert t is None and all(np.isnan(v) for v in f.values())
