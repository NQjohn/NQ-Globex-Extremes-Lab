"""Frozen H4/H1 candle projections with exact N14 fallback; no model fitting."""
import argparse
from datetime import date
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n14 as n14
from . import nq_c04 as previous
from .nq_q01_cases import cases
from .nq_n03 import record
from .nq_n15 import flag
from .complete_nq_n03 import contrast
from .nq_c05_projection import snapshot

OUT=core.ROOT/'research/kestrel/nq_c05_20261126';PRIVATE=core.ROOT/'data/databento/nq_c05_20261126'
PROTOCOL=core.ROOT/'docs/NQ_C05_CLOSED_H1_H4_PROJECTION_PROTOCOL.md'
METHODS=['baseline','placebo','projection'];METRICS=previous.METRICS
source=previous.source;baseline_rows=previous.baseline_rows;summary=previous.summary


def intervals(c,spans):
    start=core.stamp(c['day'],'18:00');pub=c['pub'];result=[]
    for name,left,right in [('H4',start,start+4*3600),('H1',pub-3600,pub)]:
        parts=[np.arange(max(left,s),min(right,e),300) for s,e in spans if max(left,s)<min(right,e)]
        expected=np.concatenate(parts) if parts else np.array([])
        result.append((name,expected,left,right))
    return result


