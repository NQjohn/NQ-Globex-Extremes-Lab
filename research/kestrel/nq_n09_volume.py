"""Volume-only prefix extraction and causal trailing-prefix normalizer."""
import json
import numpy as np
import pandas as pd
from . import nq_n01 as core
from .nq_geometry_cases import cases

def prefix_volume(bars,publication,session_start,contract):
    # columns timestamp,volume,available_at,instrument_id; no price or final label.
    result=dict(available=False,total=None,max_source_available_at=None,observed_slots=0,reason='no_contract')
    if contract is None:return result
    start=publication-6*3600
    p=bars[(bars[:,3]==contract)&(bars[:,0]>=max(start,session_start))&(bars[:,0]<publication)&(bars[:,2]<=publication)]
    p=p[np.argsort(p[:,0],kind='stable')];result['observed_slots']=len(p)
    if len(p):result['max_source_available_at']=float(p[:,2].max())
    expected=np.arange(start,publication,300.)
    if len(p)!=72 or not np.array_equal(p[:,0],expected):result['reason']='incomplete_or_duplicate_prefix';return result
    if not np.array_equal(p[:,2],p[:,0]+300):result['reason']='availability_not_barend';return result
    v=p[:,1]
    if not np.isfinite(v).all() or np.any(v<0):result['reason']='invalid_volume';return result
    total=float(v.sum());result['total']=total
    if total<=0:result['reason']='observed_zero_total';return result
    result.update(available=True,reason='available');return result

def relative_volume(current,past,publication):
    eligible=[r for r in past if r['available'] and r['publication']<publication][-20:]
    if not current['available'] or len(eligible)<20:return None,dict(normalizer_n=len(eligible),normalizer_days=[r['day'] for r in eligible])
    median=float(np.median([r['total'] for r in eligible]));assert median>0
    latest=max(r['max_source_available_at'] for r in eligible);assert latest<publication
    value=float(np.log(current['total']/median))
    return value,dict(normalizer_n=20,normalizer_days=[r['day'] for r in eligible],normalizer_median=median,normalizer_latest_available_at=latest)

def build_cases():
    m=json.loads((core.ROOT/'research/kestrel/nq_n08_20261126/manifest.json').read_text());assert core.digest(core.DATA)==m['price_sha256'];assert core.digest(core.CAL)==m['calendar_sha256']
    cc=[c for c in cases() if c['clock']=='00:00'];d=pd.read_parquet(core.DATA,columns=['timestamp','volume','available_at','instrument_id']);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.volume,core.epoch_seconds(d.available_at),d.instrument_id]);a=a[np.argsort(a[:,0],kind='stable')];groups=core.grouped(a)
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);starts=cal.groupby('session').s.min().to_dict();past=[];trace=[]
    for c in cc:
        observed=prefix_volume(groups.get(c['day'],a[:0]),c['pub'],float(starts[c['day']]),c['contract'])
        value,meta=relative_volume(observed,past,c['pub']);info=dict(day=c['day'],publication=c['pub'],log_relative_volume20=value,**observed,**meta)
        c['volume_info']=info;trace.append(info);past.append(info)
    return cc,trace
