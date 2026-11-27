"""Two predeclared midnight projection decisions; frozen N14 levels as fallback."""
import argparse
from datetime import date
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n14 as n14
from .nq_q01_cases import cases
from .nq_n03 import record
from .nq_n15 import flag
from .complete_nq_n03 import contrast
from .nq_c04_projection import legs_from_prefix, decide

OUT=core.ROOT/'research/kestrel/nq_c04_20261126'
PRIVATE=core.ROOT/'data/databento/nq_c04_20261126'
PROTOCOL=core.ROOT/'docs/NQ_C04_FIXED_MIDNIGHT_LEG_PROJECTION_PROTOCOL.md'
METHODS=['baseline','placebo','projection']
METRICS=['H','L','joint','union','future_H','future_L','future_sum','future_union','strict_joint','past_only','mixed','boundary_capture']


def baseline_rows():
    return {r['day']:r for name in ['development.json','evaluation_private.json']
            for r in json.loads((n14.PRIVATE/name).read_text())
            if r['clock']=='00:00' and r['method']=='marginal_sum'}


def register():
    n14.verify()
    paths=[Path(__file__),Path(__file__).with_name('nq_c04_projection.py'),Path(__file__).with_name('test_nq_c04.py'),PROTOCOL,core.DATA,core.CAL,n14.OUT/'manifest.json']
    paths += [n14.PRIVATE/name for name in ['development.json','evaluation_private.json']]
    core.save(OUT/'freeze.json',dict(status='before_any_C04_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),
        sha256={str(p):core.digest(p) for p in paths},new_level_decisions=2,planned_total=45,
        no_N18_fit=True,no_new_HGB_fit=True,coefficient=-3.5))


def verify():
    n14.verify()
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():
        assert core.digest(Path(p))==h,p


def source():
    d=pd.read_parquet(core.DATA)
    assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)])
    assert np.all(np.diff(a[:,0])>=0)
    ordered=a[np.lexsort((a[:,1],a[:,0]))][:,:2]
    assert not np.any(np.all(ordered[1:]==ordered[:-1],axis=1))
    return {int(cid):a[a[:,1]==cid] for cid in np.unique(a[:,1])}


def prefix_rows(c, bycontract):
    start=core.stamp(c['day'],'18:00'); pub=c['pub']
    times=np.arange(start,pub,300)
    a=bycontract.get(c['contract'],np.empty((0,8)))
    a=a[np.searchsorted(a[:,0],start):np.searchsorted(a[:,0],pub)]
    lookup={float(r[0]):r for r in a}
    rows=[]
    for t in times:
        missing=np.full(8,np.nan);missing[0]=t;missing[7]=t+300
        rows.append(lookup.get(float(t),missing))
    return np.array(rows)


def prepare():
    verify(); bases=baseline_rows(); cc=[c for c in cases() if c['clock']=='00:00']
    bycontract=source(); rows=[]; archive=[]
    for i,c in enumerate(cc):
        b=bases[c['day']]; assert b['contract']==c['contract']
        a=prefix_rows(c,bycontract); legs=legs_from_prefix(a,c['pub'])
        ordinal=date.fromisoformat(c['day']).toordinal()
        decisions=decide(legs,c['scale'],c['past'],b['levels'],ordinal)
        # Only these inputs are admitted to prediction; labels never enter this call.
        poison={**c,'target':np.array([1e10,-1e10]),'first':np.array([0,0]),'post':np.empty((0,3)),'target_known':not c['target_known']}
        poisoned_rows=prefix_rows(poison,bycontract)
        assert decisions==decide(legs_from_prefix(poisoned_rows,c['pub']),poison['scale'],poison['past'],b['levels'],ordinal)
        firstpast=[bool(c['target_known'] and c['first'][j]<c['pub']) for j in range(2)]
        edge=[bool(c['target_known'] and c['first'][j]==c['pub']) for j in range(2)]
        for method in METHODS:
            if method=='baseline':
                r={**b,'method':method}
            else:
                level=decisions[method]['levels']; level=None if level is None else np.array(level)
                r=record(c,method,b['forecast'],level,None,b['max_fit_label_end'],b['max_residual_label_end'])
                r['raw_prediction']=b['raw_prediction']
                r['projection_reason']=decisions[method]['reason']
                r['selected_sides']=[s is not None for s in decisions[method]['selected']]
            r.update(first_past=firstpast,first_boundary=edge)
            r['signed_error']=None if r['levels'] is None or not c['target_known'] else (np.array(r['levels'])-c['target']).tolist()
            rows.append(r)
        archive.append(dict(day=c['day'],publication=c['pub'],contract=c['contract'],scale=c['scale'] if np.isfinite(c['scale']) else None,
                            past=None if c['past'] is None else list(c['past']),legs=legs,decisions=decisions,
                            source_slots=len(a),max_source_available_at=float(np.max(a[np.isfinite(a).all(axis=1),7])) if np.isfinite(a).all(axis=1).any() else None))
        if i%250==0:print('C04',i+1,flush=True)
    core.save(PRIVATE/'development.json',[r for r in rows if r['cohort']!='evaluation'])
    core.save(PRIVATE/'evaluation_private.json',[r for r in rows if r['cohort']=='evaluation'])
    core.save(PRIVATE/'archive.json',archive)
    core.save(OUT/'run.json',dict(sessions=len(cc),level_evaluations_cumulative=45,new_fits=0,all_current_label_poison_passed=True,
              source_2025plus_read=False,freeze_sha256=core.digest(OUT/'freeze.json')))


