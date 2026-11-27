"""One frozen midnight extension-payoff decision, development data only."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n14 as n14
from . import nq_q01_control as q
from .nq_q01_cases import cases
from .nq_n03 import placement,scenarios,record
from .nq_n14_sum import optimize as old_optimize
from .nq_n15_payoff import optimize
from .complete_nq_n03 import contrast

OUT=core.ROOT/'research/kestrel/nq_n15_20261126';PRIVATE=core.ROOT/'data/databento/nq_n15_20261126'
METHODS=['control','marginal_sum','extension_sum']
PROTOCOL=core.ROOT/'docs/NQ_N15_EXTENSION_PAYOFF_PROTOCOL.md'

def decide(raw,c,bank):
    # Whitelist predictive geometry. No current target/first/post/final quality.
    predictive={k:c[k] for k in ['anchor','scale','past']}
    return optimize(scenarios(raw+np.array([r['error'] for r in bank[-252:]]),predictive),past=predictive['past'])

def register():
    n14.verify();assert pd.read_parquet(core.DATA,columns=['timestamp']).timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    paths=[Path(__file__),Path(__file__).with_name('nq_n15_payoff.py'),PROTOCOL,n14.OUT/'manifest.json',n14.OUT/'selection.json',q.OUT/'manifest.json',core.DATA,core.CAL]
    core.save(OUT/'freeze.json',dict(status='before_N15_scores',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},new_evaluations=1,cumulative=41,no2026_prices=True))

def verify():
    n14.verify();f=json.loads((OUT/'freeze.json').read_text())
    for p,sha in f['sha256'].items():assert core.digest(Path(p))==sha,p
    return f

def prepare():
    verify();cc=[c for c in cases() if c['clock']=='00:00'];old={}
    for name in ['development.json','evaluation_private.json']:
        for r in json.loads((n14.PRIVATE/name).read_text()):
            if r['clock']=='00:00':old[(r['day'],r['method'])]=r
    bank=[];rows=[];archive=[];replays=0;missing_context=0
    for index,c in enumerate(cc):
        base=old[(c['day'],'control')];marg=old[(c['day'],'marginal_sum')];b=bank[-252:];raw=None if base['raw_prediction'] is None else np.array(base['raw_prediction']);levels=None if base['levels'] is None else np.array(base['levels']);details=None
        assert all(r['fit_end']<r['publication']<r['end']<c['pub'] for r in b)
        if base['forecast']:
            np.testing.assert_array_equal(placement(raw,c,b)[0],base['levels'])
            p=scenarios(raw+np.array([r['error'] for r in b]),c);np.testing.assert_array_equal(old_optimize(p,past=c['past'])[0],marg['levels']);replays+=1
            levels,details=decide(raw,c,b)
            if c['past'] is None:missing_context+=1
            # Independently recompute the original-measure payoff at chosen levels.
            if c['past'] is not None:
                active=np.column_stack([p[:,0]>c['past'][0]+1e-8,p[:,1]<c['past'][1]-1e-8])
                mass=np.mean(active*(abs(p-levels)<=20+1e-8),axis=0)
                assert abs(float(mass.sum())-details['expected_extension_side_captures'])<1e-10
                assert levels[0]>=c['past'][0] and levels[1]<=c['past'][1]
        r=record(c,'extension_sum',base['forecast'],levels,None,base['max_fit_label_end'],base['max_residual_label_end']);r['raw_prediction']=base['raw_prediction'];r['scenario_payoff']=details
        # Poison evaluation-only current fields: action must remain identical.
        if base['forecast']:
            poison={**c,'target':np.array([1e10,-1e10]),'first':np.array([0,0]),'post':np.array([[0,1e10,-1e10]]),'target_known':not c['target_known']}
            np.testing.assert_array_equal(decide(raw,poison,b)[0],levels)
        firstpast=[bool(c['target_known'] and c['first'][j]<c['pub']) for j in range(2)];edge=[bool(c['target_known'] and c['first'][j]==c['pub']) for j in range(2)]
        rows.extend([{**a,'first_past':firstpast,'first_boundary':edge} for a in [base,marg,r]])
        archive.append(dict(day=c['day'],donors=[r['day'] for r in b],max_label_end=b[-1]['end'] if b else None,payoff=details))
        if c['y'] is not None and raw is not None:bank.append(dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=base['max_fit_label_end']))
        if index%250==0:print('N15 sessions',index+1,flush=True)
    core.save(PRIVATE/'development.json',[r for r in rows if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in rows if r['cohort']=='evaluation']);core.save(PRIVATE/'decision_archive.json',archive)
    core.save(OUT/'run.json',dict(midnight_cases=len(cc),exact_Q01_and_N14_replays=replays,all_current_label_poison_checks_pass=True,missing_prefix_fallback=missing_context,no2025_or2026_prices=True,freeze_sha256=core.digest(OUT/'freeze.json')))

def flag(r,key):
    hit=[bool(r['forecast'] and h) for h in r['hit']];future=[hit[i] and r['first_'+s+'_future'] for i,s in enumerate(['H','L'])]
    return dict(H=hit[0],L=hit[1],joint=all(hit),union=any(hit),future_H=future[0],future_L=future[1],future_sum=sum(future),future_union=any(future),strict_joint=r['strict_joint'],past_only=any(hit) and all(not hit[i] or r['first_past'][i] for i in range(2)),mixed=any(future) and any(hit[i] and r['first_past'][i] for i in range(2)),boundary_capture=any(hit[i] and r['first_boundary'][i] for i in range(2)))[key]

def summary(rows):
    result={}
    for method in METHODS:
        rr=[r for r in rows if r['method']==method];m=core.metrics(rr)
        m['captures']={k:core.metrics([{**r,'strict_joint':flag(r,k)} for r in rr])['strict_joint'] for k in ['H','L','joint','union','future_H','future_L','future_sum','future_union','strict_joint','past_only','mixed','boundary_capture']}
        known=[r for r in rr if r['forecast'] and r['target_known']];m['errors']={s:dict(n=len(known),MAE=float(np.mean([r['error'][i] for r in known]))) for i,s in enumerate(['H','L'])}
        result[method]=m
    return result

def select():
    verify();rows=json.loads((PRIVATE/'development.json').read_text());v=summary([r for r in rows if r['cohort']=='validation']);choice=max(METHODS,key=lambda k:(v[k]['captures']['future_sum']['count'],-METHODS.index(k)))
    core.save(OUT/'selection.json',dict(status='frozen_before_reused2024_aggregation',choice=choice,objective='future_H_plus_future_L_not_union_or_joint',validation=v,freeze_sha256=core.digest(OUT/'freeze.json')))
    print('Choice:',choice,{k:v[k]['captures']['future_sum']['count'] for k in METHODS},flush=True)

def evaluate():
    verify();s=json.loads((OUT/'selection.json').read_text());assert s['freeze_sha256']==core.digest(OUT/'freeze.json');rows=json.loads((PRIVATE/'evaluation_private.json').read_text());v=summary(rows);contrasts={}
    for reference in ['control','marginal_sum']:
        a=[r for r in rows if r['method']=='extension_sum'];b=[r for r in rows if r['method']==reference]
        for metric in ['H','L','joint','union','future_sum','future_union','strict_joint']:
            x=contrast([{**r,'strict_joint':flag(r,metric)} for r in a],[{**r,'strict_joint':flag(r,metric)} for r in b])
            if metric=='future_sum':x.pop('candidate_only');x.pop('reference_only')
            contrasts[reference+'/'+metric]=x
    core.save(OUT/'evaluation.json',dict(status='adaptive_reused2024_not_confirmation_2026_not_read',selection_sha256=core.digest(OUT/'selection.json'),choice=s['choice'],results=v,paired=contrasts))
    text='# N15 : préférence pour les extensions de scénarios\n\nUne seule nouvelle décision àminuit, sans nouveau fit/source. 41comparaisons locales cumulées ; contrôles rejoués. Même support Q01, mêmes poids et niveaux ±20points. Les atomes au préfixe donnent zéro payoff, sans renormalisation. Les prix2026 ne sont pas lus/retestés. La piste est adaptative après2024 et le testN14 2026 connu.\n\n'
    text+='Sélection2021–2023,775séances, nombre de côtés capturés dont première occurrence strictementfuture : '+', '.join(f"{k}={s['validation'][k]['captures']['future_sum']['count']}" for k in METHODS)+f". Choix gelé **{s['choice']}**.\n\n"
    text+='| Minuit,2024réutilisé | HOD | LOD | Joint | Union complète | Hfuture | Lfuture | Unionfuture |\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for k,m in v.items():text+='| '+k+' | '+' | '.join(str(m['captures'][s]['count'])+'/259' for s in ['H','L','joint','union','future_H','future_L','future_union'])+' |\n'
    text+='\nAbstentions et cibles inconnues en échec, mêmes259séances. Les scénarios dépassant le préfixe ne connaissent pas le vrai futur ; une extension peut tomber dans la bougie frontière, distincte de la première occurrence strictement après publication. Masse interne non calibrée. Aucun réglage ultérieur ni activation.\n\n'
    for k,x in contrasts.items():text+=f"- N15 moins {k} : {x['delta_count']:+d}/259, {x['delta_rate']*100:+.2f} pp, IC descriptif [{x['ci95'][0]*100:+.2f};{x['ci95'][1]*100:+.2f}] pp.\n"
    for k,m in v.items():
        text+=f"\n{k} : publications{m['forecasts']}/259,inconnues{m['unknown_targets']},passé-seul{m['captures']['past_only']['count']},mixte{m['captures']['mixed']['count']},frontière{m['captures']['boundary_capture']['count']}. MAE H{m['errors']['H']['MAE']:.2f},L{m['errors']['L']['MAE']:.2f}pts,n={m['errors']['H']['n']}. Contacts futurs H/L niveau{m['H']['future_level_contacts']}/{m['L']['future_level_contacts']},zone{m['H']['future_zone_contacts']}/{m['L']['future_zone_contacts']} ; ne sont pas des captures d’extrême.\n"
    with (core.ROOT/'docs/NQ_N15_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({k:{s:m['captures'][s]['count'] for s in ['H','L','joint','union','future_union']} for k,m in v.items()},flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
