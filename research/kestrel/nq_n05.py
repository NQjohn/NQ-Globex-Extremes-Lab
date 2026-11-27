"""Causal historical-scale normalization of frozen N04 paired errors."""
import argparse
import json
from pathlib import Path
import time
import numpy as np
from scipy.spatial.distance import pdist
from . import nq_n01 as core
from .nq_geometry_cases import cases
from .nq_n03 import placement,record,scenarios
from .nq_n05_diagnostic import OUT,PRIVATE,source_rows

METHODS=['hgb_residual_control','conditional_scale']

def fit_scale(history,x,publication):
    h=history[-252:]
    assert all(r['end']<publication for r in h),'Future label in scale fit'
    if len(h)<60:return None
    xx=np.array([r['x'] for r in h]);target=np.log(np.maximum(np.abs([r['error'] for r in h]),.01))
    mean=xx.mean(axis=0);sd=xx.std(axis=0);sd[sd<1e-9]=1.;zz=(xx-mean)/sd;ym=target.mean(axis=0)
    beta=np.linalg.solve(zz.T@zz+10*np.eye(xx.shape[1]),zz.T@(target-ym))
    raw=ym+(x-mean)/sd@beta;lo=np.log(.05);hi=np.log(2.)
    return dict(scale=np.exp(np.clip(raw,lo,hi)),fit_end=h[-1]['end'],guard=(raw<lo)|(raw>hi),training_n=len(h))

def transport(bank,current_scale,identity=False):
    bank=bank[-252:];errors=np.array([r['error'] for r in bank])
    old_scales=np.ones_like(errors) if identity else np.array([r['scale_at_publication'] for r in bank])
    current=np.ones(2) if identity else np.array(current_scale)
    assert np.isfinite(old_scales).all() and np.all(old_scales>0) and np.all(current>0)
    adjusted=errors/old_scales*current
    if identity:np.testing.assert_array_equal(adjusted,errors)
    return [dict(error=e) for e in adjusted]

def energy_score(raw,c,residuals):
    full=scenarios(raw+np.array([r['error'] for r in residuals]),c)
    xx=np.column_stack([(full.mean(axis=1)-c['anchor'])/c['scale'],np.log((full[:,0]-full[:,1])/c['scale'])])
    return float(np.linalg.norm(xx-c['y'],axis=1).mean()-pdist(xx).sum()/len(xx)**2)

def prepare():
    started=time.monotonic();original=source_rows();cc=cases();hist={c:[] for c in ['18:00','00:00']};ledger=[];scale_archive=[];audit=[]
    source_residual={}
    for name in ['development.json','evaluation_private.json']:
        pp=core.ROOT/f'data/databento/nq_n04_20261126/{name}'
        for r in json.loads(pp.read_text()):
            if r['method']=='hgb_residual':source_residual[(r['day'],r['clock'])]=r
    for i in range(0,len(cc),2):
        pending=[]
        for c in cc[i:i+2]:
            key=c['clock'];hh=hist[key];bank=hh[-252:];r=original[(c['day'],key)];baseline=source_residual[(c['day'],key)]
            raw=None if r['raw_prediction'] is None else np.array(r['raw_prediction'])
            assert all(h['end']<c['pub'] for h in hh)
            if raw is not None:assert r['max_fit_label_end']<c['pub']
            scale=fit_scale(hh,c['features'],c['pub']) if raw is not None else None
            ready=bool(raw is not None and len(bank)>=60)
            assert ready==baseline['forecast']
            active=bool(ready and scale is not None and all(h['scale_at_publication'] is not None for h in bank))
            controls=conditional=None;levels=mass=None
            if ready:
                controls=transport(bank,[1.,1.],identity=True);levels,mass=placement(raw,c,controls)
                np.testing.assert_array_equal(levels,baseline['levels']);assert abs(mass-baseline['training_concentration'])<1e-12
                conditional=transport(bank,scale['scale']) if active else controls
            else:levels=None if baseline['levels'] is None else np.array(baseline['levels'])
            for method in METHODS:
                ll,mm=levels,mass;residuals=controls
                if method=='conditional_scale' and active:ll,mm=placement(raw,c,conditional);residuals=conditional
                row=record(c,method,ready,ll,mm,r['max_fit_label_end'],bank[-1]['end'] if bank else None)
                row.update(raw_prediction=None if raw is None else raw.tolist(),scale_prediction=None if scale is None else scale['scale'].tolist(),
                    scale_fit_end=None if scale is None else scale['fit_end'],scale_guard=None if scale is None else scale['guard'].tolist(),
                    dispersion_mode='control' if method==METHODS[0] else ('conditional_scale' if active else 'identity_warmup_control'),
                    support_n=len(bank),support_days=[h['day'] for h in bank],energy_score=energy_score(raw,c,residuals) if ready and c['y'] is not None else None)
                for name in ['joint','strict_joint','forecast','hit','target_known','level_touch','zone_touch']:
                    if method==METHODS[0]:assert row[name]==baseline[name],(c['day'],name)
                ledger.append(row)
            if raw is not None and c['y'] is not None:
                error=c['y']-raw;s=None if scale is None else scale['scale']
                entry=dict(day=c['day'],clock=key,x=c['features'],error=error,end=c['end'],publication=c['pub'],
                    stage1_fit_end=r['max_fit_label_end'],scale_fit_end=None if scale is None else scale['fit_end'],
                    scale_at_publication=s,standardized_error=None if s is None else error/s)
                assert entry['stage1_fit_end']<entry['publication']<entry['end']
                if s is not None:assert entry['scale_fit_end']<entry['publication']
                pending.append((key,entry))
        for key,entry in pending:
            hist[key].append(entry)
            scale_archive.append({k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in entry.items()})
        if i%400==0:print(f"sessions={i//2+1}/{len(cc)//2}, elapsed={time.monotonic()-started:.1f}s",flush=True)
    for key,h in hist.items():audit.append(dict(clock=key,residuals=len(h),historical_scales=sum(r['scale_at_publication'] is not None for r in h),
        stage1_causal=all(r['stage1_fit_end']<r['publication']<r['end'] for r in h),
        stage2_causal=all(r['scale_fit_end'] is None or r['scale_fit_end']<r['publication'] for r in h)))
    core.save(PRIVATE/'development.json',[r for r in ledger if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in ledger if r['cohort']=='evaluation'])
    core.save(PRIVATE/'scale_archive.json',scale_archive)
    dep={f:core.digest(Path(__file__).with_name(f)) for f in ['nq_n04.py','nq_geometry_cases.py','nq_n03.py','joint_rectangle.py','nq_n05_diagnostic.py']}
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),dependency_sha256=dep,protocol_sha256=core.digest(core.ROOT/'docs/NQ_N05_PROTOCOL.md'),
        price_sha256=core.digest(core.DATA),calendar_sha256=core.digest(core.CAL),stage1_archive_sha256={n:core.digest(core.ROOT/f'data/databento/nq_n04_20261126/{n}') for n in ['development.json','evaluation_private.json']},
        scale_archive_sha256=core.digest(PRIVATE/'scale_archive.json'),audit=audit,control_reproduced_all_rows=True,identity_error_transform_exact=True,
        sessions=len(cc)//2,new_nonduplicate_comparisons=2,control_replays=2,local_level_comparisons_cumulative=24,designated_holdout_rows_read=0))
    print(json.dumps(audit))

