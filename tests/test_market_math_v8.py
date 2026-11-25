import copy
import numpy as np
import pandas as pd
import pytest
from src.features.market_math import (closed_path,log_increments,daily_vol_features,
    calendar_features,fit_gjr,gjr_recursion,deviation_features)
from src.models.market_math import MathDistribution,ScaledLeafDistribution


def bars():
    t=pd.date_range('2024-01-02T23:00Z',periods=20,freq='5min')
    p=np.linspace(16000,16020,len(t))
    return pd.DataFrame(dict(timestamp=t,available_at=t+pd.Timedelta(minutes=5),
        contract='NQH4',open=p,close=p+.25,high=p+1,low=p-1,volume=100))


def test_no_opening_candle_or_future_deviation():
    b=bars();cut=b.available_at.iloc[11]
    assert len(closed_path(b,b.timestamp.iloc[0]))==0
    p=closed_path(b,cut)
    f=deviation_features(p,p,cut,16010.,100.,.7,.75,[16015.,16000.])
    changed=b.copy(); changed.loc[changed.available_at>cut,['high','low','close']]=1e8
    g=deviation_features(changed,changed,cut,16010.,100.,.7,.75,[16015.,16000.])
    for k in f:
        assert f[k]==g[k] or (np.isnan(f[k]) and np.isnan(g[k]))


def test_increment_cannot_bridge_rollover_or_pause():
    b=bars().iloc[:3].copy()
    b.loc[b.index[1],'contract']='NQM4'
    b.loc[b.index[1],['open','close']]=[20000,20001]
    b.loc[b.index[2],'timestamp']+=pd.Timedelta(minutes=15)
    r=log_increments(b)
    np.testing.assert_allclose(r,np.log(b.close/b.open))


def test_daily_history_cutoff():
    cut=pd.Timestamp('2024-03-01T23:00Z')
    past=[dict(end=cut-pd.Timedelta(days=i),return_=.001*i,rv=.0001,rv_up=.00005,
        rv_down=.00005,parkinson=.0001,log_range=.01) for i in range(21,0,-1)]
    for p in past:p['return']=p.pop('return_')
    f=daily_vol_features(past,cut,16000.,100.)
    future={**past[-1],'end':cut+pd.Timedelta(hours=1),'return':100.,'rv':100.}
    g=daily_vol_features(past+[future],cut,16000.,100.)
    for k in f:assert f[k]==g[k] or (np.isnan(f[k]) and np.isnan(g[k]))


def test_unknown_macro_is_not_no_event():
    f,_=calendar_features('2024-01-05',pd.Timestamp('2024-01-05T05:00Z'),{'bls':{},'fomc':{}})
    assert np.isnan(f['macro_NFP']) and f['macro_bls_known']==0


def test_macro_known_at_not_realized_date():
    cfg={'bls':{'2024':{'conservative_known_at':'2024-01-06T00:00Z',
        'CPI':[11]*12,'NFP':[5]*12,'PPI':[12]*12}},'fomc':{}}
    cut=pd.Timestamp('2024-01-05T05:00Z')
    f,_=calendar_features('2024-01-05',cut,cfg)
    assert np.isnan(f['macro_NFP'])
    cfg['bls']['2024']['conservative_known_at']='2024-01-01T05:00Z'
    f,stamp=calendar_features('2024-01-05',cut,cfg)
    assert f['macro_NFP']==1 and stamp<=cut


def test_gjr_stationarity_and_nonnegative_variance():
    rng=np.random.default_rng(7)
    fit=fit_gjr(rng.normal(0,.01,300))
    assert fit is not None
    t,var=fit
    assert (t>=0).all() and t[1]+.5*t[2]+t[3]<1
    loss,h=gjr_recursion(np.array([1.,-2.,.1]),t,1.)
    assert np.isfinite(loss) and h>0 and var>0


@pytest.mark.parametrize('kind',['scale_neighbors','brownian_grid','brownian_t4'])
def test_predictive_samples_do_not_read_current_truth(kind):
    cut=pd.Timestamp('2024-01-02T05:00Z')
    current=dict(mode='midnight',cutoff=cut,end=cut+pd.Timedelta(hours=17),
        anchor=16000.,atr=100.,observed=[16020.,15980.],hod=17000.,lod=15000.,
        features={'ewma94':.8,'gjr_sigma':.7,'clock_remaining_share':.75})
    history=[{**copy.deepcopy(current),'end':cut-pd.Timedelta(days=i)} for i in range(61,0,-1)]
    model=MathDistribution(kind)
    a=model.samples(history,current)
    changed=copy.deepcopy(current);changed.update(hod=1e9,lod=-1e9,future_hod=1e9,true_extension_state=0)
    b=model.samples(history,changed)
    np.testing.assert_array_equal(a[0],b[0]);np.testing.assert_array_equal(a[1],b[1])
    assert (a[0]>=0).all() and np.isclose(a[1].sum(),1) and np.isclose(a[2].sum(),1)


@pytest.mark.parametrize('scale',['ewma94','gjr_sigma','har_range','mad20'])
def test_target_scaling_back_to_original_units(scale):
    cut=pd.Timestamp('2024-01-02T05:00Z')
    current=dict(mode='midnight',session='2024-01-02',cutoff=cut,
        anchor=16000.,atr=100.,observed=[16020.,15980.],hod=99999.,lod=1.,features={scale:.5})
    history=[{**current,'end':cut-pd.Timedelta(days=i),'hod':16070.,'lod':15930.} for i in range(61,0,-1)]
    model=ScaledLeafDistribution([scale],scale)
    y,w,_,meta=model.samples(history,current)
    # With identical scales, the unit conversion must cancel exactly.
    np.testing.assert_allclose(y,.5)
    assert np.isclose(w.sum(),1) and meta['target_scale_factor']==.5
    changed={**current,'hod':-1e8,'lod':1e8}
    np.testing.assert_array_equal(y,model.samples(history,changed)[0])
