"""Known-prefix-only candidates; never uses final extremes or final quality."""
import json
import numpy as np
import pandas as pd
from . import nq_n01 as core
from .nq_geometry_cases import cases

def prefix_features(bars,publication,session_start,contract,D20,expected_past=None):
    # columns: timestamp,high,low,close,available_at,instrument_id
    empty=dict(semivariance=None,ages=None,prefix_bars=0,adjacent_changes=0,max_source_available_at=None)
    if contract is None:return empty
    p=bars[(bars[:,0]>=session_start)&(bars[:,4]<=publication)&(bars[:,5]==contract)]
    p=p[np.argsort(p[:,0],kind='stable')]
    if not len(p):
        assert expected_past is None
        return empty
    assert np.all(p[:,4]>=p[:,0]+300) and np.isfinite(p).all()
    high=float(p[:,1].max());low=float(p[:,2].min())
    if expected_past is not None:np.testing.assert_array_equal([high,low],expected_past)
    high_at=float(p[np.flatnonzero(p[:,1]==high)[-1],4]);low_at=float(p[np.flatnonzero(p[:,2]==low)[-1],4])
    ages=np.array([(publication-high_at)/3600,(publication-low_at)/3600]);assert np.all(ages>=0)
    adjacent=np.diff(p[:,0])==300;delta=np.diff(p[:,3])[adjacent]
    semi=None
    if len(delta) and np.isfinite(D20) and D20>0:
        semi=np.array([np.sum(np.maximum(delta,0)**2),np.sum(np.minimum(delta,0)**2)])/D20**2
    return dict(semivariance=semi,ages=ages,prefix_bars=len(p),adjacent_changes=len(delta),max_source_available_at=float(p[:,4].max()),
        observed_prefix=[high,low],high_bar_available_at=high_at,low_bar_available_at=low_at)

def from_case(c,bars,session_start):
    # Deliberate allowlist of observable metadata: no c[first],c[target] or final-quality gate.
    return prefix_features(bars,c['pub'],session_start,c['contract'],c['scale'],c['past'])

def build_cases():
    m=json.loads((core.ROOT/'research/kestrel/nq_n08_20261126/manifest.json').read_text());assert core.digest(core.DATA)==m['price_sha256'];assert core.digest(core.CAL)==m['calendar_sha256']
    cc=[c for c in cases() if c['clock']=='00:00']
    d=pd.read_parquet(core.DATA,columns=['timestamp','high','low','close','available_at','instrument_id']);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d[['high','low','close']].to_numpy(),core.epoch_seconds(d.available_at),d.instrument_id])
    a=a[np.argsort(a[:,0],kind='stable')];groups=core.grouped(a)
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);starts=cal.groupby('session').s.min().to_dict();trace=[]
    for c in cc:
        info=from_case(c,groups.get(c['day'],a[:0]),float(starts[c['day']]));c['prefix_info']=info
        assert (info['prefix_bars']>0)==(c['past'] is not None)
        trace.append(dict(day=c['day'],publication=c['pub'],**{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in info.items()}))
    return cc,trace
