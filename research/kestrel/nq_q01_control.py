"""N04: fixed nonlinear C/log(R) regressors; shared point/residual fits."""
import os
for _name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[_name]='1'
import argparse
import json
from pathlib import Path
import time
import numpy as np
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from . import nq_n01 as core
from .nq_q01_cases import cases
from .nq_n03 import placement,record

OUT=core.ROOT/'research/kestrel/nq_q01_control_20261126';PRIVATE=core.ROOT/'data/databento/nq_q01_control_20261126'
METHODS=['hgb_residual']
PARAMS=dict(loss='squared_error',learning_rate=.05,max_iter=80,max_leaf_nodes=7,min_samples_leaf=25,
    l2_regularization=10,max_bins=64,early_stopping=False,random_state=26026)

def nonlinear(history,x):
    h=history[-252:];xx=np.array([r['x'] for r in h]);yy=np.array([r['y'] for r in h]);result=[]
    with threadpool_limits(limits=1):
        for j in range(2):
            model=HistGradientBoostingRegressor(**PARAMS);model.fit(xx,yy[:,j]);result.append(float(model.predict(x[None,:])[0]))
    return np.array(result)

def prepare():
    started=time.monotonic();cc=cases();hist={c:[] for c in ['18:00','00:00']};banks={c:[] for c in hist};ledger=[];fits=0
    for i in range(0,len(cc),2):
        pending=[]
        for c in cc[i:i+2]:
            clock=c['clock'];hh=hist[clock];bank=banks[clock];raw=None;fit_end=None
            assert all(h['end']<c['pub'] for h in hh) and all(b['end']<c['pub'] for b in bank)
            if c['features'] is not None and len(hh)>=60:
                raw=nonlinear(hh,c['features']);fit_end=hh[-1]['end'];fits+=2
            if c['y'] is not None:
                h=dict(x=c['features'],y=c['y'],end=c['end']);residual=None
                if raw is not None:
                    residual=dict(error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=fit_end)
                    assert fit_end<c['pub']<c['end']
                pending.append((clock,h,residual))
            for method in METHODS:
                use_bank=method=='hgb_residual';ready=raw is not None and (not use_bank or len(bank)>=60);levels=mass=None
                if ready:levels,mass=placement(raw,c,bank if use_bank else None)
                elif c['anchor'] is not None and np.isfinite(c['scale']):levels=np.round((c['anchor']+np.array([.5,-.5])*c['scale'])/.25)*.25
                r=record(c,method,ready,levels,mass,fit_end,bank[-1]['end'] if use_bank and bank else None)
                r['raw_prediction']=None if raw is None else raw.tolist();ledger.append(r)
        for clock,h,residual in pending:
            hist[clock].append(h)
            if residual is not None:banks[clock].append(residual)
        if i%200==0:print(f"sessions={i//2+1}/{len(cc)//2} elapsed={time.monotonic()-started:.1f}s",flush=True)
    audit=[dict(clock=k,residual_count=len(b),all_prequential=all(r['fit_end']<r['publication']<r['end'] for r in b)) for k,b in banks.items()]

    core.save(PRIVATE/'development.json',[r for r in ledger if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in ledger if r['cohort']=='evaluation'])
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),cases_sha256=core.digest(Path(__file__).with_name('nq_q01_cases.py')),
        placement_sha256=core.digest(Path(__file__).with_name('nq_n03.py')),optimizer_sha256=core.digest(Path(__file__).with_name('joint_rectangle.py')),
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_Q01_PROTOCOL.md'),price_sha256=core.digest(core.DATA),calendar_sha256=core.digest(core.CAL),
        sklearn_version=sklearn.__version__,model_params=HistGradientBoostingRegressor(**PARAMS).get_params(),threads=1,
        target_model_fits=fits,residual_audit=audit,shared_raw_predictions=True,sessions=len(cc)//2,attempts_cumulative=32,quality_replay_evaluations=2,designated_holdout_rows_read=0))
    print(json.dumps(audit))

def summary(rows):
    out={}
    for clock in ['18:00','00:00']:
        for method in METHODS:
            rr=[r for r in rows if r['clock']==clock and r['method']==method];m=core.metrics(rr)
            gg=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None]
            m['geometry']=dict(n=len(gg),C_MAE=float(np.mean([g['center_abs'] for g in gg])),R_MAE=float(np.mean([g['range_abs'] for g in gg])),
                C_median=float(np.median([g['center_abs'] for g in gg])),R_median=float(np.median([g['range_abs'] for g in gg])))
            m['brackets_known_anchor']=sum(r['brackets_known_anchor'] for r in rr);out[clock+'/'+method]=m
    return out

def verify_sources():
    m=json.loads((OUT/'manifest.json').read_text())
    for key,file in [('source_sha256','nq_q01_control.py'),('cases_sha256','nq_q01_cases.py'),('placement_sha256','nq_n03.py'),('optimizer_sha256','joint_rectangle.py')]:
        assert m[key]==core.digest(Path(__file__).with_name(file))
    assert m['protocol_sha256']==core.digest(core.ROOT/'docs/NQ_Q01_PROTOCOL.md')

def select():
    verify_sources();rr=json.loads((PRIVATE/'development.json').read_text());results=summary([r for r in rr if r['cohort']=='validation'])
    choices={c:max(METHODS,key=lambda m:(results[c+'/'+m]['joint']['rate'],-METHODS.index(m))) for c in ['18:00','00:00']}
    core.save(OUT/'selection.json',dict(status='frozen_before_N04_2024_aggregation_already_reused',choices=choices,validation=results,manifest_sha256=core.digest(OUT/'manifest.json')))
    print(json.dumps(choices))

def evaluate():
    verify_sources();s=json.loads((OUT/'selection.json').read_text());assert s['manifest_sha256']==core.digest(OUT/'manifest.json')
    results=summary(json.loads((PRIVATE/'evaluation_private.json').read_text()))
    core.save(OUT/'evaluation.json',dict(status='reused2024_not_independent',results=results,selection_sha256=core.digest(OUT/'selection.json'),designated_holdout_rows_read=0))
    print(json.dumps({k:dict(joint=v['joint']['count'],strict=v['strict_joint']['count'],n=v['sessions']) for k,v in results.items()},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