def summary(rows):
    out={}
    for method in METHODS:
        rr=[r for r in rows if r['method']==method];m=core.metrics(rr)
        m['captures']={k:core.metrics([{**r,'strict_joint':flag(r,k)} for r in rr])['strict_joint'] for k in METRICS}
        valid=[r for r in rr if r['forecast'] and r['signed_error'] is not None]
        m['errors']={s:dict(n=len(valid),MAE=float(np.mean([abs(r['signed_error'][j]) for r in valid])),signed_mean=float(np.mean([r['signed_error'][j] for r in valid]))) for j,s in enumerate(['H','L'])}
        m['selected_sides']={str(n):sum(sum(r.get('selected_sides',[False,False]))==n for r in rr) for n in range(3)}
        m['changed_sides']={str(n):sum(sum(x!=y for x,y in zip(r['levels'],b['levels']))==n for r,b in zip(rr,[z for z in rows if z['method']=='baseline']) if r['levels'] is not None and b['levels'] is not None) for n in range(3)}
        m['invalid_common_fallback']=sum(r.get('projection_reason')=='invalid_scale_or_catalogue_common' for r in rr)
        out[method]=m
    return out


def select():
    verify();rows=json.loads((PRIVATE/'development.json').read_text());v=summary([r for r in rows if r['cohort']=='validation'])
    choice=max(METHODS,key=lambda m:(v[m]['captures']['future_sum']['count'],-METHODS.index(m)))
    eligible=all(v['projection']['captures']['future_sum']['count']>v[m]['captures']['future_sum']['count'] for m in ['baseline','placebo'])
    core.save(OUT/'selection.json',dict(choice=choice,projection_exploratory_candidate=eligible,validation=v,freeze_sha256=core.digest(OUT/'freeze.json'),status='before2024_aggregate_reused_development'))
    print('selection',choice,{k:v[k]['captures']['future_sum']['count'] for k in METHODS},flush=True)


def evaluate():
    verify();s=json.loads((OUT/'selection.json').read_text()); assert s['freeze_sha256']==core.digest(OUT/'freeze.json')
    rows=json.loads((PRIVATE/'evaluation_private.json').read_text());v=summary(rows);paired={}
    for ref in ['baseline','placebo']:
        for key in METRICS:
            a=[{**r,'strict_joint':flag(r,key)} for r in rows if r['method']=='projection']
            b=[{**r,'strict_joint':flag(r,key)} for r in rows if r['method']==ref]
            x=contrast(a,b)
            if key=='future_sum':x.pop('candidate_only');x.pop('reference_only')
            paired[ref+'/'+key]=x
    core.save(OUT/'evaluation.json',dict(status='adaptive_reused2024_not_confirmation_no2026_read',choice=s['choice'],projection_candidate=s['projection_exploratory_candidate'],results=v,paired=paired,selection_sha256=core.digest(OUT/'selection.json')))
    text='# C04 — projection de jambes confirmées avant minuit\n\nDeux décisions sans nouveau fit, coefficient propre−3,5 ;45évaluations locales cumulées. Tous les jours restent présents ; N14 inchangé comme contrôle/repli. Aucun2025/2026lu.\n\n'
    text+='Validation2021–2023,775jours, côtés futurs capturés : '+str({m:s['validation'][m]['captures']['future_sum']['count'] for m in METHODS})+f". Choix gelé {s['choice']}; projection admissible comme candidate exploratoire : {s['projection_exploratory_candidate']}.\n\n"
    text+='|2024réutilisé,259jours|H|L|Joint|Union|Hfutur|Lfutur|Unionfuture|\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for m in METHODS:text+='|'+m+'|'+'|'.join(str(v[m]['captures'][k]['count']) for k in ['H','L','joint','union','future_H','future_L','future_union'])+'|\n'
    text+='\nLes erreurs,contacts,caspassés/frontière,IC de chaque taux et contrastes appariés sont dans evaluation.json. Une somme future est un nombre de côtés par séance(0..2), pas une probabilité.\n\n'
    for m in METHODS:
        text+=f"{m} : fréquence{v[m]['forecasts']}/259,inconnues{v[m]['unknown_targets']},sélection0/1/2côtés{v[m]['selected_sides']},changements réels{v[m]['changed_sides']},replis invalides communs{v[m]['invalid_common_fallback']}. Erreurs{v[m]['errors']}.\n\n"
    for k,x in paired.items():
        if k.split('/')[-1] in ['future_sum','future_union','joint']:
            unit='côtés/100séances' if k.endswith('future_sum') else 'points de pourcentage'
            text+=f"Projection moins{k} :{x['delta_count']:+d}/259,{100*x['delta_rate']:+.2f}{unit},IC95%[{100*x['ci95'][0]:+.2f};{100*x['ci95'][1]:+.2f}].\n\n"
    text+='Le contraste ne prouve pas que toutes les projections échouent. Pas de réglage après résultats, pas de sélection des jambes gagnantes, pas de confiance calibrée ni de50%joint annoncé. Les effets de support et de participation sont distingués ; les deux méthodes peuvent largement copier N14.\n'
    with (core.ROOT/'docs/NQ_C04_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({m:{k:v[m]['captures'][k]['count'] for k in ['joint','union','future_sum','future_union']} for m in METHODS},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','select','evaluate']);args=p.parse_args();globals()[args.action]()
