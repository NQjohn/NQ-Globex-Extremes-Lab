"""Direct future bridge prices with prior versus prefix-conditioned endpoint law."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_q01_control as control
from .nq_q01_cases import cases
from .nq_n03 import record
from .joint_rectangle import maximum_rectangle
from .nq_n12_bridge import prefix,posterior,bridges
from .nq_n12_terminal import terminal_label

OUT=core.ROOT/'research/kestrel/nq_n12_r1_20261126';PRIVATE=core.ROOT/'data/databento/nq_n12_r1_20261126'
METHODS=['control','bridge_prior','bridge_posterior']

def prepare():
    control.verify_sources();cc=[c for c in cases() if c['clock']=='00:00'];old={}
    for name in ['development.json','evaluation_private.json']:
        old.update({r['day']:r for r in json.loads((control.PRIVATE/name).read_text()) if r['clock']=='00:00'})
    d=pd.read_parquet(core.DATA,columns=['timestamp','close','high','low','available_at','instrument_id']);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.close,d.high,d.low,core.epoch_seconds(d.available_at),d.instrument_id]);a=a[np.argsort(a[:,0],kind='stable')]
    day=core.daykeys(a[:,0]);cuts=np.r_[0,np.flatnonzero(day[1:]!=day[:-1])+1,len(a)];groups={day[i]:a[i:j] for i,j in zip(cuts[:-1],cuts[1:])}
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);calendar={day:g for day,g in cal.groupby('session')}
    history=[];rows=[];trace=[]
    for c in cc:
        b=groups.get(c['day'],a[:0]);z=calendar[c['day']];start=z.s.min();ctx=prefix(b,c['pub'],start,c['contract'],c['scale'])
        hh=history[-252:];assert all(h['end']<c['pub'] for h in hh)
        future=np.concatenate([np.arange(max(c['pub'],r.s),r.e,300) for r in z.itertuples() if r.e>c['pub']])
        ready=bool(ctx is not None and len(hh)>=60 and len(future)>0);points=None;f=sigma2=weights=None
        if ready:
            np.testing.assert_array_equal(ctx['past'],c['past']);assert ctx['P']==c['anchor']
            f=ctx['prefix_steps']/(ctx['prefix_steps']+len(future));sigma2=max(float(np.median([h['Q'] for h in hh[-20:]])),(.25/c['scale'])**2)
            y=np.array([h['Y'] for h in hh]);paths=bridges(c['day'],y,ctx['P0'],ctx['P'],c['scale'],sigma2,f,len(future))
            points=np.column_stack([np.maximum(paths.max(axis=1),ctx['past'][0]),np.minimum(paths.min(axis=1),ctx['past'][1])])
            weights=posterior(y,(ctx['P']-ctx['P0'])/c['scale'],f,sigma2)
        rows.append({**old[c['day']],'method':'control','bridge_active':False})
        for method in METHODS[1:]:
            if not ready:r={**old[c['day']],'method':method,'bridge_active':False}
            else:
                w=np.full(len(hh),1/len(hh)) if method=='bridge_prior' else weights
                levels,mass=maximum_rectangle(points,20,.25,weights=w,enforce_order=True)
                levels[0]=max(levels[0],c['past'][0]);levels[1]=min(levels[1],c['past'][1])
                r=record(c,method,True,levels,mass,hh[-1]['end'],None);r.update(bridge_active=True)
            rows.append(r)
        trace.append(dict(day=c['day'],publication=c['pub'],context=ctx,D20=c['scale'] if np.isfinite(c['scale']) else None,
            future_steps=len(future),f=f,sigma2=sigma2,donors=[dict(day=h['day'],end=h['end'],contract=h['contract'],Y=h['Y'],Q=h['Q'],D20=h['D20'],P0=h['P0'],close=h['close']) for h in hh],
            posterior_weights=None if weights is None else weights.tolist(),active=ready))
        # Q01 final quality is not a current feature; it gates future source labels only.
        trace[-1]['terminal_label_status']='not_known_Q01_or_missing_prefix'
        if c['target_known'] and ctx is not None:
            expected=np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()])
            label=terminal_label(b,expected,c['contract'],c['scale'],ctx['P0'])
            trace[-1]['terminal_label_status']='admitted_complete_active_grid' if label is not None else 'rejected_terminal_grid'
            if label is not None:
                assert label['end']==c['end']
                history.append(dict(day=c['day'],end=c['end'],contract=c['contract'],Y=label['Y'],Q=label['Q'],D20=c['scale'],P0=ctx['P0'],close=label['close']))
    core.save(PRIVATE/'development.json',[r for r in rows if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in rows if r['cohort']=='evaluation']);core.save(PRIVATE/'source_archive.json',trace)
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),bridge_sha256=core.digest(Path(__file__).with_name('nq_n12_bridge.py')),
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_N12_TERMINAL_BRIDGE_PROTOCOL.md'),control_manifest_sha256=core.digest(control.OUT/'manifest.json'),
        terminal_sha256=core.digest(Path(__file__).with_name('nq_n12_terminal.py')),source_amendment_sha256=core.digest(core.ROOT/'docs/NQ_N12_TERMINAL_SOURCE_AMENDMENT.md'),attempts_cumulative=36,new_level_methods=2,invalid_initial_worker_preserved=True,sessions=2065,holdout_price_rows_read=0))
    print('N12 prepared2065cases; closed historical endpoint labels',len(history))

def verify():
    m=json.loads((OUT/'manifest.json').read_text());control.verify_sources()
    for key,p in [('source_sha256',Path(__file__)),('bridge_sha256',Path(__file__).with_name('nq_n12_bridge.py')),('protocol_sha256',core.ROOT/'docs/NQ_N12_TERMINAL_BRIDGE_PROTOCOL.md'),('control_manifest_sha256',control.OUT/'manifest.json'),('terminal_sha256',Path(__file__).with_name('nq_n12_terminal.py')),('source_amendment_sha256',core.ROOT/'docs/NQ_N12_TERMINAL_SOURCE_AMENDMENT.md')]:assert m[key]==core.digest(p),key

def summary(rows):
    result={}
    for method in METHODS:
        rr=[r for r in rows if r['method']==method];v=core.metrics(rr);g=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None]
        v['bridge_active']=sum(r['bridge_active'] for r in rr);v['geometry']=dict(n=len(g),C_MAE=float(np.mean([x['center_abs'] for x in g])),R_MAE=float(np.mean([x['range_abs'] for x in g])))
        result[method]=v
    return result

def select():
    verify();rows=json.loads((PRIVATE/'development.json').read_text());v=summary([r for r in rows if r['cohort']=='validation'])
    choice=max(METHODS,key=lambda m:(v[m]['joint']['count'],-METHODS.index(m)))
    core.save(OUT/'selection.json',dict(status='frozen_before2024_aggregation_reused_development',choice=choice,validation=v,manifest_sha256=core.digest(OUT/'manifest.json')))
    print('Selected',choice,{k:x['joint']['count'] for k,x in v.items()})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select']);a=p.parse_args();globals()[a.action]()
