"""Controlled N04 HGB residual model with exactly three multiday features."""
import argparse
import json
from pathlib import Path
import time
import numpy as np
from . import nq_n01 as core
from . import nq_n04
from .nq_n03 import placement,record
from .nq_n06_features import build_cases,control_rows

OUT=core.ROOT/'research/kestrel/nq_n06_20261126';PRIVATE=core.ROOT/'data/databento/nq_n06_20261126'
METHODS=['hgb_control11','hgb_multiday14']

def prepare():
    start=time.monotonic();original=control_rows();cc,records,feature_audit=build_cases()
    histories={c:[] for c in ['18:00','00:00']};banks={c:[] for c in histories};control_banks={c:[] for c in histories};ledger=[];fits=0
    for i in range(0,len(cc),2):
        pending=[]
        for c in cc[i:i+2]:
            clock=c['clock'];oldpoint=original[(c['day'],clock,'hgb_point')];old=original[(c['day'],clock,'hgb_residual')]
            hh=histories[clock];bb=banks[clock];cb=control_banks[clock];oldraw=None if oldpoint['raw_prediction'] is None else np.array(oldpoint['raw_prediction'])
            assert [r['day'] for r in bb]==[r['day'] for r in cb]
            assert all(r['end']<c['pub'] for r in hh+bb+cb)
            pool=hh[-252:];fit_ok=bool(c['features14'] is not None and len(pool)>=60 and all(h['x'] is not None for h in pool))
            raw=oldraw;fit_end=oldpoint['max_fit_label_end']
            if fit_ok:raw=nq_n04.nonlinear(pool,c['features14']);fit_end=pool[-1]['end'];fits+=2
            if raw is not None:assert fit_end<c['pub']
            ready=old['forecast'];assert ready==bool(oldraw is not None and len(cb)>=60)
            levels=None if old['levels'] is None else np.array(old['levels']);mass=old['training_concentration']
            if ready:
                replay,concentration=placement(oldraw,c,cb[-252:]);np.testing.assert_array_equal(replay,levels);assert abs(concentration-mass)<1e-12
            for method in METHODS:
                ll,mm=levels,mass;query_raw=oldraw
                if method=='hgb_multiday14':
                    query_raw=raw
                    if ready and fit_ok:
                        assert len(bb)>=60;ll,mm=placement(raw,c,bb[-252:])
                row=record(c,method,ready,ll,mm,oldpoint['max_fit_label_end'] if method==METHODS[0] else fit_end,cb[-1]['end'] if cb else None)
                agg=c['aggregate'];row.update(raw_prediction=None if query_raw is None else query_raw.tolist(),
                    feature_mode='control11' if method==METHODS[0] else ('multiday14' if fit_ok else 'fallback_control'),
                    multiday_available=c['features14'] is not None,max_source_session_end=None if agg is None else agg['max_source_session_end'],
                    max_source_available_at=None if agg is None else agg['max_source_available_at'],support_days=[r['day'] for r in cb[-252:]])
                if method==METHODS[0]:
                    for key in ['levels','joint','strict_joint','hit','target_known','forecast','level_touch','zone_touch']:assert row[key]==old[key]
                ledger.append(row)
            if c['y'] is not None:
                pending.append((clock,dict(x=c['features14'],y=c['y'],end=c['end']),
                    None if raw is None else dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=fit_end),
                    None if oldraw is None else dict(day=c['day'],error=c['y']-oldraw,end=c['end'],publication=c['pub'],fit_end=oldpoint['max_fit_label_end'])))
        for clock,h,r,control in pending:
            histories[clock].append(h)
            if r is not None:
                assert r['fit_end']<r['publication']<r['end'];banks[clock].append(r)
            if control is not None:control_banks[clock].append(control)
        if i%200==0:print(f"sessions={i//2+1}/{len(cc)//2}, elapsed={time.monotonic()-start:.1f}s",flush=True)
    core.save(PRIVATE/'development.json',[r for r in ledger if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in ledger if r['cohort']=='evaluation'])
    core.save(PRIVATE/'closed_sources.json',records);core.save(PRIVATE/'feature_trace.json',feature_audit)
    audit=[]
    for clock in histories:
        aa=[r for r in feature_audit if r['clock']==clock];audit.append(dict(clock=clock,queries=len(aa),base_available=sum(r['base_features_available'] for r in aa),extended_available=sum(r['extended_features_available'] for r in aa),
            extra_unavailable_on_base_available=sum(r['base_features_available'] and not r['extended_features_available'] for r in aa),residual_count=len(banks[clock]),
            all_residuals_prequential=all(r['fit_end']<r['publication']<r['end'] for r in banks[clock]),
            no_current_session_in_sources=all(r['day'] not in r.get('source_days',[]) for r in aa),D20_matches_base=True))
    dep={f:core.digest(Path(__file__).with_name(f)) for f in ['nq_n06_features.py','nq_n04.py','nq_geometry_cases.py','nq_n03.py','joint_rectangle.py']}
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),dependency_sha256=dep,protocol_sha256=core.digest(core.ROOT/'docs/NQ_N06_PROTOCOL.md'),
        price_sha256=core.digest(core.DATA),calendar_sha256=core.digest(core.CAL),model_params=nq_n04.PARAMS,threads=1,target_model_fits=fits,
        source_trace_sha256=core.digest(PRIVATE/'closed_sources.json'),feature_trace_sha256=core.digest(PRIVATE/'feature_trace.json'),
        source_archive_sha256={name:core.digest(nq_n04.PRIVATE/name) for name in ['development.json','evaluation_private.json']},audit=audit,control_exact_N04=True,
        new_distinct_level_comparisons=2,control_replays=2,local_distinct_level_comparisons_cumulative=26,designated_holdout_rows_read=0))
    print(json.dumps(audit,indent=2))

