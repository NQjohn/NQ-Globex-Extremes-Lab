import argparse
import json
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from . import nq_q01_control as control
from .nq_q01_cases import cases
from .nq_n03 import record
from .nq_n13_tree import PARAMS,fit,predict

OUT=core.ROOT/'research/kestrel/nq_n13_20261126';PRIVATE=core.ROOT/'data/databento/nq_n13_20261126'
METHODS=['control','l2_modal','coverage_modal']

def prepare():
    control.verify_sources();cc=[c for c in cases() if c['clock']=='00:00'];old={}
    for name in ['development.json','evaluation_private.json']:old.update({r['day']:r for r in json.loads((control.PRIVATE/name).read_text()) if r['clock']=='00:00'})
    history=[];frozen=None;fits=[];rows=[];queries=[]
    for c in cc:
        ready=c['features'] is not None and c['past'] is not None and len(history)>=60
        if ready and (frozen is None or frozen['month']!=c['day'][:7]):
            hh=history[-252:];assert all(h['end']<c['pub'] for h in hh)
            x=np.array([h['x'] for h in hh]);y=np.array([h['y'] for h in hh]);eps=np.array([20/h['D20'] for h in hh])
            trees={k:fit(x,y,eps,k,**PARAMS) for k in METHODS[1:]}
            frozen=dict(month=c['day'][:7],fit_cutoff=c['pub'],max_label_end=hh[-1]['end'],history=hh,trees=trees);fits.append(frozen)
        rows.append({**old[c['day']],'method':'control','tree_active':False})
        for method in METHODS[1:]:
            if not ready:r={**old[c['day']],'method':method,'tree_active':False};theta=None
            else:
                assert frozen['fit_cutoff']<=c['pub'] and frozen['max_label_end']<c['pub']
                theta,leaf=predict(frozen['trees'][method],c['features'])
                levels=np.round((c['past']+np.array([theta[0],-theta[1]])*c['scale'])/.25)*.25
                assert levels[0]>=c['past'][0] and levels[1]<=c['past'][1] and levels[0]>=levels[1]
                r=record(c,method,True,levels,None,frozen['max_label_end'],None);r.update(tree_active=True,leaf_n=leaf['n'],training_leaf_successes=leaf['count'])
            rows.append(r);queries.append(dict(day=c['day'],method=method,active=ready,fit_month=None if not ready else frozen['month'],theta=None if theta is None else theta.tolist()))
        # Current labels are never passed to fit/predict; append after both rules.
        if c['y'] is not None:
            y=np.array([(c['target'][0]-c['past'][0])/c['scale'],(c['past'][1]-c['target'][1])/c['scale']]);assert np.all(y>=-1e-9)
            history.append(dict(day=c['day'],end=c['end'],publication=c['pub'],contract=c['contract'],D20=c['scale'],x=c['features'].tolist(),y=y.tolist()))
    core.save(PRIVATE/'development.json',[r for r in rows if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in rows if r['cohort']=='evaluation']);core.save(PRIVATE/'fit_archive.json',fits);core.save(PRIVATE/'queries.json',queries)
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),tree_sha256=core.digest(Path(__file__).with_name('nq_n13_tree.py')),
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_N13_MODAL_TREE_PROTOCOL.md'),control_manifest_sha256=core.digest(control.OUT/'manifest.json'),
        params=PARAMS,monthly_fits=len(fits),attempts_cumulative=38,new_level_methods=2,holdout_price_rows_read=0))
    print('N13 prepared2065cases,monthlyfits',len(fits))

def verify():
    control.verify_sources();m=json.loads((OUT/'manifest.json').read_text())
    for key,p in [('source_sha256',Path(__file__)),('tree_sha256',Path(__file__).with_name('nq_n13_tree.py')),('protocol_sha256',core.ROOT/'docs/NQ_N13_MODAL_TREE_PROTOCOL.md'),('control_manifest_sha256',control.OUT/'manifest.json')]:assert m[key]==core.digest(p),key

def summary(rows):
    out={}
    for method in METHODS:
        rr=[r for r in rows if r['method']==method];m=core.metrics(rr);gg=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None]
        m['tree_active']=sum(r['tree_active'] for r in rr);m['geometry']=dict(n=len(gg),C_MAE=float(np.mean([g['center_abs'] for g in gg])),R_MAE=float(np.mean([g['range_abs'] for g in gg])))
        out[method]=m
    return out

def select():
    verify();rr=json.loads((PRIVATE/'development.json').read_text());v=summary([r for r in rr if r['cohort']=='validation']);choice=max(METHODS,key=lambda k:(v[k]['joint']['count'],-METHODS.index(k)))
    core.save(OUT/'selection.json',dict(status='frozen_before2024_aggregation_reused_development',choice=choice,validation=v,manifest_sha256=core.digest(OUT/'manifest.json')))
    print(choice,{k:x['joint']['count'] for k,x in v.items()})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select']);a=p.parse_args();globals()[a.action]()