def summary(rows):
    result={}
    for clock in ['18:00','00:00']:
        for method in METHODS:
            rr=[r for r in rows if r['clock']==clock and r['method']==method];m=core.metrics(rr)
            gg=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None]
            m['geometry']=dict(n=len(gg),C_MAE=float(np.mean([g['center_abs'] for g in gg])),R_MAE=float(np.mean([g['range_abs'] for g in gg])),
                C_median=float(np.median([g['center_abs'] for g in gg])),R_median=float(np.median([g['range_abs'] for g in gg])))
            es=[r['energy_score'] for r in rr if r['energy_score'] is not None]
            m.update(energy=dict(n=len(es),mean=float(np.mean(es))),active_scale=sum(r['dispersion_mode']=='conditional_scale' for r in rr),
                identity_warmup=sum(r['dispersion_mode']=='identity_warmup_control' for r in rr),
                scale_guards=sum(r['scale_guard'] is not None and any(r['scale_guard']) for r in rr))
            result[clock+'/'+method]=m
    return result

def verify_sources():
    m=json.loads((OUT/'manifest.json').read_text());assert m['source_sha256']==core.digest(Path(__file__))
    assert m['protocol_sha256']==core.digest(core.ROOT/'docs/NQ_N05_PROTOCOL.md')
    for f,sha in m['dependency_sha256'].items():assert sha==core.digest(Path(__file__).with_name(f))

def select():
    verify_sources();rows=json.loads((PRIVATE/'development.json').read_text());results=summary([r for r in rows if r['cohort']=='validation'])
    choices={c:max(METHODS,key=lambda m:(results[c+'/'+m]['joint']['rate'],-METHODS.index(m))) for c in ['18:00','00:00']}
    core.save(OUT/'selection.json',dict(status='frozen_before_N05_2024_aggregation_already_reused',primary='full_session_price_joint',choices=choices,validation=results,manifest_sha256=core.digest(OUT/'manifest.json')))
    print(json.dumps(choices))

def evaluate():
    verify_sources();s=json.loads((OUT/'selection.json').read_text());assert s['manifest_sha256']==core.digest(OUT/'manifest.json')
    results=summary(json.loads((PRIVATE/'evaluation_private.json').read_text()))
    core.save(OUT/'evaluation.json',dict(status='reused2024_not_independent',results=results,selection_sha256=core.digest(OUT/'selection.json'),designated_holdout_rows_read=0))
    print(json.dumps({k:dict(joint=v['joint']['count'],strict=v['strict_joint']['count'],energy=v['energy'],active=v['active_scale'],n=v['sessions']) for k,v in results.items()},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
