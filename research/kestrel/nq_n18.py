"""Frozen full/future candidate-label contrast, monthly causal fitting."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from . import nq_n01 as core
from . import nq_n14 as n14
from . import nq_n18_classifier as classifier
from .nq_q01_cases import cases
from .nq_n03 import record
from .nq_n15 import flag
from .complete_nq_n03 import contrast

OUT=core.ROOT/'research/kestrel/nq_n18_20261126';PRIVATE=core.ROOT/'data/databento/nq_n18_20261126'
METHODS=['reference11','full_label','future_label']

def register():
    n14.verify();paths=[Path(__file__),Path(classifier.__file__),core.ROOT/'docs/NQ_N18_CANDIDATE_SCORING_REVIEW.md',core.ROOT/'docs/NQ_N18_EXECUTION_CLARIFICATIONS.md',n14.OUT/'manifest.json',n14.OUT/'selection.json',core.DATA,core.CAL]
    core.save(OUT/'freeze.json',dict(registered_at=pd.Timestamp.now(tz='UTC').isoformat(),status='before_real_fit_or_score',sha256={str(p):core.digest(p) for p in paths},sklearn=sklearn.__version__,classifier_params=classifier.HistGradientBoostingClassifier(**classifier.PARAMS).get_params(),planned_new_level_evaluations=2,prior_completed_level_evaluations=45,completed_after_execution=47,tests='6 synthetic geometry/weight/label/fence/driver-poison tests pass; no real classifier fit in tests'))

def verify():
    n14.verify()
    for p,sha in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==sha,p

def prepare():
    verify();cc=[c for c in cases() if c['clock']=='00:00'];references={}
    for name in ['development.json','evaluation_private.json']:
        for r in json.loads((n14.PRIVATE/name).read_text()):
            if r['clock']=='00:00' and r['method']=='marginal_sum':references[r['day']]=r
    history=[];models=meta=month=None;rows=[];fits=[];scores=[];grids_audit=[]
    for index,c in enumerate(cc):
        assert c['day']<'2025-01-01' and all(h['end']<c['pub'] for h in history)
        if c['day'][:7]!=month:
            month=c['day'][:7];models,meta=classifier.fit(history,c['pub']);fits.append(dict(month=month,**meta));print('N18 month',month,'ready',meta['models_ready'],'pool',len(meta['fit_days']),flush=True)
        assert meta['cutoff']<=c['pub'];prediction=classifier.predict(models,c);fallback=prediction is None;reference=references[c['day']]
        firstpast=[bool(c['target_known'] and c['first'][j]<c['pub']) for j in range(2)];edge=[bool(c['target_known'] and c['first'][j]==c['pub']) for j in range(2)]
        rows.append({**reference,'method':'reference11','first_past':firstpast,'first_boundary':edge})
        archive=dict(day=c['day'],month=month,fit_cutoff=meta['cutoff'],fallback=fallback,reason=meta['reason'] if models is None else 'invalid_query_or_score' if fallback else None,grids=None,scores=None)
        if prediction is not None:
            levels,grids,rawscores=prediction;archive.update(grids=[g.tolist() for g in grids],scores={k:v.tolist() for k,v in rawscores.items()})
        for method in METHODS[1:]:
            pair=None if reference['levels'] is None else np.array(reference['levels']) if fallback else levels[method]
            # Active prediction may exist even if N14 is absent; fallback copies status exactly.
            if not fallback:pair=levels[method]
            ready=bool(reference['forecast']) if fallback else True
            r=record(c,method,ready,pair,None,meta['latest_end']);r.update(first_past=firstpast,first_boundary=edge,common_fallback=fallback,fallback_reason=archive['reason'],classifier_fit_cutoff=meta['cutoff']);rows.append(r)
        scores.append(archive)
        structural=classifier.inputs(c);glog=dict(day=c['day'],cohort=c['cohort'],target_known=c['target_known'],grid_available=structural is not None,sizes=None,admissible_pairs=0,H=False,L=False,joint=False,future_union=False,strict_joint=False)
        if structural is not None:
            g=structural[0];glog['sizes']=[len(v) for v in g];glog['admissible_pairs']=int(len(g[0])*len(g[1]))
            if c['target_known']:
                hit=[bool(np.any(abs(g[j]-c['target'][j])<=20+1e-8)) for j in range(2)];future=[hit[j] and c['first'][j]>c['pub'] for j in range(2)];glog.update(H=hit[0],L=hit[1],joint=all(hit),future_union=any(future),strict_joint=all(future))
        grids_audit.append(glog)
        if c['target_known'] and structural is not None:history.append(c)
    core.save(PRIVATE/'development.json',[r for r in rows if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in rows if r['cohort']=='evaluation']);core.save(PRIVATE/'fit_archive.json',fits);core.save(PRIVATE/'score_archive.json',scores);core.save(PRIVATE/'structural_grid.json',grids_audit)
    core.save(OUT/'run.json',dict(cases=len(cc),monthly_fits=len(fits),ready_fit_months=sum(r['models_ready'] for r in fits),real_binary_models_fitted=4*sum(r['models_ready'] for r in fits),actual_new_level_evaluations=2,cumulative_completed_level_evaluations=47,no2025plus_read=True,freeze_sha256=core.digest(OUT/'freeze.json')))

def summary(rows):
    out={}
    for m in METHODS:
        rr=[r for r in rows if r['method']==m];z=core.metrics(rr);z['captures']={k:core.metrics([{**r,'strict_joint':flag(r,k)} for r in rr])['strict_joint'] for k in ['H','L','joint','union','future_H','future_L','future_sum','future_union','strict_joint','past_only','mixed','boundary_capture']};z['common_fallbacks']=sum(r.get('common_fallback',False) for r in rr)
        known=[r for r in rr if r['forecast'] and r['target_known']];z['errors']={side:dict(n=len(known),MAE=float(np.mean([r['error'][j] for r in known]))) for j,side in enumerate(['H','L'])};out[m]=z
    return out

def select():
    verify();rr=json.loads((PRIVATE/'development.json').read_text());v=summary([r for r in rr if r['cohort']=='validation']);choice=max(METHODS,key=lambda m:(v[m]['captures']['future_sum']['count'],-METHODS.index(m)))
    core.save(OUT/'selection.json',dict(status='frozen_before_reused2024_aggregation',choice=choice,validation=v,freeze_sha256=core.digest(OUT/'freeze.json')));print('N18 selection',choice,{m:z['captures']['future_sum']['count'] for m,z in v.items()},flush=True)

def evaluate():
    verify();s=json.loads((OUT/'selection.json').read_text());assert s['freeze_sha256']==core.digest(OUT/'freeze.json');rr=json.loads((PRIVATE/'evaluation_private.json').read_text());v=summary(rr);paired={}
    for ref in ['full_label','reference11']:
        for key in ['H','L','joint','union','future_sum','future_union','strict_joint']:
            a=[{**r,'strict_joint':flag(r,key)} for r in rr if r['method']=='future_label'];b=[{**r,'strict_joint':flag(r,key)} for r in rr if r['method']==ref];z=contrast(a,b)
            if key=='future_sum':z.pop('candidate_only');z.pop('reference_only')
            paired[ref+'/'+key]=z
    structural=json.loads((PRIVATE/'structural_grid.json').read_text());grid_summary={}
    for cohort in ['initial','validation','evaluation']:
        z=[r for r in structural if r['cohort']==cohort];sizes=[r['sizes'] for r in z if r['sizes'] is not None];pairs=[r['admissible_pairs'] for r in z]
        grid_summary[cohort]=dict(sessions=len(z),grid_available=sum(r['grid_available'] for r in z),unknown_targets=sum(not r['target_known'] for r in z),representable={k:sum(r[k] for r in z) for k in ['H','L','joint','future_union','strict_joint']},median_side_grid=np.median(sizes,axis=0).tolist(),median_pairs=float(np.median(pairs)),max_pairs=max(pairs))
    core.save(OUT/'evaluation.json',dict(status='adaptive_reused2024_not_confirmation',choice=s['choice'],results=v,paired=paired,structural_support_diagnostic_not_prediction=grid_summary,selection_sha256=core.digest(OUT/'selection.json')))
    text='# N18 : cible complète contre première occurrence future\n\nMême classifieur contexte×prix candidat,mêmesgrilles/poids/jours/paramètres ; seul change le label. Cette famille existe déjàEXP018/020, le contraste est limité au label temporel marginal. Deux nouvelles méthodes,47évaluations locales exécutées. Aucun N16S,aucune nouvelle lecture2026.\n\nValidation2021–2023 : '+', '.join(f"{m}={z['captures']['future_sum']['count']}côtésfuturs" for m,z in s['validation'].items())+f" ; choix gelé **{s['choice']}**.\n\n|2024réutilisé|H|L|Joint|Union|Hfuture|Lfuture|Unionfuture|\n|---|---:|---:|---:|---:|---:|---:|---:|\n"
    for m,z in v.items():text+='|'+m+'|'+'|'.join(str(z['captures'][k]['count'])+'/259' for k in ['H','L','joint','union','future_H','future_L','future_union'])+'|\n'
    for k,z in paired.items():text+=f"\n- future_label moins{k} :{z['delta_count']:+d}/259,{z['delta_rate']*100:+.2f},IC[{z['ci95'][0]*100:+.2f};{z['ci95'][1]*100:+.2f}]."
    text+='\n\nUnité future_sum=côtés/100séances, autres différences=points de pourcentage. Scores non calibrés et sommes non probabilités d’union/joint. Toutes les dates restent au dénominateur ; inconnues/absences échouent. Support structurel séparé :\n\n'+json.dumps(grid_summary,indent=2)+'\n\nLa représentabilité utilise le futur, ne prédit rien et n’est pas une borne de la méthode complète avec repli N14. Aucun élargissement de grille après observation. Les prix cibles restent HOD/LOD Globex complets, le premier instant futur est un label supplémentaire et les bougies frontière sont distinctes.\n'
    for m,z in v.items():text+=f"\n{m} : publications{z['forecasts']}/259,inconnues{z['unknown_targets']},replis communs{z['common_fallbacks']},passé-seul{z['captures']['past_only']['count']},mixte{z['captures']['mixed']['count']},frontière{z['captures']['boundary_capture']['count']},MAE H{z['errors']['H']['MAE']:.2f},L{z['errors']['L']['MAE']:.2f}pts,n={z['errors']['H']['n']}.\n"
    with (core.ROOT/'docs/NQ_N18_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({m:{k:z['captures'][k]['count'] for k in ['joint','union','future_union']} for m,z in v.items()},flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
