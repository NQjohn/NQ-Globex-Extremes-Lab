"""N08 weekday-information versus dimension control, separate causal banks."""
import argparse
import json
from pathlib import Path
import time
import numpy as np
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from . import nq_n01 as core
from . import nq_n04
from .nq_geometry_cases import cases
from .nq_n03 import placement,record
from .nq_n08_features import KINDS,augmented,predict_raw,weekday_coordinates

OUT=core.ROOT/'research/kestrel/nq_n08_20261126';PRIVATE=core.ROOT/'data/databento/nq_n08_20261126'
METHODS=['control11','blank13','weekday13']

def controls():
    nq_n04.verify_sources();hashes=json.loads((core.ROOT/'research/kestrel/nq_c01_20261126/evaluation.json').read_text())['source_archive_sha256'];rows=[]
    for name in ['development.json','evaluation_private.json']:
        p=nq_n04.PRIVATE/name;assert core.digest(p)==hashes['nq_n04/'+name];rows+=json.loads(p.read_text())
    return {(r['day'],r['clock'],r['method']):r for r in rows}

def prepare():
    start=time.monotonic();old=controls();cc=cases();hist={(clock,k):[] for clock in ['18:00','00:00'] for k in KINDS};banks={key:[] for key in hist};cb={c:[] for c in ['18:00','00:00']};ledger=[];samples=[];fits={k:0 for k in KINDS}
    for i in range(0,len(cc),2):
        pending=[];pending_control=[]
        for c in cc[i:i+2]:
            clock=c['clock'];baseline=old[(c['day'],clock,'hgb_residual')];point=old[(c['day'],clock,'hgb_point')];oldraw=None if point['raw_prediction'] is None else np.array(point['raw_prediction']);raws={};fit_ends={}
            assert all(r['end']<c['pub'] for r in cb[clock]);ready=baseline['forecast']
            for kind in KINDS:
                key=(clock,kind);hh=hist[key];bank=banks[key]
                assert all(r['end']<c['pub'] for r in hh+bank);assert [r['day'] for r in bank]==[r['day'] for r in cb[clock]]
                raw=predict_raw(hh,c,kind);raws[kind]=raw;fit_ends[kind]=None if raw is None else hh[-1]['end']
                assert (raw is not None)==point['forecast'];assert ready==bool(raw is not None and len(bank)>=60)
                if raw is not None:assert fit_ends[kind]<c['pub'];fits[kind]+=2
                if c['y'] is not None:
                    entry=dict(day=c['day'],x=augmented(c,kind),y=c['y'],end=c['end'])
                    residual=None if raw is None else dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=fit_ends[kind])
                    pending.append((key,entry,residual))
            if c['y'] is not None and oldraw is not None:pending_control.append((clock,dict(day=c['day'],error=c['y']-oldraw,end=c['end'])))
            control_levels=None if baseline['levels'] is None else np.array(baseline['levels']);control_mass=baseline['training_concentration']
            if ready:
                replay,mass=placement(oldraw,c,cb[clock][-252:]);np.testing.assert_array_equal(replay,control_levels);assert abs(mass-control_mass)<1e-12
            for method in METHODS:
                levels,mass=control_levels,control_mass;raw=oldraw;fit_end=point['max_fit_label_end'];bank=cb[clock]
                if method!='control11':
                    raw=raws[method];fit_end=fit_ends[method];bank=banks[(clock,method)]
                    if ready:levels,mass=placement(raw,c,bank[-252:])
                row=record(c,method,ready,levels,mass,fit_end,bank[-1]['end'] if bank else None)
                row.update(raw_prediction=None if raw is None else raw.tolist(),target_session_date=c['day'],weekday_coordinates=weekday_coordinates(c['day']).tolist(),
                    extra_columns=[] if method=='control11' else ([0.,0.] if method=='blank13' else weekday_coordinates(c['day']).tolist()),
                    support_days=[r['day'] for r in bank[-252:]],feature_count=11 if method=='control11' else 13)
                if method=='control11':
                    for key in ['levels','joint','strict_joint','hit','forecast','error','target_known','level_touch','zone_touch']:assert row[key]==baseline[key]
                ledger.append(row)
            samples.append(dict(day=c['day'],clock=clock,publication=c['pub'],end=c['end'],base_features=None if c['features'] is None else c['features'].tolist(),
                blank13=None if c['features'] is None else augmented(c,'blank13').tolist(),weekday13=None if c['features'] is None else augmented(c,'weekday13').tolist(),
                y=None if c['y'] is None else c['y'].tolist(),D20=None if not np.isfinite(c['scale']) else c['scale'],anchor=c['anchor'],contract=None if c['contract'] is None else int(c['contract'])))
        # Both clocks and both new branches have been predicted before any current label enters.
        for key,h,residual in pending:
            hist[key].append(h)
            if residual is not None:
                assert residual['fit_end']<residual['publication']<residual['end'];banks[key].append(residual)
        for clock,r in pending_control:cb[clock].append(r)
        if i%200==0:print(f"sessions={i//2+1}/{len(cc)//2}, fits={sum(fits.values())}, elapsed={time.monotonic()-start:.1f}s",flush=True)
    core.save(PRIVATE/'development.json',[r for r in ledger if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in ledger if r['cohort']=='evaluation'])
    core.save(PRIVATE/'samples.json',samples)
    bank_archive=[dict(clock=clock,method=kind,**{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in r.items()}) for (clock,kind),bb in banks.items() for r in bb]
    core.save(PRIVATE/'bank_archive.json',bank_archive)
    dep={f:core.digest(Path(__file__).with_name(f)) for f in ['nq_n08_features.py','nq_n04.py','nq_geometry_cases.py','nq_n03.py','joint_rectangle.py']}
    audit=[dict(clock=clock,method=kind,residuals=len(bb),all_prequential=all(r['fit_end']<r['publication']<r['end'] for r in bb),same_dates_as_control=[r['day'] for r in bb]==[r['day'] for r in cb[clock]]) for (clock,kind),bb in banks.items()]
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),dependency_sha256=dep,protocol_sha256=core.digest(core.ROOT/'docs/NQ_N08_PROTOCOL.md'),
        price_sha256=core.digest(core.DATA),calendar_sha256=core.digest(core.CAL),sklearn_version=sklearn.__version__,numpy_version=np.__version__,full_HGB_params=HistGradientBoostingRegressor(**nq_n04.PARAMS).get_params(),threads=1,
        target_model_fits=fits,audit=audit,control_exact_N04=True,private_archive_sha256={f:core.digest(PRIVATE/f) for f in ['samples.json','bank_archive.json']},
        control_archive_sha256={f:core.digest(nq_n04.PRIVATE/f) for f in ['development.json','evaluation_private.json']},
        new_evaluations_preannounced=4,control_replays=2,local_level_evaluations_cumulative=32,duplicate_rule='Report exact raw and publication duplicates separately; do not erase attempts or claim independent confirmation',designated_holdout_rows_read=0))
    print(json.dumps(audit))

