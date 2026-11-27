"""Separate feature version: completed selected-contract session aggregates."""
import json
import numpy as np
import pandas as pd
from . import nq_n01 as core
from .nq_geometry_cases import cases
from . import nq_n04

def control_rows():
    nq_n04.verify_sources();hashes=json.loads((core.ROOT/'research/kestrel/nq_c01_20261126/evaluation.json').read_text())['source_archive_sha256'];rows=[]
    for name in ['development.json','evaluation_private.json']:
        p=nq_n04.PRIVATE/name;assert core.digest(p)==hashes['nq_n04/'+name];rows+=json.loads(p.read_text())
    return {(r['day'],r['clock'],r['method']):r for r in rows}

def aggregate(records,publication,expected_D=None):
    past=[r for r in records if r['known'] and r['end']<publication and r['available_at']<publication]
    if len(past)<20:return None
    p=past[-20:];assert all(r['open_contract']==r['close_contract']==r['contract'] for r in p)
    d20=float(np.median([r['range'] for r in p]));assert d20>0
    if expected_D is not None:assert d20==expected_D,'D20 differs from frozen base cases'
    delta=np.array([r['close']-r['open'] for r in p])
    features=np.array([np.median([r['range'] for r in p[-5:]])/d20,delta[-5:].sum()/d20,delta.sum()/d20])
    return dict(extra=features,D20=d20,source_days=[r['day'] for r in p],source_contracts=[r['contract'] for r in p],
        max_source_session_end=max(r['end'] for r in p),max_source_available_at=max(r['available_at'] for r in p))

def build_cases():
    manifest=json.loads((nq_n04.OUT/'manifest.json').read_text());assert core.digest(core.DATA)==manifest['price_sha256'];assert core.digest(core.CAL)==manifest['calendar_sha256']
    cc=cases();audit=json.loads((core.OUT/'data_audit.json').read_text())['sessions'];known={r['day']:r for r in audit}
    d=pd.read_parquet(core.DATA,columns=['timestamp','instrument_id','open','high','low','close','available_at']);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close']].to_numpy(),core.epoch_seconds(d.available_at)])
    a=a[np.argsort(a[:,0],kind='stable')];groups=core.grouped(a)
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);records=[]
    for day,z in cal.groupby('session',sort=True):
        k=known[day]
        if not k['target_known']:continue
        cid=k['contract'];b=groups[day];b=b[(b[:,1]==cid)&(b[:,0]>=z.s.min())&(b[:,0]<z.e.max())]
        end=float(z.e.max());available=float(b[:,6].max());assert available<=end
        records.append(dict(day=day,known=True,end=end,available_at=available,contract=cid,open_contract=cid,close_contract=cid,
            open=float(b[0,2]),close=float(b[-1,5]),range=float(b[:,3].max()-b[:,4].min()),
            first_bar=float(b[0,0]),last_bar=float(b[-1,0])))
    records.sort(key=lambda r:r['end']);features=[]
    for c in cc:
        agg=aggregate(records,c['pub'],c['scale'] if np.isfinite(c['scale']) else None)
        if agg is not None:
            assert agg['D20']==c['scale'] and agg['max_source_session_end']<c['pub'] and agg['max_source_available_at']<c['pub']
            assert c['day'] not in agg['source_days'],'Current full session leaked between18h and00h'
        c['features14']=None if c['features'] is None or agg is None else np.r_[c['features'],agg['extra']]
        c['aggregate']=agg
        if c['features14'] is not None:np.testing.assert_array_equal(c['features14'][:11],c['features'])
        features.append(dict(day=c['day'],clock=c['clock'],publication=c['pub'],base_features_available=c['features'] is not None,
            extended_features_available=c['features14'] is not None,**({k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in agg.items()} if agg else {})))
    return cc,records,features
