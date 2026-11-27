"""Exactly two causal continuation-policy improvements; no threshold search."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i05 as base
from . import nq_i02 as fits
from . import nq_n01 as core
from . import nq_i04_build as minute26
from .nq_i06_labels import prediction_day,training_day
from .nq_i06_policy import publish
from .complete_nq_n03 import contrast

OUT=core.ROOT/'research/kestrel/nq_i06_2026';PRIVATE=core.ROOT/'data/databento/nq_i06_2026'
FINAL=base.FINAL_CUTOFF;METHODS=['continuation2','first_candidate','clock12','I05_frozen']


def register():
    base.verify();OUT.mkdir(parents=True,exist_ok=True);PRIVATE.mkdir(parents=True,exist_ok=True)
    paths=[Path(__file__),Path(__file__).with_name('nq_i06_labels.py'),Path(__file__).with_name('nq_i06_policy.py'),Path(__file__).with_name('test_nq_i06.py'),Path(base.__file__),Path(fits.__file__),Path(base.model.__file__),core.ROOT/'docs/NQ_I06_CONTINUATION_POLICY_PROPOSAL.md',core.ROOT/'docs/NQ_I06_EXECUTION_CLARIFICATIONS.md',base.OUT/'prepare_manifest.json',base.PRIVATE/'prequential_scores.json',base.PRIVATE/'final_models.json',base.PRIVATE/'scored2026.json']
    core.save(OUT/'freeze.json',dict(status='before_first_continuation_fit',sha256={str(p):core.digest(p) for p in paths},registered_at=pd.Timestamp.now(tz='UTC').isoformat(),improvements=2,policy_evaluated='pi2_only_no_stage_selection',final_cutoff=FINAL))


def verify():
    base.verify()
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def prequential(days,stage,fit=fits.bundle):
    assert [d['day'] for d in days]==sorted(set(d['day'] for d in days)) and all(d['end']<FINAL for d in days)
    scored=[];archive=[];month=None
    for day in days:
        if day['day'][:7]!=month:
            month=day['day'][:7];models,meta=fit(days,scored,day['start']);archive.append(dict(month=month,cutoff=day['start'],meta=meta));print('I06 stage',stage,month,{s:(meta[s]['base']['ready'],meta[s]['calibration']['ready']) for s in ['H','L']},flush=True)
        assert all(d['end']<day['start'] for d in scored);scored.append(base.score_day(day,models,meta))
    models,meta=fit(days,scored,FINAL)
    return scored,archive,dict(models=models,meta=meta,cutoff=FINAL)


def prepare(stage):
    verify();original=json.loads((base.PRIVATE/'prequential_scores.json').read_text());assert all(d['day']<'2026-01-01' for d in original)
    previous=None
    if stage==2:
        manifest=json.loads((OUT/'stage1_manifest.json').read_text());assert manifest['scores_sha256']==core.digest(PRIVATE/'stage1_scores.json')
        previous=json.loads((PRIVATE/'stage1_scores.json').read_text());assert [d['day'] for d in original]==[d['day'] for d in previous]
    days=[training_day(day,FINAL,None if previous is None else previous[i]) for i,day in enumerate(original)];del original,previous
    core.save(PRIVATE/f'stage{stage}_training.json',days)
    scored,archive,final=prequential(days,stage)
    core.save(PRIVATE/f'stage{stage}_scores.json',scored);core.save(PRIVATE/f'stage{stage}_fits.json',archive);core.save(PRIVATE/f'stage{stage}_final.json',final)
    core.save(OUT/f'stage{stage}_manifest.json',dict(stage=stage,months=len(archive),days=len(days),no2026_labels=True,training_sha256=core.digest(PRIVATE/f'stage{stage}_training.json'),scores_sha256=core.digest(PRIVATE/f'stage{stage}_scores.json'),final_sha256=core.digest(PRIVATE/f'stage{stage}_final.json'),freeze_sha256=core.digest(OUT/'freeze.json'),ready={s:{k:final['meta'][s][k]['ready'] for k in ['base','calibration']} for s in ['H','L']}))
    print('I06 stage',stage,'complete',flush=True)


def counts(day,signals):
    hit=[bool(day['target_known'] and s in signals and abs(signals[s]['center']-day['target'][j])<=20+1e-8) for j,s in enumerate(['H','L'])];future=[bool(hit[j] and day['first'][j]>signals[s]['emitted_at']) for j,s in enumerate(['H','L'])]
    return dict(H=int(hit[0]),L=int(hit[1]),joint=int(all(hit)),union=int(any(hit)),strict_joint=int(all(future)),strict_union=int(any(future)))


def evaluate():
    verify();finals={}
    for stage in [1,2]:
        m=json.loads((OUT/f'stage{stage}_manifest.json').read_text());assert m['final_sha256']==core.digest(PRIVATE/f'stage{stage}_final.json');finals[stage]=json.loads((PRIVATE/f'stage{stage}_final.json').read_text());assert finals[stage]['cutoff']==FINAL
    # Development report is descriptive; it cannot select between policy stages.
    historical=json.loads((PRIVATE/'stage2_scores.json').read_text());validation={k:0 for k in ['H','L','joint','union','strict_joint','strict_union']};validation_n=0
    for d in historical:
        if '2021-01-01'<=d['day']<'2024-01-01':
            validation_n+=1;v=counts(d,publish(d).signals)
            for k in validation:validation[k]+=v[k]
    assert validation_n==775
    core.save(OUT/'validation_fixed_policy.json',dict(status='pi2_fixed_no_selection_or_threshold',n=validation_n,counts=validation,stage2_manifest_sha256=core.digest(OUT/'stage2_manifest.json')));del historical
    days=json.loads((base.PRIVATE/'scored2026.json').read_text());df=pd.read_parquet(minute26.CACHE);a=np.column_stack([core.epoch_seconds(df.timestamp),df.instrument_id,df[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(df.available_at)]);rows=[];scored=[];stage_queries={};modes={}
    for day in days:
        one=base.score_day(prediction_day(day),finals[1]['models'],finals[1]['meta']);two=base.score_day(prediction_day(day,one),finals[2]['models'],finals[2]['meta']);scored.append(two);state=publish(two)
        for k,v in state.queries.items():stage_queries[k]=stage_queries.get(k,0)+v
        for k,v in state.emission_modes.items():modes[k]=modes.get(k,0)+v
        bars=a[(a[:,1]==day['contract'])&(a[:,0]>=day['start'])&(a[:,0]<day['end'])]
        for method in METHODS:
            sig=state.signals if method=='continuation2' else base.policy(day,'temporal' if method=='I05_frozen' else method,.5)
            rows.append(dict(day=day['day'],method=method,target_known=day['target_known'],minute_clock_certifiable=day['first1m'] is not None,session_end=day['end'],signals=base.enrich(day,sig,bars)))
    core.save(PRIVATE/'scores2026.json',scored);core.save(PRIVATE/'signals2026.json',rows);results={m:base.summarize(rows,m) for m in METHODS};paired={}
    for control in METHODS[1:]:
        for k in ['joint','union','strict_joint','strict_union']:paired[control+'/'+k]=contrast([{**r,'strict_joint':base.metrics.value(r,k)} for r in rows if r['method']=='continuation2'],[{**r,'strict_joint':base.metrics.value(r,k)} for r in rows if r['method']==control])
    core.save(OUT/'evaluation.json',dict(status='reused2026_exactly_two_improvements_no_stage_selection',results=results,paired=paired,pre_emission_queries_by_mode=stage_queries,emissions_by_mode=modes,freeze_sha256=core.digest(OUT/'freeze.json')))
    text='# I06 : deux améliorations bornées de continuation\n\n2026 réutilisé,155séances et cinq inconnues en échec. Une seule politique π2, deux étapes fixes, aucun seuil ou stage choisi après résultat.\n\n| Politique | Signaux | H | L | Joint complet | Union complète | Joint strict5m | Union stricte5m |\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for m,r in results.items():text+='|'+m+'|'+str(r['signals'])+'|'+'|'.join(str(r['captures'][k])+'/155' for k in ['H','L','joint','union','strict_joint','strict_union'])+'|\n'
    text+='\nRequêtes avant émission par mode : '+json.dumps(stage_queries)+' ; émissions par mode : '+json.dumps(modes)+'. Un repli ne constitue pas un gain du modèle.\n\n'
    for m,r in results.items():text+=m+' : '+json.dumps(r,ensure_ascii=False)+'\n\n'
    text+='Contrastes : '+json.dumps(paired,ensure_ascii=False)+'\n\nNi arrêt optimal exact ni nouvelle information ; cible apprise marginale de prix complet, pas anticipation stricte garantie. Reconnaissance passée, distance, délai, modes de repli et horloge minute certifiable doivent être lus séparément. Aucun live, trade, activation ou seuil2026.\n'
    with (core.ROOT/'docs/NQ_I06_2026_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({m:dict(signals=r['signals'],**r['captures']) for m,r in results.items()},'modes',modes,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare1','prepare2','evaluate']);a=p.parse_args()
    if a.action.startswith('prepare'):prepare(int(a.action[-1]))
    else:globals()[a.action]()