def summary(rows):
    result={}
    for clock in ['18:00','00:00']:
        for method in METHODS:
            rr=[r for r in rows if r['clock']==clock and r['method']==method];m=core.metrics(rr);gg=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None]
            m['geometry']=dict(n=len(gg),C_MAE=float(np.mean([g['center_abs'] for g in gg])),R_MAE=float(np.mean([g['range_abs'] for g in gg])),C_median=float(np.median([g['center_abs'] for g in gg])),R_median=float(np.median([g['range_abs'] for g in gg])))
            result[clock+'/'+method]=m
    return result

def verify_sources():
    m=json.loads((OUT/'manifest.json').read_text());assert m['source_sha256']==core.digest(Path(__file__))
    assert m['protocol_sha256']==core.digest(core.ROOT/'docs/NQ_N08_PROTOCOL.md')
    for f,sha in m['dependency_sha256'].items():assert sha==core.digest(Path(__file__).with_name(f))

def select():
    verify_sources();rows=json.loads((PRIVATE/'development.json').read_text());results=summary([r for r in rows if r['cohort']=='validation'])
    choices={c:max(METHODS,key=lambda m:(results[c+'/'+m]['joint']['rate'],-METHODS.index(m))) for c in ['18:00','00:00']}
    core.save(OUT/'selection.json',dict(status='frozen_before_N08_2024_aggregation_already_reused',primary='full_session_price_joint',choices=choices,validation=results,manifest_sha256=core.digest(OUT/'manifest.json')));print(json.dumps(choices))

def evaluate():
    verify_sources();s=json.loads((OUT/'selection.json').read_text());assert s['manifest_sha256']==core.digest(OUT/'manifest.json')
    results=summary(json.loads((PRIVATE/'evaluation_private.json').read_text()))
    core.save(OUT/'evaluation.json',dict(status='reused2024_not_independent',results=results,selection_sha256=core.digest(OUT/'selection.json'),designated_holdout_rows_read=0))
    print(json.dumps({k:dict(joint=v['joint']['count'],strict=v['strict_joint']['count'],n=v['sessions']) for k,v in results.items()},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
