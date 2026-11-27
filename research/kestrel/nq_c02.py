"""Causal paired-union score and one fixed logistic confidence calibration."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n14 as n14
from .nq_q01_cases import cases
from .nq_n03 import scenarios

OUT=core.ROOT/'research/kestrel/nq_c02_20261126';PRIVATE=core.ROOT/'data/databento/nq_c02_20261126'
PROTOCOL=core.ROOT/'docs/NQ_C02_FUTURE_UNION_CALIBRATION_PROTOCOL.md'

def logit(x):
    x=np.clip(x,.001,.999);return np.log(x/(1-x))

def sigmoid(z):return 1/(1+np.exp(-np.clip(z,-30,30)))

def calibrate(history,score):
    h=history[-252:];y=np.array([r['y'] for r in h],float);base=(y.sum()+1)/(len(y)+2)
    if len(h)<120 or y.sum()<20 or (1-y).sum()<20:return None,float(base),False
    x=np.column_stack([np.ones(len(h)),logit(np.array([r['score'] for r in h]))]);beta=np.array([np.log(base/(1-base)),0.]);penalty=np.diag([1e-6,10.])
    for _ in range(50):
        p=sigmoid(x@beta);gradient=x.T@(p-y)+penalty@beta;hessian=x.T@((p*(1-p))[:,None]*x)+penalty
        step=np.linalg.solve(hessian,gradient);beta-=step
        if not np.isfinite(beta).all():return float(base),float(base),True
        if np.max(abs(step))<1e-10:return float(sigmoid(np.array([1.,logit(score)])@beta)),float(base),False
    return float(base),float(base),True

def paired_union(points,levels,past):
    active=np.column_stack([points[:,0]>past[0]+1e-8,points[:,1]<past[1]-1e-8]);capture=abs(points-levels)<=20+1e-8
    return float(np.mean(np.any(active&capture,axis=1)))

def register():
    n14.verify();paths=[Path(__file__),PROTOCOL,n14.OUT/'manifest.json',n14.OUT/'selection.json',core.DATA,core.CAL]
    core.save(OUT/'freeze.json',dict(registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},threshold=.50,new_confidence_methods=1,new_level_methods=0))

def verify():
    n14.verify()
    for p,sha in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==sha,p

def prepare():
    verify();old={}
    for name in ['development.json','evaluation_private.json']:
        for r in json.loads((n14.PRIVATE/name).read_text()):
            if r['clock']=='00:00':old[(r['day'],r['method'])]=r
    bank=[];history=[];rows=[];audited=0
    for c in cases():
        if c['clock']!='00:00':continue
        assert c['day']<'2025-01-01'
        base=old[(c['day'],'control')];r=old[(c['day'],'marginal_sum')];raw=None if base['raw_prediction'] is None else np.array(base['raw_prediction']);b=bank[-252:];h=history[-252:];score=p=baseline=None;fallback=False
        assert all(d['end']<c['pub'] for d in h) and all(d['fit_end']<d['publication']<d['end']<c['pub'] for d in b)
        if r['forecast'] and c['past'] is not None:
            points=scenarios(raw+np.array([d['error'] for d in b]),c);levels=np.array(r['levels']);score=paired_union(points,levels,c['past'])
            # Independent set union of donor indices (paired, not product marginals).
            high=set(np.flatnonzero((points[:,0]>c['past'][0]+1e-8)&(abs(points[:,0]-levels[0])<=20+1e-8)));low=set(np.flatnonzero((points[:,1]<c['past'][1]-1e-8)&(abs(points[:,1]-levels[1])<=20+1e-8)))
            assert abs(score-len(high|low)/len(points))<1e-12;audited+=1
            p,baseline,fallback=calibrate(h,score)
        truth=bool(r['forecast'] and any(r['hit'][i] and r['first_'+s+'_future'] for i,s in enumerate(['H','L'])))
        known=bool(r['forecast'] and r['target_known']);publish=p is not None and p>=.50
        rows.append(dict(day=c['day'],cohort=c['cohort'],pub=c['pub'],end=c['end'],level_forecast=r['forecast'],levels=r['levels'],label_known=known,truth=truth,score=score,p=p,baseline=baseline,publish=publish,numeric_fallback=fallback,fit_days=[z['day'] for z in h],fit_max_label_end=h[-1]['end'] if h else None,global_capture=bool(publish and known and truth)))
        if score is not None and known:history.append(dict(day=c['day'],score=score,y=int(truth),end=c['end']))
        if c['y'] is not None and raw is not None:bank.append(dict(error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=base['max_fit_label_end']))
    core.save(PRIVATE/'probabilities.json',rows);core.save(OUT/'run.json',dict(rows=len(rows),independently_audited_paired_scores=audited,all_calibration_labels_closed_before_query=True,no2025plus_read=True,freeze_sha256=core.digest(OUT/'freeze.json')))

def summarize(rr):
    selected=[r for r in rr if r['publish']];scored=[r for r in rr if r['p'] is not None and r['label_known']]
    metrics={}
    for name in ['p','baseline','score']:
        y=np.array([r['truth'] for r in scored],float);p=np.clip([r[name] for r in scored],1e-6,1-1e-6)
        metrics[name]=dict(n=len(scored),Brier=float(np.mean((p-y)**2)),logloss=float(-np.mean(y*np.log(p)+(1-y)*np.log(1-p)))) if len(scored) else dict(n=0,Brier=None,logloss=None)
    bins=[]
    for lo,hi in zip([0,.2,.4,.6,.8],[.2,.4,.6,.8,1.]):
        z=[r for r in scored if lo<=r['p'] and (r['p']<hi or hi==1.)];bins.append(dict(low=lo,high=hi,n=len(z),mean_probability=float(np.mean([r['p'] for r in z])) if z else None,observed=float(np.mean([r['truth'] for r in z])) if z else None))
    hits=sum(r['global_capture'] for r in rr)
    return dict(sessions=len(rr),probabilities=sum(r['p'] is not None for r in rr),missing_probability=sum(r['p'] is None for r in rr),unknown_targets=sum(not r['label_known'] for r in rr),publications=len(selected),frequency=len(selected)/len(rr),selected_unknowns=sum(not r['label_known'] for r in selected),captures_all_days=hits,global_rate=hits/len(rr),conditional_precision=hits/len(selected) if selected else None,numeric_fallbacks=sum(r['numeric_fallback'] for r in rr),proper_scores=metrics,reliability=bins)

def report():
    verify();rr=json.loads((PRIVATE/'probabilities.json').read_text());results={key:summarize([r for r in rr if r['cohort']==key]) for key in ['initial','validation','evaluation']}
    core.save(OUT/'evaluation.json',dict(status='diagnostic_adaptive_not_live_confidence',results=results,threshold=.50,freeze_sha256=core.digest(OUT/'freeze.json')))
    text='# C02 : confiance sur une capture N14 encore future\n\nNiveauxN14 inchangés, masse de l’union de scénarios appariés dépassant le préfixe, puis un seul calibrateur logistique causal. Seuil50 % fixé avant scores, aucun meilleur seuil recherché. Cible : au moins un extrême capturé dont première occurrence strictementfuture ; ni joint complet ni simple retouche. Aucun prix2025/2026 lu.\n\n| Cohorte | Séances | Probabilités | Publications≥50 % | Captures/toutes séances | Précision conditionnelle |\n|---|---:|---:|---:|---:|---:|\n'
    for key,m in results.items():text+=f"| {key} | {m['sessions']} | {m['probabilities']} | {m['publications']} | {m['captures_all_days']}/{m['sessions']} | {m['conditional_precision']} |\n"
    text+='\nBrier/logloss sur mêmes prédictions éligibles et labels connus (plus petit meilleur) :\n\n'
    for key,m in results.items():
        text+=key+' : '+', '.join(f"{name} n={z['n']}, Brier={z['Brier']}, logloss={z['logloss']}" for name,z in m['proper_scores'].items())+'.\n\n'
    text+='2024 est réutilisé, les probabilités sont des estimations historiques non garanties. Tous les jours restent au dénominateur global ; abstentions/inconnues échouent. Les niveaux diagnostiques quotidiens demeurent ; aucune activation ni confiance live. Fiabilité par cinq classes fixes, fréquences et inconnues détaillées dans evaluation.json. Une masse de scénarios n’est pas par déclaration une probabilité. Une hausse conditionnelle ou un meilleur Brier ne démontre ni50 %global ni meilleur placement. Aucun seuil alternatif ne sera testé après ces scores.\n'
    with (core.ROOT/'docs/NQ_C02_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print(json.dumps(results,indent=2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','report']);a=p.parse_args();globals()[a.action]()
