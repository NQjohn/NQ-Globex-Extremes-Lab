"""Bounded November source experiment, not a prospective validation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import audit_nq_new_sources_20261127 as access
from .nq_s02_policy import replay
from .nq_s01 import score

OUT=core.ROOT/'research/kestrel/nq_s02_volume_clock_20261127'
PRIVATE=core.ROOT/'data/databento/nq_s02_volume_clock_20261127'
_legacy_inputs=json.loads((core.ROOT/'research/migrations/nq_20261127/legacy_private_inputs.json').read_text())
CSV=Path(os.environ.get('NQ_S02_SOURCE_CSV',str(Path(_legacy_inputs['future_S02_source_export_root'])/'CME_MINI_NQZ2026, 1 (1).csv')))
PROTOCOL=core.ROOT/'docs/NQ_S02_VOLUME_CLOCK_RETEST_PROTOCOL.md'


def register():
    a=json.loads((access.OUT/'source_audit.json').read_text());assert len(a['regular_grid_complete_days'])==18
    expected=[r['sha256'] for r in a['exports'] if r['name']==CSV.name][0];assert core.digest(CSV)==expected
    OUT.mkdir(parents=True,exist_ok=True);PRIVATE.mkdir(parents=True,exist_ok=True)
    paths=[Path(__file__),Path(__file__).with_name('nq_s02_policy.py'),Path(__file__).with_name('test_nq_s02.py'),Path(__file__).with_name('nq_s01.py'),PROTOCOL,core.ROOT/'docs/NQ_SOURCE_ACCESS_AND_NEXT_TEST_2026-11-27.md',CSV,access.OUT/'source_audit.json']
    core.save(OUT/'freeze.json',dict(status='before_first_S02_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},methods=['T','V'],source_days=18,warmup_days=5,evaluation_days=13,no_fit=True,development_exploratory=True,no_holiday_or_partial_session_scored=True))


def verify():
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def input_days():
    df=pd.read_csv(CSV,usecols=['time','open','high','low','close','Volume']);df['t']=core.epoch_seconds(pd.to_datetime(df.time,utc=True));df=df.set_index('t');assert df.index.is_unique
    for date in pd.bdate_range('2026-11-02','2026-11-25'):
        stamp=pd.Timestamp(date.date(),tz='America/New_York');start=(stamp-pd.Timedelta(days=1)+pd.Timedelta(hours=18)).timestamp();end=(stamp+pd.Timedelta(hours=17)).timestamp();expected=np.arange(start,end,60);b=df.reindex(expected);values=np.column_stack([expected,b[['open','high','low','close','Volume']].to_numpy(float),expected+60])
        yield str(date.date()),start,end,expected,values


def describe(x):
    return dict(n=len(x),median=float(np.median(x)) if x else None,mean=float(np.mean(x)) if x else None)


def summarize(rows):
    weeks=sorted(set(str(pd.Timestamp(r['day']).to_period('W-SUN')) for r in rows));result={}
    for method in ['T','V']:
        rr=[r for r in rows if r['method']==method];flat=[s for r in rr for s in r['signals']];n=len(flat);counts={}
        for mode in ['point','zone']:
            H=L=joint=union=strict=0
            for r in rr:
                hit={s['side']:s[mode]['hit'] for s in r['signals']};H+=hit.get('H',False);L+=hit.get('L',False);joint+=hit.get('H',False) and hit.get('L',False);union+=any(hit.values());strict+=sum(s[mode]['strict_hit'] for s in r['signals'])
            correct=H+L;precision=correct/n if n else None
            ci=None
            if n:
                z=1.959963984540054;den=1+z*z/n;mid=(precision+z*z/(2*n))/den;half=z*np.sqrt(precision*(1-precision)/n+z*z/(4*n*n))/den;ci=[mid-half,mid+half]
            counts[mode]=dict(correct=correct,false_or_unverified=n-correct,precision=precision,ci95_Wilson_descriptive=ci,correct_per_week=correct/len(weeks),H=H,L=L,joint=joint,union=union,strict_correct=strict)
        timing={t:sum(s['point']['hit'] and s['point']['timing']==t for s in flat) for t in ['anticipation','near_formation','late_confirmation','uncertified']}
        weekly={w:dict(signals=sum(len(r['signals']) for r in rr if str(pd.Timestamp(r['day']).to_period('W-SUN'))==w),correct=sum(s['point']['hit'] for r in rr if str(pd.Timestamp(r['day']).to_period('W-SUN'))==w for s in r['signals'])) for w in weeks}
        known=[s for s in flat if s['point']['error_points'] is not None]
        result[method]=dict(n_days=len(rr),weeks=len(weeks),signals=n,no_signal_days=sum(not r['signals'] for r in rr),weekly=weekly,counts=counts,correct_point_timing=timing,absolute_error_points=describe([abs(s['point']['error_points']) for s in known]),absolute_error_ticks=describe([abs(s['point']['error_ticks']) for s in known]),absolute_error_bps=describe([abs(s['point']['error_bps']) for s in known]),absolute_error_D5=describe([abs(s['point']['error_points'])/s['D5'] for s in known]),minutes_to_close=describe([s['minutes_to_close'] for s in flat]),correct_delay_minutes=describe([s['point']['delay_minutes'] for s in flat if s['point']['hit'] and s['point']['delay_minutes'] is not None]),clock_steps=sum(r['quality']['steps'][method] for r in rr))
    v=result['V']['counts']['point'];t=result['T']['counts']['point'];passed=v['precision'] is not None and v['precision']>=.6 and v['correct']>=3 and t['precision'] is not None and v['precision']>t['precision']
    return dict(results=result,exploratory_continuation_gate=passed,not_confirmatory_even_if_passed=True,source='CME_MINI:NQZ2026 TradingView export',evaluation_dates=['2026-11-09','2026-11-25'],n=13,week_list=weeks,no_live_receipt_certification=True)


def prepare():
    verify();history=[];ledger=[];traces=[];norm=[];version=core.digest(OUT/'freeze.json')
    for day,start,end,expected,values in input_days():
        past=history[-5:];assert all(h['end']<start for h in past);D5=float(np.median([h['range'] for h in past])) if len(past)==5 else None;Q=float(np.median([h['volume'] for h in past])/100) if len(past)==5 else None
        signals,trace,quality=replay(values,expected,end,D5,Q)
        # The truth and source's full-session certification are attached after
        # publication replay. Unknown dates never disappear from evaluation.
        valid=np.isfinite(values).all(axis=1)&(values[:,5]>=0)&(values[:,2]>=np.maximum(values[:,1],values[:,4]))&(values[:,3]<=np.minimum(values[:,1],values[:,4]))&(values[:,2]>=values[:,3]);known=bool(valid.all());target=[float(values[:,2].max()),float(values[:,3].min())] if known else None;first=[float(expected[np.flatnonzero(values[:,2]==target[0])[0]]),float(expected[np.flatnonzero(values[:,3]==target[1])[0]])] if known else None
        if day>='2026-11-09':
            d=dict(target_known=known,target=target,first1m=first)
            norm.append(dict(day=day,D5=D5,Q=Q,source_days=[h['day'] for h in past],latest_end=max((h['end'] for h in past),default=None)))
            for method,ss in signals.items():
                decorated=[]
                for s in ss.values():
                    payload=dict(day=day,method=method,contract='NQZ2026',side=s['side'],publication=s['emitted_at'],center=s['center'],point_halfwidth=10,zone_halfwidth=20,version=version)
                    decorated.append({**s,'point':score(s,d,10),'zone':score(s,d,20),'minutes_to_close':(end-s['emitted_at'])/60,'payload':payload,'payload_sha256':hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()})
                ledger.append(dict(day=day,method=method,signals=decorated,quality=quality,target_known=known))
            traces.append(dict(day=day,trace=trace))
        if known:history.append(dict(day=day,end=end,range=target[0]-target[1],volume=float(values[:,5].sum())))
    assert len(ledger)==26
    core.save(PRIVATE/'signals.json',ledger);core.save(PRIVATE/'traces.json',traces);core.save(OUT/'normalization_manifest.json',norm);e=summarize(ledger);e.update(freeze_sha256=version,unknown_dates=sum(not r['target_known'] for r in ledger if r['method']=='T'));core.save(OUT/'evaluation.json',e)
    text='# S02 : horloge volume / temps, novembre exploratoire\n\n13 séances du9au25nov, cinq séances antérieures de normalisation, trois semaines dont une partielle. Prix d\'émission = close courant ; signal±10, zone±20.\n\n|Horloge|Signaux|Corrects ±10|Précision|Corrects/semaine|Joint /13|\n|---|---:|---:|---:|---:|---:|\n'
    for m,r in e['results'].items():
        p=r['counts']['point'];text+=f"|{m}|{r['signals']}|{p['correct']}|{p['precision']}|{p['correct_per_week']}|{p['joint']}|\n"
    text+='\nPorte exploratoire : '+str(e['exploratory_continuation_gate'])+'. Jamais une preuve confirmatoire sur ces13jours. Aucun seuil modifié après score.\n'
    with (core.ROOT/'docs/NQ_S02_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print(json.dumps(e),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare']);a=p.parse_args();globals()[a.action]()
