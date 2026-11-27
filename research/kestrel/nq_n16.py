"""Matched quality versus within-parent separation feature, midnight only."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_q01_control as q
from . import nq_n14 as n14
from . import nq_n16_source as source
from .nq_q01_cases import cases
from .nq_n03 import scenarios,record
from .nq_n14_sum import optimize
from .complete_nq_n03 import contrast
from .nq_n15 import flag

OUT=core.ROOT/'research/kestrel/nq_n16_20261126';PRIVATE=core.ROOT/'data/databento/nq_n16_20261126'
CONTEXTS=core.ROOT/'data/databento/nq_n16_source_20261126/contexts.json'
METHODS=['reference11','quality13','order13']

def register():
    n14.verify();coverage=json.loads((source.OUT/'coverage_audit.json').read_text());assert core.digest(CONTEXTS)==coverage['contexts_sha256']
    paths=[Path(__file__),Path(source.__file__),CONTEXTS,source.OUT/'coverage_audit.json',core.ROOT/'docs/NQ_N16_INTRABAR_ORDER_SOURCE_PROTOCOL.md',core.ROOT/'docs/NQ_N16_PHASE_B_PROTOCOL.md',n14.OUT/'manifest.json',q.OUT/'manifest.json']
    core.save(OUT/'freeze.json',dict(registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},status='before_N16_model_scores',new_evaluations=2,cumulative=43))

def verify():
    n14.verify()
    for p,sha in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==sha,p

def prepare():
    verify();context={r['day']:r for r in json.loads(CONTEXTS.read_text())};cc=[c for c in cases() if c['clock']=='00:00'];reference={}
    for name in ['development.json','evaluation_private.json']:
        for r in json.loads((n14.PRIVATE/name).read_text()):
            if r['clock']=='00:00' and r['method']=='marginal_sum':reference[r['day']]=r
    hist={k:[] for k in METHODS[1:]};banks={k:[] for k in hist};rows=[];rawarchive=[]
    for i,c in enumerate(cc):
        assert c['day']<'2025-01-01';s=context[c['day']];available=s['available'];assert s['instrument_id']==c['contract']
        if available:assert pd.Timestamp(s['max_source_available_at']).timestamp()<=c['pub']
        firstpast=[bool(c['target_known'] and c['first'][j]<c['pub']) for j in range(2)];edge=[bool(c['target_known'] and c['first'][j]==c['pub']) for j in range(2)]
        rows.append({**reference[c['day']],'method':'reference11','first_past':firstpast,'first_boundary':edge});pending=[]
        for method in METHODS[1:]:
            x=None if c['features'] is None else np.r_[c['features'],float(available),s['value'] if available and method=='order13' else 0. if available else np.nan]
            h=hist[method][-252:];b=banks[method][-252:];raw=levels=None;fit_end=None
            assert all(z['end']<c['pub'] for z in h) and all(z['fit_end']<z['publication']<z['end']<c['pub'] for z in b)
            if x is not None and len(h)>=60:raw=q.nonlinear(h,x);fit_end=h[-1]['end']
            ready=raw is not None and len(b)>=60
            if ready:levels,_=optimize(scenarios(raw+np.array([z['error'] for z in b]),c),past=c['past'])
            elif c['anchor'] is not None and np.isfinite(c['scale']):levels=np.round((c['anchor']+np.array([.5,-.5])*c['scale'])/.25)*.25
            r=record(c,method,ready,levels,None,fit_end,b[-1]['end'] if b else None);r.update(first_past=firstpast,first_boundary=edge,source_available=available,raw_prediction=None if raw is None else raw.tolist());rows.append(r)
            rawarchive.append(dict(day=c['day'],method=method,fit_days=[z['day'] for z in h],donor_days=[z['day'] for z in b],raw=None if raw is None else raw.tolist(),extras=[int(available),s['value'] if available and method=='order13' else 0. if available else None]))
            if c['y'] is not None:pending.append((method,dict(day=c['day'],x=x,y=c['y'],end=c['end']),None if raw is None else dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=fit_end)))
        for method,h,b in pending:
            hist[method].append(h)
            if b is not None:banks[method].append(b)
        if i%250==0:print('N16 sessions',i+1,flush=True)
    core.save(PRIVATE/'development.json',[r for r in rows if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in rows if r['cohort']=='evaluation']);core.save(PRIVATE/'raw_archive.json',rawarchive)
    core.save(OUT/'run.json',dict(cases=len(cc),rows=len(rows),all_training_and_residual_labels_closed=True,no2025plus_read=True,freeze_sha256=core.digest(OUT/'freeze.json')))

def summary(rows):
    out={}
    for m in METHODS:
        rr=[r for r in rows if r['method']==m];v=core.metrics(rr);v['captures']={k:core.metrics([{**r,'strict_joint':flag(r,k)} for r in rr])['strict_joint'] for k in ['H','L','joint','union','future_H','future_L','future_sum','future_union','strict_joint','past_only','mixed','boundary_capture']}
        known=[r for r in rr if r['forecast'] and r['target_known']];v['errors']={s:dict(n=len(known),MAE=float(np.mean([r['error'][j] for r in known]))) for j,s in enumerate(['H','L'])};out[m]=v
    return out

def select():
    verify();rr=json.loads((PRIVATE/'development.json').read_text());v=summary([r for r in rr if r['cohort']=='validation']);choice=max(METHODS,key=lambda m:(v[m]['captures']['future_sum']['count'],-METHODS.index(m)))
    core.save(OUT/'selection.json',dict(choice=choice,status='frozen_before2024_aggregation',validation=v,freeze_sha256=core.digest(OUT/'freeze.json')));print('N16 selection',choice,{k:z['captures']['future_sum']['count'] for k,z in v.items()},flush=True)

def evaluate():
    verify();s=json.loads((OUT/'selection.json').read_text());assert s['freeze_sha256']==core.digest(OUT/'freeze.json');rr=json.loads((PRIVATE/'evaluation_private.json').read_text());v=summary(rr);contrasts={}
    for ref in ['quality13','reference11']:
        for key in ['H','L','joint','union','future_sum','future_union','strict_joint']:
            a=[{**r,'strict_joint':flag(r,key)} for r in rr if r['method']=='order13'];b=[{**r,'strict_joint':flag(r,key)} for r in rr if r['method']==ref];z=contrast(a,b)
            if key=='future_sum':z.pop('candidate_only');z.pop('reference_only')
            contrasts[ref+'/'+key]=z
    core.save(OUT/'evaluation.json',dict(status='reused2024_adaptive_not_confirmation',choice=s['choice'],results=v,paired=contrasts,selection_sha256=core.digest(OUT/'selection.json')))
    text='# N16 : séparation des extrêmes à l’intérieur des bougies\n\nDeux nouvelles évaluations àminuit,43cumulées. S représente signe/durée/range/ambiguïté combinés ; contraste principal order13−quality13, même dimension et disponibilité. Pas l’effet pur du seul ordre. Source5s existante pré2025,71parents18:00–23:50,lag65s,contrat Q01 inchangé. Aucun prix2026lu ou nouveau seuil choisi.\n\nSélection2021–2023 : '+', '.join(f"{k}={z['captures']['future_sum']['count']}côtésfuturs" for k,z in s['validation'].items())+f" ; choix gelé **{s['choice']}**.\n\n|2024réutilisé|H|L|Joint|Union|Unionfuture|\n|---|---:|---:|---:|---:|---:|\n"
    for k,z in v.items():text+='|'+k+'|'+'|'.join(str(z['captures'][x]['count'])+'/259' for x in ['H','L','joint','union','future_union'])+'|\n'
    for k,z in contrasts.items():text+=f"\n- order13 moins{k} :{z['delta_count']:+d}/259,{z['delta_rate']*100:+.2f},IC[{z['ci95'][0]*100:+.2f};{z['ci95'][1]*100:+.2f}]."
    text+='\n\nPour future_sum,l’unité est côtés/100séances, pas probabilité ; autres contrastes en points de pourcentage. Inconnues/absences en échec sur toutes les dates ; aucune retouche assimilée à capture. Même projection physique/ticks. Source partiellement certifiable, temps5s et lag nominal ne sont pas ts_recv. Pas de performance indépendante ou activation.\n'
    with (core.ROOT/'docs/NQ_N16_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({k:{x:z['captures'][x]['count'] for x in ['joint','union','future_union']} for k,z in v.items()},flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
