"""N07 midnight-only paired extension densities under the fixed40 protocol."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
import numpy as np
import sklearn
from sklearn.ensemble import ExtraTreesRegressor
from . import nq_n01 as core
from .nq_geometry_cases import cases
from .nq_n03 import record
from .nq_n07_density import JointMixture,METHODS,PARAMS

OUT=core.ROOT/'research/kestrel/nq_n07_20261126';PRIVATE=core.ROOT/'data/databento/nq_n07_20261126'
REFERENCE='0806399ff065a3000aca66bdce4927931abfd9c0'

def prepare():
    start=time.monotonic();cc=[c for c in cases() if c['clock']=='00:00'];history=[];ledger=[];queries=[];fits=[];model=JointMixture()
    for i,c in enumerate(cc):
        assert c['day']<'2025-01-01' and all(h['end']<c['pub'] for h in history)
        fit_count=model.fit_count;predictions=model.predict(history,c)
        if model.fit_count!=fit_count:
            fits.append(dict(day=c['day'],fit_publication=model.fit_pub,fit_label_end=model.latest_end,support_days=list(model.days)))
        queries.append(dict(day=c['day'],publication=c['pub'],features=None if c['features'] is None else c['features'].tolist(),
            D20=None if not np.isfinite(c['scale']) else c['scale'],past=None if c['past'] is None else c['past'].tolist(),
            ready=predictions is not None))
        for method in METHODS:
            ready=predictions is not None;levels=mass=None;meta=None
            if ready:
                meta=predictions[method];levels=meta['levels'];mass=meta['mass']
            elif c['anchor'] is not None and np.isfinite(c['scale']):levels=np.round((c['anchor']+np.array([.5,-.5])*c['scale'])/.25)*.25
            row=record(c,method,ready,levels,mass,None if meta is None else meta['fit_label_end'],None)
            row.update(D20=None if not np.isfinite(c['scale']) else c['scale'],density_mode='monthly_snapshot' if ready else 'abstention_warmup_or_missing_context',
                model_fit_publication=None if meta is None else meta['fit_publication'],support_sha256=None if meta is None else meta['support_sha256'],
                support_days=[] if meta is None else meta['support_days'],weights=None if meta is None else meta['weights'].tolist(),
                bandwidth_D20=None if meta is None else meta['bandwidth_D20'].tolist(),effective_support=None if meta is None else meta['neff'],
                state_weights=None if meta is None else meta['state_weights'].tolist(),candidate_shape=None if meta is None else meta['candidate_shape'],
                zones=None if levels is None else [[float(levels[0]-20),float(levels[0]+20)],[float(levels[1]-20),float(levels[1]+20)]],
                kernel_mass_is_calibrated=False)
            ledger.append(row)
        if c['target_known'] and c['features'] is not None and c['past'] is not None and np.isfinite(c['features']).all():
            extensions=np.array([(c['target'][0]-c['past'][0])/c['scale'],(c['past'][1]-c['target'][1])/c['scale']]);assert np.isfinite(extensions).all() and np.all(extensions>=0)
            history.append(dict(day=c['day'],end=c['end'],publication=c['pub'],x=c['features'].tolist(),extensions=extensions.tolist(),
                D20=c['scale'],past=c['past'].tolist(),full_target=c['target'].tolist()))
        if i%200==0:print(f"sessions={i+1}/{len(cc)}, fits={model.fit_count}, elapsed={time.monotonic()-start:.1f}s",flush=True)
    for i in range(0,len(ledger),2):
        a,b=ledger[i:i+2];assert a['forecast']==b['forecast'] and a['support_sha256']==b['support_sha256'] and a['candidate_shape']==b['candidate_shape']
    core.save(PRIVATE/'development.json',[r for r in ledger if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in ledger if r['cohort']=='evaluation'])
    core.save(PRIVATE/'label_archive.json',history);core.save(PRIVATE/'query_archive.json',queries);core.save(PRIVATE/'fit_archive.json',fits)
    reference_files=['configs/midnight_smooth_v12.json','docs/MIDNIGHT_SMOOTH_V12_PROTOCOL.md','src/models/smooth_rectangle_v12.py','src/models/extension_distributions.py']
    reference_hashes={}
    for file in reference_files:
        raw=subprocess.check_output(['git','-C',str(core.LAB),'show',REFERENCE+':'+file]);reference_hashes[file]=hashlib.sha256(raw).hexdigest()
    dep={f:core.digest(Path(__file__).with_name(f)) for f in ['nq_n07_density.py','nq_geometry_cases.py','nq_n03.py','nq_n01.py']}
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),dependency_sha256=dep,protocol_sha256=core.digest(core.ROOT/'docs/NQ_N07_PROTOCOL.md'),
        price_sha256=core.digest(core.DATA),calendar_sha256=core.digest(core.CAL),sklearn_version=sklearn.__version__,full_forest_params=ExtraTreesRegressor(**PARAMS).get_params(),threads=1,
        reference_experiment='EXP-20261125-022',reference_commit=REFERENCE,reference_frozen_sha256=reference_hashes,
        private_archive_sha256={f:core.digest(PRIVATE/f) for f in ['label_archive.json','query_archive.json','fit_archive.json']},
        scheduled_sessions=len(cc),known_targets=sum(c['target_known'] for c in cc),monthly_fits=len(fits),all_fit_labels_closed=all(f['fit_label_end']<f['fit_publication'] for f in fits),
        same_support_and_candidates=True,new_distinct_level_comparisons=2,local_distinct_level_comparisons_cumulative=28,designated_holdout_rows_read=0))
    print(json.dumps(dict(sessions=len(cc),monthly_fits=len(fits),closed_labels=len(history))))

def summary(rows):
    result={}
    for method in METHODS:
        rr=[r for r in rows if r['method']==method];m=core.metrics(rr);gg=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None]
        m['geometry']=dict(n=len(gg),C_MAE=float(np.mean([g['center_abs'] for g in gg])),R_MAE=float(np.mean([g['range_abs'] for g in gg])),C_median=float(np.median([g['center_abs'] for g in gg])),R_median=float(np.median([g['range_abs'] for g in gg])))
        p=[r for r in rr if r['forecast']]
        m['density']=dict(neff_quantiles=np.quantile([r['effective_support'] for r in p],[0,.5,1]).tolist(),bandwidth_D20_quantiles=np.quantile([r['bandwidth_D20'] for r in p],[0,.5,1],axis=0).tolist(),
            candidate_pairs_quantiles=np.quantile([np.prod(r['candidate_shape']) for r in p],[0,.5,1]).tolist(),mass_mean=float(np.mean([r['training_concentration'] for r in p])),monthly_fits_seen=len(set(r['model_fit_publication'] for r in p)))
        result['00:00/'+method]=m
    return result

def verify_sources():
    m=json.loads((OUT/'manifest.json').read_text());assert m['source_sha256']==core.digest(Path(__file__))
    assert m['protocol_sha256']==core.digest(core.ROOT/'docs/NQ_N07_PROTOCOL.md')
    for f,sha in m['dependency_sha256'].items():assert sha==core.digest(Path(__file__).with_name(f))

def select():
    verify_sources();rows=json.loads((PRIVATE/'development.json').read_text());results=summary([r for r in rows if r['cohort']=='validation'])
    choice=max(METHODS,key=lambda m:(results['00:00/'+m]['joint']['rate'],-METHODS.index(m)))
    core.save(OUT/'selection.json',dict(status='frozen_before_N07_2024_aggregation_already_reused',primary='full_session_price_joint',choices={'00:00':choice},validation=results,manifest_sha256=core.digest(OUT/'manifest.json')));print(choice)

def evaluate():
    verify_sources();s=json.loads((OUT/'selection.json').read_text());assert s['manifest_sha256']==core.digest(OUT/'manifest.json')
    results=summary(json.loads((PRIVATE/'evaluation_private.json').read_text()))
    core.save(OUT/'evaluation.json',dict(status='reused2024_not_independent',results=results,selection_sha256=core.digest(OUT/'selection.json'),designated_holdout_rows_read=0))
    print(json.dumps({k:dict(joint=v['joint']['count'],strict=v['strict_joint']['count'],n=v['sessions'],frequency=v['forecast_frequency']) for k,v in results.items()},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
