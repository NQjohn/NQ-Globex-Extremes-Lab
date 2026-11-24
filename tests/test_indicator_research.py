import numpy as np
import pandas as pd
from src.models.indicator_research import neighbor_samples,MonthlyBooster,median_values,impute
from scripts.build_indicator_features import feature_snapshot
from src.features.reference_indicators import quant_frame


def history_rows(n=200):
    rows=[]
    for i,t in enumerate(pd.date_range('2022-01-01',periods=n,freq='D',tz='UTC')):
        rows.append(dict(session=t.strftime('%Y-%m-%d'),end=t+pd.Timedelta(hours=17),
            cutoff=t,anchor=100.,atr=10.,hod=110.+i%7,lod=90.-i%5,
            features=dict(x=float(i%9),missing=None)))
    return rows


def test_imputation_is_learned_from_passed_training_rows_only():
    x=np.array([[1.,np.nan],[3.,np.nan]])
    median=median_values(x)
    assert median.tolist()==[2.,0.]
    assert impute(np.array([[np.nan,1000.]]),median).tolist()==[[2.,1000.,1.,0.]]


def test_boost_calibration_and_fit_end_before_current_publication():
    past=history_rows()
    now=dict(session='2022-08-01',cutoff=pd.Timestamp('2022-08-01T00:00Z'),features=dict(x=4.,missing=None))
    booster=MonthlyBooster(['x','missing'])
    points,meta=booster.samples(past,now)
    assert points.shape==(50,2) and meta['training_samples']==150 and meta['calibration_samples']==50
    assert meta['training_latest_end']<=meta['model_fit_cutoff']<=now['cutoff']
    later={**now,'cutoff':pd.Timestamp('2022-08-02T00:00Z'),'session':'2022-08-02'}
    other,meta2=booster.samples(past,later)
    np.testing.assert_array_equal(points,other)
    assert meta==meta2


def test_neighbor_target_cannot_include_current_or_future_label():
    past=history_rows(80)
    current=dict(features=dict(x=4.,missing=None),hod=999999.,lod=-999999.)
    points,meta=neighbor_samples(past,current,['x','missing'],min_train=10)
    assert points.shape==(20,2) and points.max()<10 and points.min()>-10


def test_feature_snapshot_ignores_future_minute_and_event_values():
    t=pd.date_range('2024-01-02T23:00Z',periods=40,freq='1min')
    p=np.arange(40.)*.25+100
    raw=pd.DataFrame(dict(timestamp=t,open=p,high=p+1,low=p-1,close=p,volume=np.ones(40)))
    def make(d):
        z=quant_frame(d);z['available_at']=z.timestamp+pd.Timedelta(minutes=1)
        for k in ['lit_poc','lit_top','lit_bottom']:z[k]=np.nan
        return z
    events=pd.DataFrame(dict(available_at=[t[3],t[30]],family=['kestrel_15s']*2,side=['long']*2,price=[100.,110.],reason=[0.,0.]))
    e=dict(cutoff=t[15],session='2024-01-03',anchor=100.,atr=10.,observed=(104.,99.))
    daily=pd.DataFrame([dict(gk=.01,yz=.01,har=.01,prior_range=5.,prior_body=1.)],index=['2024-01-03'])
    before,stamp=feature_snapshot(e,make(raw),events,daily)
    changed=raw.copy();changed.loc[15:,['high','low','close']]+=10000
    future=events.copy();future.loc[1,'price']=100000.
    after,other_stamp=feature_snapshot(e,make(changed),future,daily)
    assert stamp==other_stamp<=e['cutoff']
    for key in before:
        assert before[key]==after[key] or (np.isnan(before[key]) and np.isnan(after[key])),key
