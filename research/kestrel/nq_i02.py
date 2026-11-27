"""Pre-2026 temporal learning/calibration, frozen-threshold 2026 replay."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import scipy
from . import nq_n01 as core
from . import nq_i02_build as source
from . import nq_i02_model as model
from . import nq_i01 as old
from .complete_nq_n03 import contrast

OUT=source.OUT;PRIVATE=source.PRIVATE
THRESHOLDS=[.50,.65,.80];FINAL_CUTOFF=pd.Timestamp('2026-01-01',tz='America/New_York').timestamp()


def register():
    source.verify();paths=[Path(__file__),Path(model.__file__),Path(__file__).with_name('test_nq_i02_model.py'),Path(__file__).with_name('nq_c02.py'),Path(old.__file__),source.PROTOCOL,
        core.ROOT/'docs/NQ_I02_EXECUTION_CLARIFICATIONS.md',OUT/'source_freeze.json',OUT/'source_manifest.json',PRIVATE/'development_events.json',PRIVATE/'events2026.json']
    core.save(OUT/'model_freeze.json',dict(status='before_first_market_fit_and_threshold_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},thresholds=THRESHOLDS,
        numpy=np.__version__,scipy=scipy.__version__,final_training_cutoff=FINAL_CUTOFF,model_tests='synthetic only before freeze',policies2026=2))


def verify():
    source.verify()
    for p,h in json.loads((OUT/'model_freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def bundle(days,scored,cutoff):
    result={};meta={}
    for side in ['H','L']:
        base,bm=model.fit_base(days,side,cutoff);cal,cm=model.fit_calibration(scored,side,cutoff)
        result[side]=dict(base=base,calibration=cal);meta[side]=dict(base=bm,calibration=cm)
    return result,meta


def score_day(day,models,meta):
    result={k:deepcopy(v) for k,v in day.items() if k!='candidates'};result['candidates']=[]
    for row in day['candidates']:
        side=row['side'];raw=model.predict_base(models[side]['base'],row['features']);prob=model.calibrated(models[side]['calibration'],raw)
        assert meta[side]['base']['cutoff']<=row['emitted_at'] and meta[side]['calibration']['cutoff']<=row['emitted_at']
        for stage in ['base','calibration']:
            latest=meta[side][stage]['latest_end'];assert latest is None or latest<row['emitted_at']
        result['candidates'].append({**deepcopy(row),'raw':raw,'probability':prob,
            'base_cutoff':meta[side]['base']['cutoff'],'base_latest_end':meta[side]['base']['latest_end'],
            'calibration_cutoff':meta[side]['calibration']['cutoff'],'calibration_latest_end':meta[side]['calibration']['latest_end'],
            'baseline_probability':meta[side]['calibration'].get('prior')})
    return result


def prepare():
    verify();days=json.loads((PRIVATE/'development_events.json').read_text());assert all(d['day']<'2026-01-01' for d in days)
    assert [d['day'] for d in days]==sorted(set(d['day'] for d in days))
    scored=[];fits=[];month=None;models=meta=None
    for day in days:
        assert all(d['end']<day['start'] for d in scored)
        if day['day'][:7]!=month:
            month=day['day'][:7];models,meta=bundle(days,scored,day['start']);fits.append(dict(month=month,cutoff=day['start'],meta=meta))
            print('I02 fit',month,{s:(meta[s]['base']['ready'],meta[s]['calibration']['ready']) for s in ['H','L']},flush=True)
        scored.append(score_day(day,models,meta))
    final,finalmeta=bundle(days,scored,FINAL_CUTOFF)
    core.save(PRIVATE/'prequential_scores.json',scored);core.save(PRIVATE/'fit_archive.json',fits);core.save(PRIVATE/'final_models.json',dict(models=final,meta=finalmeta,cutoff=FINAL_CUTOFF))
    core.save(OUT/'prepare_manifest.json',dict(months=len(fits),development_days=len(days),no2026_labels_used=True,final_models_sha256=core.digest(PRIVATE/'final_models.json'),scores_sha256=core.digest(PRIVATE/'prequential_scores.json'),model_freeze_sha256=core.digest(OUT/'model_freeze.json'),
        ready_final={s:dict(base=finalmeta[s]['base']['ready'],calibration=finalmeta[s]['calibration']['ready']) for s in ['H','L']}))
    print('I02 pre2026fit/calibration complete; no2026predictions yet')


def simple_counts(days,threshold=None):
    out=dict(n=len(days),signals=0,H=0,L=0,joint=0,union=0,strict_H=0,strict_L=0,strict_joint=0,strict_union=0)
    for day in days:
        sig=day['clock12'] if threshold is None else model.select_signals(day['candidates'],threshold,day['end']);out['signals']+=len(sig);known=day['target_known']
        hit=[bool(known and s in sig and abs(sig[s]['center']-day['target'][j])<=20+1e-8) for j,s in enumerate(['H','L'])]
        future=[bool(hit[j] and day['first'][j]>sig[s]['emitted_at']) for j,s in enumerate(['H','L'])]
        for key,v in dict(H=hit[0],L=hit[1],joint=all(hit),union=any(hit),strict_H=future[0],strict_L=future[1],strict_joint=all(future),strict_union=any(future)).items():out[key]+=int(v)
    return out


def select():
    verify();days=[d for d in json.loads((PRIVATE/'prequential_scores.json').read_text()) if '2021-01-01'<=d['day']<'2024-01-01']
    results={str(t):simple_counts(days,t) for t in THRESHOLDS};clock=simple_counts(days)
    threshold=max(THRESHOLDS,key=lambda t:(results[str(t)]['joint'],-t))
    core.save(OUT/'selection.json',dict(status='threshold_frozen_before_any2026_model_aggregation',threshold=threshold,validation=results,clock12=clock,model_beats_clock_in_validation=results[str(threshold)]['joint']>clock['joint'],prepare_manifest_sha256=core.digest(OUT/'prepare_manifest.json'),final_models_sha256=core.digest(PRIVATE/'final_models.json')))
    print('I02 threshold',threshold,'validation joints',{k:r['joint'] for k,r in results.items()},'clock',clock['joint'],flush=True)


def enrich(day,signals,bars):
    c=dict(target_known=day['target_known'],target=None if day['target'] is None else np.array(day['target']),first=None if day['first'] is None else np.array(day['first']),end=day['end'])
    result={}
    for side,s in signals.items():
        payload=deepcopy(s);sha=hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest()
        r=old.evaluate_signal(payload,c,bars);r['emission_payload_sha256']=sha;r['emission_payload']=payload;result[side]=r
    return result


def summarize(rows):
    result={}
    for method in ['temporal','clock12']:
        rr=[r for r in rows if r['method']==method];ss=[s for r in rr for s in r['signals'].values()];both=sum(len(r['signals'])==2 for r in rr)
        captures={k:sum(old.value(r,k) for r in rr) for k in ['H','L','joint','union','strict_H','strict_L','strict_joint','strict_union']}
        emitted={s:sum(s in r['signals'] for r in rr) for s in ['H','L']}
        result[method]=dict(sessions=len(rr),signals=len(ss),emitted=emitted,both_emitted=both,unknown_days=sum(not r['target_known'] for r in rr),captures=captures,rates={k:v/len(rr) for k,v in captures.items()},
            conditional={**{s:captures[s]/emitted[s] if emitted[s] else None for s in ['H','L']},'joint':captures['joint']/both if both else None},
            recognized_past=sum(s['hit'] and s['first_past'] for s in ss),boundary_captures=sum(s['hit'] and s['boundary'] for s in ss),
            distance_current=old.describe([s['distance_current_to_center'] for s in ss]),minutes_until_close=old.describe([s['minutes_until_close'] for s in ss]),
            recognition_delay_lower=old.describe([s['recognition_delay_minutes_interval'][0] for s in ss if s['recognition_delay_minutes_interval'] is not None]),
            recognition_delay_upper=old.describe([s['recognition_delay_minutes_interval'][1] for s in ss if s['recognition_delay_minutes_interval'] is not None]),
            strict_lead=old.describe([s['future_lead_bar_minutes'] for s in ss if s['future_lead_bar_minutes'] is not None]),
            errors={s:old.describe([abs(r['signals'][s]['error']) for r in rr if s in r['signals'] and r['target_known']]) for s in ['H','L']})
    return result


def evaluate():
    verify();sel=json.loads((OUT/'selection.json').read_text());assert sel['prepare_manifest_sha256']==core.digest(OUT/'prepare_manifest.json') and sel['final_models_sha256']==core.digest(PRIVATE/'final_models.json')
    final=json.loads((PRIVATE/'final_models.json').read_text());assert final['cutoff']==FINAL_CUTOFF
    for s in ['H','L']:
        for stage in ['base','calibration']:
            latest=final['meta'][s][stage]['latest_end'];assert latest is None or latest<FINAL_CUTOFF
    days=json.loads((PRIVATE/'events2026.json').read_text());d=pd.read_parquet(source.base26.NEW);a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)])
    scored=[];rows=[]
    for day in days:
        current=score_day(day,final['models'],final['meta']);scored.append(current)
        bars=a[(a[:,1]==day['contract'])&(a[:,0]>=day['start'])&(a[:,0]<day['end'])]
        for method,signals in [('temporal',model.select_signals(current['candidates'],sel['threshold'],day['end'])),('clock12',day['clock12'])]:
            rows.append(dict(day=day['day'],method=method,target_known=day['target_known'],session_end=day['end'],signals=enrich(day,signals,bars)))
    assert core.digest(PRIVATE/'final_models.json')==sel['final_models_sha256']
    core.save(PRIVATE/'scored2026.json',scored);core.save(PRIVATE/'signals2026.json',rows);v=summarize(rows);paired={}
    for key in ['joint','union','strict_joint','strict_union']:
        paired[key]=contrast([{**r,'strict_joint':old.value(r,key)} for r in rows if r['method']=='temporal'],[{**r,'strict_joint':old.value(r,key)} for r in rows if r['method']=='clock12'])
    calibration={}
    for side in ['H','L']:
        eligible=[(d,[r for r in d['candidates'] if r['side']==side and r['probability'] is not None and r['y'] is not None]) for d in scored]
        eligible=[(d,r) for d,r in eligible if r];metrics=[]
        for day,rr in eligible:
            y=np.array([r['y'] for r in rr]);p=np.clip([r['probability'] for r in rr],1e-9,1-1e-9);b=np.clip([r['baseline_probability'] for r in rr],1e-9,1-1e-9)
            metrics.append([float(np.mean((p-y)**2)),float(np.mean((b-y)**2)),float(np.mean(-y*np.log(p)-(1-y)*np.log(1-p))),float(np.mean(-y*np.log(b)-(1-y)*np.log(1-b)))])
        calibration[side]=dict(known_days=len(eligible),event_rows=sum(len(r) for d,r in eligible),day_weighted_Brier_logloss=None if not metrics else dict(zip(['Brier','baseline_Brier','logloss','baseline_logloss'],np.mean(metrics,axis=0).tolist())))
    core.save(OUT/'evaluation.json',dict(status='2026reused_frozen_pre2026_supervised_models',threshold=sel['threshold'],results=v,paired=paired,calibration=calibration,selection_sha256=core.digest(OUT/'selection.json'),final_models_sha256=core.digest(PRIVATE/'final_models.json')))
    text='# I02 — sélection temporelle,modèles figés avant2026\n\n155séancesJan2–Aug6,5inconnues en échec. CapunHOD/unLOD,total2irrévocables ;cutoffend−60min. Cibleapprise=persistance dans±20de l’extrêmeobservé,pas une garantie d’anticipation.\n\n'
    text+=f"Seuil choisiuniquementsur2021–2023 :{sel['threshold']},jointsdes3essais{ {k:r['joint'] for k,r in sel['validation'].items()} },témoinmidi{sel['clock12']['joint']}. Dépassementducontrôleenvalidation :{sel['model_beats_clock_in_validation']}. Coefficients/standardisations/calibrateurs gelés au1janvier202600NY,pasdelabel2026pourfit.\n\n"
    text+='|Politique2026|Signaux|H|L|Joint|Union|Hstrict|Lstrict|Jointstrict|Unionstricte|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n'
    for m,z in v.items():text+='|'+m+'|'+str(z['signals'])+'|'+'|'.join(str(z['captures'][k])+'/155' for k in ['H','L','joint','union','strict_H','strict_L','strict_joint','strict_union'])+'|\n'
    for m,z in v.items():text+='\n'+m+':'+json.dumps(z,ensure_ascii=False)+'\n'
    text+='\nCalibration,histoirescertifiablesseulement etpoidségalparjour :'+json.dumps(calibration)+'\n'
    for k,x in paired.items():text+=f"\nTemporelmoinsmidi/{k}:{x['delta_count']:+d}/155,{100*x['delta_rate']:+.2f}pp,IC[{100*x['ci95'][0]:+.2f};{100*x['ci95'][1]:+.2f}].\n"
    text+='\nLescapturescomplètespeuventêtrepassées ;lesretards/distanceetstrictes sont obligatoires. Pasdeprobabilitévalidéeparsonnom,ni50%jointannoncé. Trois seuils de développement,unseulchoisiavant2026etuncontrôlemidi autonome ;aucunseuildifférentcôté/année,pasderetuning2026. Les49variantesfixeset3politiquesI01restentarchivesdistinctes. Pasdefluxlivecertifié,deproductionoutrades.\n'
    with (core.ROOT/'docs/NQ_I02_2026_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({m:dict(signals=z['signals'],**z['captures']) for m,z in v.items()},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','select','evaluate']);a=p.parse_args();globals()[a.action]()
