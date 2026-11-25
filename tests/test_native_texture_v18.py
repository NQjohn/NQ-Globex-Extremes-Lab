import numpy as np
import pandas as pd
import pytest
from src.features.native_texture_v18 import native_texture,COLUMNS,LAG_SECONDS


def fixture():
    cut=pd.Timestamp('2024-01-10T00:00',tz='America/New_York')
    t=pd.date_range(cut-pd.Timedelta(hours=6),periods=4500,freq='5s')
    p=10000+np.arange(len(t))*.25
    bars=pd.DataFrame(dict(timestamp=t,session='2024-01-10',contract='NQH4',
        open=p-.25,close=p,high=p+.25,low=p-.5,volume=1))
    q=dict(mode='midnight',session='2024-01-10',contract='NQH4',cutoff=cut,atr=100.)
    return bars,q


def test_formula_and_assumed_availability():
    bars,q=fixture();f,stamp=native_texture(bars,q)
    assert len(f)==32 and stamp<=q['cutoff']
    for h in [1,6]:
        assert f[f'native_{h}h_signed_candle_volume']==1
        assert f[f'native_{h}h_adjacent_efficiency']==pytest.approx(1)
        assert f[f'native_{h}h_return_lag1']==pytest.approx(1)
        assert f[f'native_{h}h_sign_reversal']==0
        assert 0<f[f'native_{h}h_coverage']<1
        assert f[f'native_{h}h_mean_bar_range']==.0075
        assert 0<=f[f'native_{h}h_rv_last15_share']<=1


def test_cutoff_delayed_bar_and_foreign_contract_poison():
    bars,q=fixture();base,stamp=native_texture(bars,q)
    poison=bars.copy();late=poison.timestamp+pd.Timedelta(seconds=5+LAG_SECONDS)>q['cutoff']
    poison.loc[late,['open','high','low','close','volume']]=1e12
    foreign=bars.assign(contract='NQM4',close=1e12,high=1e12,low=-1e12)
    f,other=native_texture(pd.concat([poison,foreign]),q)
    assert f==base and stamp==other


def test_timestamp_resolution_is_invariant():
    bars,q=fixture();a,_=native_texture(bars,q)
    bars['timestamp']=bars.timestamp.dt.as_unit('ns')
    b,_=native_texture(bars,q)
    assert a==b


def test_gaps_never_enter_rv_and_open_has_no_current_prefix():
    bars,q=fixture();g=bars.drop(index=range(1000,2000)).copy()
    g.loc[g.index>=2000,['open','high','low','close']]+=10000
    f,_=native_texture(g,q)
    assert f['native_6h_rv']<1
    ff,stamp=native_texture(bars,{**q,'mode':'globex_open'})
    assert stamp is None and all(np.isnan(v) for v in ff.values())
    with pytest.raises(ValueError,match='Duplicate'):
        native_texture(pd.concat([bars,bars.iloc[:1]]),q)
