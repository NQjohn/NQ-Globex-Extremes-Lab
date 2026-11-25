import numpy as np
import pandas as pd
from src.features.hourly_prefix_v13 import hourly_prefix,COLUMNS


def fixture():
    cut=pd.Timestamp('2024-03-11T00:00',tz='America/New_York')
    t=pd.date_range(cut-pd.Timedelta(hours=6),periods=84,freq='5min')
    bars=pd.DataFrame(dict(timestamp=t,bar_end=t+pd.Timedelta(minutes=5),
        available_at=t+pd.Timedelta(minutes=5),contract='NQH4',open=100.,close=101.,
        high=102.,low=99.,volume=10))
    q=dict(mode='midnight',cutoff=cut,atr=20.,anchor=101.,contract='NQH4')
    return bars,q


def test_exact_hours_cutoff_contract_and_volume():
    bars,q=fixture(); f,stamp=hourly_prefix(bars,q)
    assert len(f)==48 and np.isfinite(list(f.values())).all()
    assert stamp==q['cutoff']
    for i in range(6):
        assert f[f'prefix_h{i}_volume_share']==1/6
        assert f[f'prefix_h{i}_return']==.05
        assert f[f'prefix_h{i}_range']==.15
    poison=bars.copy(); poison.loc[poison.timestamp>=q['cutoff'],['high','low','close']]=1e9
    foreign=bars.assign(contract='NQM4',high=1e9,low=-1e9,close=1e9)
    ff,_=hourly_prefix(pd.concat([poison,foreign]),q)
    assert f==ff


def test_delayed_missing_or_duplicate_hour_is_missing():
    bars,q=fixture()
    for variant in [bars.drop(index=0),pd.concat([bars,bars.iloc[:1]])]:
        f,_=hourly_prefix(variant,q)
        assert all(np.isnan(f[k]) for k in COLUMNS if k.startswith('prefix_h0_'))
        assert np.isfinite(f['prefix_h5_return'])
    bars.loc[0,'available_at']=q['cutoff']+pd.Timedelta(seconds=1)
    f,_=hourly_prefix(bars,q)
    assert np.isnan(f['prefix_h0_return'])


def test_hour_order_and_no_lookahead():
    bars,q=fixture(); bars.loc[:11,'close']=103.; bars.loc[60:71,'close']=99.
    f,_=hourly_prefix(bars,q)
    assert f['prefix_h0_return']>0 and f['prefix_h5_return']<0
    f,stamp=hourly_prefix(bars,{**q,'mode':'globex_open'})
    assert stamp is None and all(np.isnan(v) for v in f.values())
