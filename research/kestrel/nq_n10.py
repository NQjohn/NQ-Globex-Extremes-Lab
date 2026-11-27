"""Event-time reweighting of identical archived Q01 paired prequential errors."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_q01_control as control
from .nq_q01_cases import cases
from .nq_n03 import scenarios,record
from .joint_rectangle import maximum_rectangle
from .nq_n10_events import events,placebo,weights

OUT=core.ROOT/'research/kestrel/nq_n10_20261126';PRIVATE=core.ROOT/'data/databento/nq_n10_20261126'
METHODS=['control','placebo','event']

def prepare():
    control.verify_sources();cc=[c for c in cases() if c['clock']=='00:00'];old={}
    for name in ['development.json','evaluation_private.json']:
        for r in json.loads((control.PRIVATE/name).read_text()):
            if r['clock']=='00:00':old[r['day']]=r
    d=pd.read_parquet(core.DATA,columns=['timestamp','close','available_at','instrument_id']);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.close,core.epoch_seconds(d.available_at),d.instrument_id]);a=a[np.argsort(a[:,0],kind='stable')]
    day=core.daykeys(a[:,0]);cuts=np.r_[0,np.flatnonzero(day[1:]!=day[:-1])+1,len(a)];groups={day[i]:a[i:j] for i,j in zip(cuts[:-1],cuts[1:])}
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);starts=cal.groupby('session').s.min().to_dict()
    bank=[];rows=[];trace=[];archives=[]
    for c in cc:
        base=old[c['day']];ctx=events(groups.get(c['day'],a[:0]),c['pub'],starts[c['day']],c['contract'],c['scale']);ctx['placebo']=placebo(ctx['sequence'],c['day'])
        trace.append(dict(day=c['day'],publication=c['pub'],contract=c['contract'],D20=c['scale'] if np.isfinite(c['scale']) else None,**ctx))
        bb=bank[-252:];assert all(b['end']<c['pub'] and b['fit_end']<b['publication']<b['end'] for b in bb)
        raw=None if base['raw_prediction'] is None else np.array(base['raw_prediction'])
        if base['forecast']:
            assert len(bb)>=60
            uniform,mass=maximum_rectangle(scenarios(raw+np.array([b['error'] for b in bb]),c),20,.25,enforce_order=True)
            if c['past'] is not None:uniform[0]=max(uniform[0],c['past'][0]);uniform[1]=min(uniform[1],c['past'][1])
            np.testing.assert_array_equal(uniform,base['levels']);assert abs(mass-base['training_concentration'])<1e-10
        for method in METHODS:
            r={**base,'method':method,'event_active':False};ww=np.full(len(bb),1/len(bb)) if bb else np.array([])
            if method!='control' and base['forecast']:
                ww,active=weights(ctx,bb,method);r['event_active']=active
                if active:
                    levels,mass=maximum_rectangle(scenarios(raw+np.array([b['error'] for b in bb]),c),20,.25,weights=ww,enforce_order=True)
                    if c['past'] is not None:levels[0]=max(levels[0],c['past'][0]);levels[1]=min(levels[1],c['past'][1])
                    r=record(c,method,True,levels,mass,base['max_fit_label_end'],base['max_residual_label_end'])
                    r.update(raw_prediction=base['raw_prediction'],event_active=True)
            rows.append(r)
            if method!='control':archives.append(dict(day=c['day'],method=method,active=r['event_active'],donor_days=[b['day'] for b in bb],weights=ww.tolist(),max_label_end=bb[-1]['end'] if bb else None))
        if c['y'] is not None and raw is not None:
            bank.append(dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=base['max_fit_label_end'],context=ctx))
    core.save(PRIVATE/'development.json',[r for r in rows if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in rows if r['cohort']=='evaluation'])
    core.save(PRIVATE/'contexts.json',trace);core.save(PRIVATE/'weight_archive.json',archives)
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),events_sha256=core.digest(Path(__file__).with_name('nq_n10_events.py')),
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_N10_EVENT_PROTOCOL.md'),control_manifest_sha256=core.digest(control.OUT/'manifest.json'),
        attempts_cumulative=34,new_methods=2,replay_exact=True,holdout_price_rows_read=0))
    print('Prepared2065 midnight cases; control replay exact; paired bank',len(bank))

def summary(rows):
    out={}
    for method in METHODS:
        rr=[r for r in rows if r['method']==method];m=core.metrics(rr);g=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None]
        m['geometry']=dict(n=len(g),C_MAE=float(np.mean([v['center_abs'] for v in g])),R_MAE=float(np.mean([v['range_abs'] for v in g])))
        m['event_active']=sum(r['event_active'] for r in rr);out[method]=m
    return out

def select():
    rows=json.loads((PRIVATE/'development.json').read_text());v=summary([r for r in rows if r['cohort']=='validation'])
    choice=max(METHODS,key=lambda m:(v[m]['joint']['count'],-METHODS.index(m)))
    core.save(OUT/'selection.json',dict(status='frozen_before2024_aggregation_reused_development',choice=choice,validation=v,manifest_sha256=core.digest(OUT/'manifest.json')))
    print('Selected',choice,{k:v['joint']['count'] for k,v in v.items()})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select']);a=p.parse_args();globals()[a.action]()
