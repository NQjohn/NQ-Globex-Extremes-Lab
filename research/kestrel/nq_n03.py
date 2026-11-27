"""Frozen full-session centre/log-range regression and prequential transport."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from .nq_geometry_cases import cases,cr_errors,OUT,PRIVATE
from .joint_rectangle import maximum_rectangle

METHODS=['ridge_point','ridge_residual','ridge_path_residual']

def ridge(history,x):
    history=history[-252:];xx=np.array([h['x'] for h in history]);yy=np.array([h['y'] for h in history])
    mean=xx.mean(axis=0);sd=xx.std(axis=0);sd[sd<1e-9]=1
    z=(xx-mean)/sd;ym=yy.mean(axis=0)
    beta=np.linalg.solve(z.T@z+10*np.eye(z.shape[1]),z.T@(yy-ym))
    return ym+(x-mean)/sd@beta

def scenarios(z,c):
    z=np.atleast_2d(z);center=c['anchor']+c['scale']*z[:,0]
    width=np.maximum(.25,c['scale']*np.exp(np.clip(z[:,1],-10,10)))
    h=np.column_stack([center+width/2,center-width/2])
    if c['past'] is not None:
        h[:,0]=np.maximum(h[:,0],c['past'][0]);h[:,1]=np.minimum(h[:,1],c['past'][1])
    return h

def placement(z,c,residuals=None):
    points=scenarios(z if residuals is None else z+np.array([r['error'] for r in residuals[-252:]]),c)
    if residuals is None:levels=np.round(points[0]/.25)*.25;mass=None
    else:levels,mass=maximum_rectangle(points,20,.25,enforce_order=True)
    if c['past'] is not None:
        levels[0]=max(levels[0],c['past'][0]);levels[1]=min(levels[1],c['past'][1])
    assert levels[0]>=levels[1] and np.allclose(levels/.25,np.round(levels/.25))
    return levels,mass

def record(c,method,ready,levels,mass,fit_end=None,residual_end=None):
    known=c['target_known'];error=None if levels is None or not known else abs(levels-c['target'])
    hit=[False,False] if error is None else (error<=20+1e-8).tolist()
    fe=None if levels is None or c['future_target'] is None else abs(levels-c['future_target'])
    future=bool(known and np.all(c['first']>c['pub']));post=c['post']
    touches=[];zones=[]
    for i in range(2):
        touches.append(bool(levels is not None and len(post) and np.any((post[:,2]<=levels[i]+1e-8)&(post[:,1]>=levels[i]-1e-8))))
        zones.append(bool(levels is not None and len(post) and np.any((post[:,2]<=levels[i]+20+1e-8)&(post[:,1]>=levels[i]-20-1e-8))))
    geometry=None if error is None else cr_errors(levels,c['target'])
    if geometry is not None:assert abs(max(error)-geometry['joint_error'])<1e-7
    return dict(day=c['day'],cohort=c['cohort'],clock=c['clock'],method=method,contract=None if c['contract'] is None else int(c['contract']),
        publication_utc=pd.Timestamp(c['pub'],unit='s',tz='UTC').isoformat(),levels=None if levels is None else levels.tolist(),
        anchor=c['anchor'],anchor_age_seconds=c['anchor_age_seconds'],confidence='unverified',training_concentration=mass,
        max_fit_label_end=fit_end,max_residual_label_end=residual_end,forecast=bool(ready),fallback_or_abstention=not ready,
        target_known=known,calendar_verified=c['calendar_verified'],error=None if error is None else error.tolist(),hit=hit,
        diagnostic_joint=bool(all(hit)),joint=bool(ready and all(hit)),strict_joint=bool(ready and all(hit) and future),
        both_future=future,first_H_future=bool(known and c['first'][0]>c['pub']),first_L_future=bool(known and c['first'][1]>c['pub']),
        boundary=bool(known and np.any(c['first']==c['pub'])),future_joint=bool(ready and fe is not None and np.all(fe<=20+1e-8)),
        level_touch=touches,zone_touch=zones,geometry=geometry,
        brackets_known_anchor=bool(levels is not None and levels[1]<=c['anchor']<=levels[0]))

def prepare():
    cc=cases();hist={(clock,p):[] for clock in ['18:00','00:00'] for p in ['base','path']};banks={k:[] for k in hist};ledger=[];audit=[]
    for i in range(0,len(cc),2):
        pending=[]
        for c in cc[i:i+2]:
            raw={};ends={}
            for p,nx in [('base',7),('path',11)]:
                key=(c['clock'],p);hh=hist[key];bank=banks[key]
                assert all(h['end']<c['pub'] for h in hh) and all(b['end']<c['pub'] for b in bank)
                if c['features'] is not None and len(hh)>=60:
                    raw[p]=ridge(hh,c['features'][:nx]);ends[p]=hh[-1]['end']
                if c['y'] is not None:
                    h=dict(x=c['features'][:nx],y=c['y'],end=c['end'])
                    residual=None
                    if p in raw:
                        residual=dict(error=c['y']-raw[p],end=c['end'],publication=c['pub'],fit_end=ends[p])
                        assert residual['fit_end']<residual['publication']<residual['end']
                    pending.append((key,h,residual))
            for method in METHODS:
                p='path' if method=='ridge_path_residual' else 'base';bank=banks[(c['clock'],p)]
                use_bank=method!='ridge_point';ready=p in raw and (not use_bank or len(bank)>=60)
                levels=mass=None
                if ready:levels,mass=placement(raw[p],c,bank if use_bank else None)
                elif c['anchor'] is not None and np.isfinite(c['scale']):levels=np.round((c['anchor']+np.array([.5,-.5])*c['scale'])/.25)*.25
                ledger.append(record(c,method,ready,levels,mass,ends.get(p),bank[-1]['end'] if use_bank and bank else None))
        for key,h,residual in pending:
            hist[key].append(h)
            if residual is not None:banks[key].append(residual)
    for key,bank in banks.items():audit.append(dict(clock=key[0],features=key[1],residual_count=len(bank),all_prequential=all(b['fit_end']<b['publication']<b['end'] for b in bank)))
    core.save(PRIVATE/'development.json',[r for r in ledger if r['cohort']!='evaluation'])
    core.save(PRIVATE/'evaluation_private.json',[r for r in ledger if r['cohort']=='evaluation'])
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),cases_sha256=core.digest(Path(__file__).with_name('nq_geometry_cases.py')),
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_N03_PROTOCOL.md'),price_sha256=core.digest(core.DATA),calendar_sha256=core.digest(core.CAL),
        residual_audit=audit,sessions=len(cc)//2,attempts_cumulative=18,designated_holdout_rows_read=0))
    print(json.dumps(audit,indent=2))

def summary(rows):
    out={}
    for clock in ['18:00','00:00']:
        for method in METHODS:
            rr=[r for r in rows if r['clock']==clock and r['method']==method];m=core.metrics(rr)
            gg=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None]
            m['geometry']=dict(n=len(gg),C_MAE=float(np.mean([g['center_abs'] for g in gg])),R_MAE=float(np.mean([g['range_abs'] for g in gg])),
                C_median=float(np.median([g['center_abs'] for g in gg])),R_median=float(np.median([g['range_abs'] for g in gg])))
            m['brackets_known_anchor']=sum(r['brackets_known_anchor'] for r in rr)
            out[clock+'/'+method]=m
    return out

def select():
    rows=json.loads((PRIVATE/'development.json').read_text());results=summary([r for r in rows if r['cohort']=='validation'])
    choices={c:max(METHODS,key=lambda m:(results[c+'/'+m]['strict_joint']['rate'],-METHODS.index(m))) for c in ['18:00','00:00']}
    core.save(OUT/'selection.json',dict(status='frozen_before_N03_2024_aggregation_2024_already_reused',choices=choices,validation=results,manifest_sha256=core.digest(OUT/'manifest.json')))
    print(json.dumps(choices))

def evaluate():
    manifest=json.loads((OUT/'manifest.json').read_text());assert manifest['source_sha256']==core.digest(Path(__file__))
    assert manifest['cases_sha256']==core.digest(Path(__file__).with_name('nq_geometry_cases.py'))
    s=json.loads((OUT/'selection.json').read_text());assert s['manifest_sha256']==core.digest(OUT/'manifest.json')
    results=summary(json.loads((PRIVATE/'evaluation_private.json').read_text()))
    core.save(OUT/'evaluation.json',dict(status='reused_2024_development_not_independent_test',results=results,selection_sha256=core.digest(OUT/'selection.json'),designated_holdout_rows_read=0))
    print(json.dumps({k:dict(joint=v['joint']['count'],strict=v['strict_joint']['count'],H=v['H']['captures'],L=v['L']['captures'],n=v['sessions'],geometry=v['geometry']) for k,v in results.items()},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
