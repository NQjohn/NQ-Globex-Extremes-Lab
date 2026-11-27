"""One frozen sequential minute policy, using unchanged I02 fits/calibration."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import scipy
from . import nq_i05_build as source
from . import nq_i05_cache as cache
from . import nq_i02 as old
from . import nq_i02_model as model
from . import nq_i01 as metrics
from . import nq_i04_build as minute26
from . import nq_n01 as core
from .complete_nq_n03 import contrast

OUT=cache.OUT;PRIVATE=cache.PRIVATE
THRESHOLDS=[.50,.65,.80]
FINAL_CUTOFF=pd.Timestamp('2026-01-01',tz='America/New_York').timestamp()
METHODS=['temporal','first_candidate','clock12']


def score_day(day,models,meta):
    for side in ['H','L']:
        for stage in ['base','calibration']:
            m=meta[side][stage];assert m['latest_end'] is None or m['latest_end']<m['cutoff']
    return old.score_day(day,models,meta)


def policy(day,method,threshold):
    if method=='temporal':signals=model.select_signals(day['candidates'],threshold,day['end'])
    else:
        assert method in ['first_candidate','clock12'];signals=deepcopy(day[method])
        # Restrict every emission to the same predictive whitelist as I02.
        signals={s:model.select_signals([{**r,'probability':1.}],0.,day['end'])[s] for s,r in signals.items()}
        for r in signals.values():r.pop('probability',None)
    assert len(signals)<=2
    for s,r in signals.items():
        assert s==r['side'] and r['emitted_at']<=day['end']-3600
        assert abs(r['center']-r['current_close'])<=20+1e-8 and abs(r['center']/.25-round(r['center']/.25))<1e-8
    return signals


def prequential(days,fit=old.bundle,scorer=score_day):
    assert [d['day'] for d in days]==sorted(set(d['day'] for d in days));assert all(d['day']<'2026-01-01' for d in days)
    scored=[];fits=[];month=None;models=meta=None
    for day in days:
        assert all(d['end']<day['start'] for d in scored)
        if day['day'][:7]!=month:
            month=day['day'][:7];models,meta=fit(days,scored,day['start']);fits.append(dict(month=month,cutoff=day['start'],meta=meta))
            print('I05 monthly fit',month,{s:(meta[s]['base']['ready'],meta[s]['calibration']['ready']) for s in ['H','L']},flush=True)
        scored.append(scorer(day,models,meta))
    final,finalmeta=fit(days,scored,FINAL_CUTOFF)
    return scored,fits,dict(models=final,meta=finalmeta,cutoff=FINAL_CUTOFF)


def register():
    source.verify();paths=[Path(__file__),Path(old.__file__),Path(model.__file__),Path(__file__).with_name('nq_c02.py'),Path(__file__).with_name('test_nq_i05_model.py'),Path(__file__).with_name('nq_i01.py'),Path(__file__).with_name('complete_nq_n03.py'),source.PROTOCOL,core.ROOT/'docs/NQ_I05_EXECUTION_CLARIFICATIONS.md',OUT/'source_freeze.json',OUT/'source_manifest.json',PRIVATE/'development_events.json',PRIVATE/'events2026.json']
    core.save(OUT/'model_freeze.json',dict(status='before_first_market_fit_and_selection',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},thresholds=THRESHOLDS,numpy=np.__version__,scipy=scipy.__version__,policies=METHODS,final_cutoff=FINAL_CUTOFF))


def verify():
    source.verify()
    for p,h in json.loads((OUT/'model_freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def prepare():
    verify();days=json.loads((PRIVATE/'development_events.json').read_text());scored,fits,final=prequential(days)
    core.save(PRIVATE/'prequential_scores.json',scored);core.save(PRIVATE/'fit_archive.json',fits);core.save(PRIVATE/'final_models.json',final)
    core.save(OUT/'prepare_manifest.json',dict(months=len(fits),development_days=len(days),no2026_labels_used=True,final_models_sha256=core.digest(PRIVATE/'final_models.json'),scores_sha256=core.digest(PRIVATE/'prequential_scores.json'),model_freeze_sha256=core.digest(OUT/'model_freeze.json'),final_ready={s:{stage:final['meta'][s][stage]['ready'] for stage in ['base','calibration']} for s in ['H','L']}))
    print('I05 prepare complete; no 2026 score aggregated',flush=True)


def simple_counts(days,method,threshold):
    result={k:0 for k in ['H','L','joint','union','strict_H','strict_L','strict_joint','strict_union']};result.update(n=len(days),signals=0)
    for day in days:
        sig=policy(day,method,threshold);result['signals']+=len(sig)
        hit=[bool(day['target_known'] and s in sig and abs(sig[s]['center']-day['target'][j])<=20+1e-8) for j,s in enumerate(['H','L'])]
        strict=[bool(hit[j] and day['first'][j]>sig[s]['emitted_at']) for j,s in enumerate(['H','L'])]
        for key,v in dict(H=hit[0],L=hit[1],joint=all(hit),union=any(hit),strict_H=strict[0],strict_L=strict[1],strict_joint=all(strict),strict_union=any(strict)).items():result[key]+=int(v)
    return result


def select():
    verify();days=[d for d in json.loads((PRIVATE/'prequential_scores.json').read_text()) if '2021-01-01'<=d['day']<'2024-01-01'];assert len(days)==775
    counts={str(t):simple_counts(days,'temporal',t) for t in THRESHOLDS};threshold=max(THRESHOLDS,key=lambda t:(counts[str(t)]['joint'],-t));controls={m:simple_counts(days,m,threshold) for m in METHODS[1:]}
    core.save(OUT/'selection.json',dict(status='fixed_before_2026_aggregation',threshold=threshold,validation=counts,controls=controls,prepare_manifest_sha256=core.digest(OUT/'prepare_manifest.json'),final_models_sha256=core.digest(PRIVATE/'final_models.json')))
    print('I05 selection',threshold,'validation joint',{k:v['joint'] for k,v in counts.items()},'controls',controls,flush=True)


def enrich(day,signals,bars):
    result={};c=dict(target_known=day['target_known'],target=day['target'],first=day['first'],end=day['end'])
    for side,signal in signals.items():
        payload=deepcopy(signal);sha=hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest();r=metrics.evaluate_signal(payload,c,bars)
        first=None if day['first1m'] is None else day['first1m'][0 if side=='H' else 1]
        r.update(emission_payload=payload,emission_payload_sha256=sha,minute_clock_certifiable=first is not None,first1m_bar_start=first,strict1m_hit=bool(r['hit'] and first is not None and first>r['emitted_at']),recognition_delay1m=None if not(r['hit'] and first is not None and first<r['emitted_at']) else [max(0,(r['emitted_at']-first-60)/60),(r['emitted_at']-first)/60])
        result[side]=r
    return result


def summarize(rows,method):
    # Existing I02 summary is reused by relabelling one method at a time.
    selected=[r for r in rows if r['method']==method]
    # I02 requires both named groups to be nonempty. The second alias is only
    # an internal adapter; its summary is discarded, never an extra observation.
    v=old.summarize([{**r,'method':alias} for alias in ['temporal','clock12'] for r in selected])['temporal'];v['any_emitted']=sum(bool(r['signals']) for r in selected)
    flags=[{s:bool(r['signals'].get(s,{}).get('strict1m_hit',False)) for s in ['H','L']} for r in selected]
    v['minute_clock_all_days']={key:sum(int(value) for value in values) for key,values in dict(H=[f['H'] for f in flags],L=[f['L'] for f in flags],joint=[f['H'] and f['L'] for f in flags],union=[f['H'] or f['L'] for f in flags]).items()}
    v['minute_clock_certifiable_days']=sum(r['minute_clock_certifiable'] for r in selected)
    v['recognition_delay1m_lower']=metrics.describe([s['recognition_delay1m'][0] for r in selected for s in r['signals'].values() if s['recognition_delay1m'] is not None]);v['recognition_delay1m_upper']=metrics.describe([s['recognition_delay1m'][1] for r in selected for s in r['signals'].values() if s['recognition_delay1m'] is not None])
    return v


def evaluate():
    verify();selection=json.loads((OUT/'selection.json').read_text());assert selection['prepare_manifest_sha256']==core.digest(OUT/'prepare_manifest.json') and selection['final_models_sha256']==core.digest(PRIVATE/'final_models.json')
    final=json.loads((PRIVATE/'final_models.json').read_text());assert final['cutoff']==FINAL_CUTOFF
    days=json.loads((PRIVATE/'events2026.json').read_text());assert len(days)==155;df=pd.read_parquet(minute26.CACHE);df['t']=core.epoch_seconds(df.timestamp);a=np.column_stack([df.t,df.instrument_id,df[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(df.available_at)])
    rows=[];scored=[]
    for day in days:
        current=score_day(day,final['models'],final['meta']);scored.append(current);bars=a[(a[:,1]==day['contract'])&(a[:,0]>=day['start'])&(a[:,0]<day['end'])]
        for method in METHODS:rows.append(dict(day=day['day'],method=method,target_known=day['target_known'],minute_clock_certifiable=day['first1m'] is not None,session_end=day['end'],signals=enrich(day,policy(current,method,selection['threshold']),bars)))
    assert core.digest(PRIVATE/'final_models.json')==selection['final_models_sha256'];core.save(PRIVATE/'scored2026.json',scored);core.save(PRIVATE/'signals2026.json',rows)
    results={m:summarize(rows,m) for m in METHODS};paired={}
    for control in METHODS[1:]:
        for key in ['joint','union','strict_joint','strict_union']:
            paired[control+'/'+key]=contrast([{**r,'strict_joint':metrics.value(r,key)} for r in rows if r['method']=='temporal'],[{**r,'strict_joint':metrics.value(r,key)} for r in rows if r['method']==control])
    core.save(OUT/'evaluation.json',dict(status='reused2026_pre2026_fixed_models_no_retuning',selection_sha256=core.digest(OUT/'selection.json'),threshold=selection['threshold'],results=results,paired=paired))
    text='# I05 : premier franchissement sur candidats minute proches\n\n155 séances 2026 réutilisées, cinq cibles inconnues en échec, maximum deux signaux immuables, ±20 points chacun. Coefficients et calibration avant2026, seuil sélectionné sur2021–23.\n\n| Politique | Signaux | H | L | Joint complet | Union complète | Joint strict5m | Union stricte5m |\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for m,r in results.items():text+='|'+m+'|'+str(r['signals'])+'|'+'|'.join(str(r['captures'][k])+'/155' for k in ['H','L','joint','union','strict_joint','strict_union'])+'|\n'
    text+='\nHorloge5m primaire comparable ; horloge minute seulement sur journées certifiables, non-certifiables toujours échec sur155. Proximité20 contrainte explicite de ce seul essai, pas modification rétroactive de la mission. Reconnaissance passée, délai et distance ne sont pas anticipation. Aucun delta agresseur, live, trade ou activation.\n\n'
    for m,r in results.items():text+=m+' : '+json.dumps(r,ensure_ascii=False)+'\n\n'
    text+='Contrastes appariés : '+json.dumps(paired,ensure_ascii=False)+'\n'
    with (core.ROOT/'docs/NQ_I05_2026_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({m:dict(signals=r['signals'],**r['captures'],strict1m=r['minute_clock_all_days']) for m,r in results.items()},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