def summary(rows):
    result={}
    for clock in ['18:00','00:00']:
        for method in METHODS:
            rr=[r for r in rows if r['clock']==clock and r['method']==method];m=core.metrics(rr);gg=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None]
            m['geometry']=dict(n=len(gg),C_MAE=float(np.mean([g['center_abs'] for g in gg])),R_MAE=float(np.mean([g['range_abs'] for g in gg])),C_median=float(np.median([g['center_abs'] for g in gg])),R_median=float(np.median([g['range_abs'] for g in gg])))
            m.update(multiday_available=sum(r['multiday_available'] for r in rr),fitted14=sum(r['feature_mode']=='multiday14' for r in rr),fallback_control=sum(r['feature_mode']=='fallback_control' for r in rr),forecast_fallback_control=sum(r['forecast'] and r['feature_mode']=='fallback_control' for r in rr))
            result[clock+'/'+method]=m
    return result

def verify_sources():
    m=json.loads((OUT/'manifest.json').read_text());assert m['source_sha256']==core.digest(Path(__file__))
    assert m['protocol_sha256']==core.digest(core.ROOT/'docs/NQ_N06_PROTOCOL.md')
    for f,sha in m['dependency_sha256'].items():assert sha==core.digest(Path(__file__).with_name(f))

def select():
    verify_sources();rows=json.loads((PRIVATE/'development.json').read_text());results=summary([r for r in rows if r['cohort']=='validation'])
    choices={c:max(METHODS,key=lambda m:(results[c+'/'+m]['joint']['rate'],-METHODS.index(m))) for c in ['18:00','00:00']}
    core.save(OUT/'selection.json',dict(status='frozen_before_N06_2024_aggregation_already_reused',primary='full_session_price_joint',choices=choices,validation=results,manifest_sha256=core.digest(OUT/'manifest.json')));print(json.dumps(choices))

def evaluate():
    verify_sources();s=json.loads((OUT/'selection.json').read_text());assert s['manifest_sha256']==core.digest(OUT/'manifest.json')
    results=summary(json.loads((PRIVATE/'evaluation_private.json').read_text()))
    core.save(OUT/'evaluation.json',dict(status='reused2024_not_independent',results=results,selection_sha256=core.digest(OUT/'selection.json'),designated_holdout_rows_read=0))
    print(json.dumps({k:dict(joint=v['joint']['count'],strict=v['strict_joint']['count'],n=v['sessions'],fallback=v['forecast_fallback_control']) for k,v in results.items()},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