def register():
    n14.verify()
    paths=[Path(__file__),Path(__file__).with_name('nq_c05_projection.py'),Path(__file__).with_name('test_nq_c05.py'),Path(previous.__file__),Path(__file__).with_name('nq_c04_projection.py'),PROTOCOL,core.DATA,core.CAL,n14.OUT/'manifest.json']
    paths += [n14.PRIVATE/n for n in ['development.json','evaluation_private.json']]
    core.save(OUT/'freeze.json',dict(status='before_any_C05_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},new_methods=2,prior_completed=47,planned_completed=49,new_fits=0))


def verify():
    n14.verify()
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def prepare():
    verify();bycontract=source();base=baseline_rows();cc=[c for c in cases() if c['clock']=='00:00']
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    spans={day:[(float(r.s),float(r.e)) for r in z.itertuples()] for day,z in cal.groupby('session',sort=True)}
    rows=[];archives=[]
    for i,c in enumerate(cc):
        b=base[c['day']];a=bycontract.get(c['contract'],np.empty((0,8)))
        iv=intervals(c,spans[c['day']]);ordinal=date.fromisoformat(c['day']).toordinal()
        legs,decisions=snapshot(a,iv,c['pub'],c['contract'],c['scale'],c['past'],b['levels'],ordinal)
        # Outcome-poison through the actual query path; interface is publication-only.
        poison={**c,'target':np.array([1e10,-1e10]),'first':np.array([0,0]),'post':np.empty((0,3)),'target_known':not c['target_known']}
        _,test=snapshot(a,intervals(poison,spans[c['day']]),poison['pub'],poison['contract'],poison['scale'],poison['past'],b['levels'],ordinal)
        assert test==decisions
        firstpast=[bool(c['target_known'] and c['first'][j]<c['pub']) for j in [0,1]];edge=[bool(c['target_known'] and c['first'][j]==c['pub']) for j in [0,1]]
        for method in METHODS:
            if method=='baseline':r={**b,'method':method}
            else:
                lev=decisions[method]['levels'];lev=None if lev is None else np.array(lev)
                r=record(c,method,b['forecast'],lev,None,b['max_fit_label_end'],b['max_residual_label_end'])
                r.update(raw_prediction=b['raw_prediction'],projection_reason=decisions[method]['reason'],selected_sides=[v is not None for v in decisions[method]['selected']])
            r.update(first_past=firstpast,first_boundary=edge,signed_error=None if r['levels'] is None or not c['target_known'] else (np.array(r['levels'])-c['target']).tolist());rows.append(r)
        archives.append(dict(day=c['day'],pub=c['pub'],contract=c['contract'],legs=legs,decisions=decisions,
                             scale=c['scale'] if np.isfinite(c['scale']) else None,past=None if c['past'] is None else list(c['past']),
                             intervals=[dict(name=n,expected=t.tolist(),left=l,right=r) for n,t,l,r in iv]))
        if i%250==0:print('C05 sessions',i+1,flush=True)
    core.save(PRIVATE/'development.json',[r for r in rows if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in rows if r['cohort']=='evaluation']);core.save(PRIVATE/'archive.json',archives)
    core.save(OUT/'run.json',dict(sessions=len(cc),new_fits=0,cumulative_level_evaluations=49,all_current_outcome_poison_pass=True,no2025plus_read=True,freeze_sha256=core.digest(OUT/'freeze.json')))


def select():
    verify();v=summary([r for r in json.loads((PRIVATE/'development.json').read_text()) if r['cohort']=='validation'])
    choice=max(METHODS,key=lambda m:(v[m]['captures']['future_sum']['count'],-METHODS.index(m)))
    eligible=all(v['projection']['captures']['future_sum']['count']>v[m]['captures']['future_sum']['count'] for m in ['baseline','placebo'])
    core.save(OUT/'selection.json',dict(choice=choice,projection_candidate=eligible,validation=v,freeze_sha256=core.digest(OUT/'freeze.json'),status='before2024_aggregate_reused'))
    print('C05 choice',choice,{m:v[m]['captures']['future_sum']['count'] for m in METHODS})


def evaluate():
    verify();s=json.loads((OUT/'selection.json').read_text());assert s['freeze_sha256']==core.digest(OUT/'freeze.json')
    rows=json.loads((PRIVATE/'evaluation_private.json').read_text());v=summary(rows);paired={}
    for ref in ['baseline','placebo']:
        for k in METRICS:
            a=[{**r,'strict_joint':flag(r,k)} for r in rows if r['method']=='projection'];b=[{**r,'strict_joint':flag(r,k)} for r in rows if r['method']==ref]
            x=contrast(a,b)
            if k=='future_sum':x.pop('candidate_only');x.pop('reference_only')
            paired[ref+'/'+k]=x
    archive=json.loads((PRIVATE/'archive.json').read_text());support={}
    for cohort in ['initial','validation','evaluation']:
        rr=[r for r in archive if core.cohort(r['day'])==cohort]
        support[cohort]=dict(sessions=len(rr),source_legs_available=sum(len(r['legs'])==2 for r in rr),
            methods={m:dict(cluster_available=sum(bool(r['decisions'][m]['clusters']) for r in rr),selected_sides=[sum(sum(x is not None for x in r['decisions'][m]['selected'])==n for r in rr) for n in [0,1,2]]) for m in ['projection','placebo']})
    core.save(OUT/'evaluation.json',dict(status='adaptive_reused2024_not_confirmation',choice=s['choice'],results=v,paired=paired,support=support,selection_sha256=core.digest(OUT/'selection.json')))
    text='# C05 — projections propres H4/H1closes àminuit\n\nDeux décisions,aucun fit ;49évaluations locales cumulées. Open-close18–22H4et23–00H1,k=−3,5propre,nonSTDVutilisateurconfirmée. Toutes les dates conservées,inconnues/absences en échec,N14repli inchangé. Aucun2025/2026relu.\n\n'
    text+='Validation2021–2023côtés futurs :'+str({m:s['validation'][m]['captures']['future_sum']['count'] for m in METHODS})+f" ;choix gelé {s['choice']},candidateP={s['projection_candidate']}.\n\n|2024réutilisé,259jours|H|L|Joint|Union|Hfutur|Lfutur|Unionfuture|\n|---|---:|---:|---:|---:|---:|---:|---:|\n"
    for m in METHODS:text+='|'+m+'|'+'|'.join(str(v[m]['captures'][k]['count']) for k in ['H','L','joint','union','future_H','future_L','future_union'])+'|\n'
    for m in METHODS:text+=f"\n{m}:fréquence{v[m]['forecasts']}/259,inconnues{v[m]['unknown_targets']},sélection0/1/2{v[m]['selected_sides']},changements réels{v[m]['changed_sides']},erreurs{v[m]['errors']}.\n"
    text+='\nSupport de source et confluence :\n\n'+json.dumps(support,indent=2)+'\n'
    for k,x in paired.items():
        if k.split('/')[-1] in ['future_sum','future_union','joint']:
            unit='côtés/100séances' if k.endswith('future_sum') else 'pp'
            text+=f"\nProjection moins{k}:{x['delta_count']:+d}/259,{100*x['delta_rate']:+.2f}{unit},IC95%[{100*x['ci95'][0]:+.2f};{100*x['ci95'][1]:+.2f}].\n"
    text+='\nScores/ICcomplets,métriquespassé/frontière,contacts séparés dansJSON. Les deux jambes closes ne prouvent aucune indépendance. Le placebo conserve de l’information et peut modifier la participation après contraintes physiques. Pas de retuning ni d’assemblage après2024,pas deprobabilitécalibrée ni de50%joint proclamé.\n'
    with (core.ROOT/'docs/NQ_C05_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({m:{k:v[m]['captures'][k]['count'] for k in ['joint','future_union','future_sum']} for m in METHODS})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
