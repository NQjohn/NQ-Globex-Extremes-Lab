"""First bounded sparse-signal experiment under the 27 November mission."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_i05_build as minute_history
from . import nq_i04_build as minute26
from .nq_s01_policy import replay,widths

OUT=core.ROOT/'research/kestrel/nq_s01_relaunch_20261127'
PRIVATE=core.ROOT/'data/databento/nq_s01_relaunch_20261127'
PROTOCOL=core.ROOT/'docs/NQ_S01_VOLUME_STALL_PROTOCOL.md'
TVEXPORT=Path('C:/Users/John/Downloads/CME_MINI_MNQ1!, 30S.csv')


def read_inputs():
    labels=json.loads((minute_history.PRIVATE/'events2026.json').read_text())
    # Only targets/metadata from this archive, never its old policy candidates.
    days=[{k:d[k] for k in ['day','start','end','contract','target_known','target','first','first1m']} for d in labels]
    assert len(days)==155 and [d['day'] for d in days]==sorted(set(d['day'] for d in days))
    norm=json.loads((minute_history.PRIVATE/'normalizers.json').read_text())
    ref=[d['D20'] for d in norm if '2020-01-01'<=d['day']<'2021-01-01' and d['D20'] is not None and np.isfinite(d['D20']) and d['D20']>0]
    return days,{d['day']:d for d in norm},float(np.median(ref))


def register():
    OUT.mkdir(parents=True,exist_ok=True);PRIVATE.mkdir(parents=True,exist_ok=True)
    old=json.loads((minute_history.OUT/'source_manifest.json').read_text())
    assert core.digest(minute_history.PRIVATE/'events2026.json')==old['events2026_sha256']
    assert core.digest(minute_history.PRIVATE/'normalizers.json')==old['normalizers_sha256']
    assert core.digest(minute26.CACHE)==json.loads((minute26.OUT/'source_manifest.json').read_text())['cache_sha256']
    assert json.loads((minute26.OUT/'source_audit.json').read_text())['status'].startswith('PASS')
    days,norm,ref=read_inputs()
    with TVEXPORT.open(encoding='utf-8-sig',newline='') as f:tv=list(csv.reader(f))
    copy=PRIVATE/'tradingview_MNQ_30s_20261127.csv'
    with copy.open('xb') as f:f.write(TVEXPORT.read_bytes())
    core.save(OUT/'data_inventory.json',dict(received_now=pd.Timestamp.now(tz='UTC').isoformat(),NQ_minute_cache=dict(rows=212223,sessions=155,first=days[0]['day'],last=days[-1]['day'],known_targets=sum(d['target_known'] for d in days),certified_minute_days=sum(d['first1m'] is not None for d in days),schema='OHLCV aggregated minute; no aggressor or book',availability='minute_end_assumption_not_received_at'),TV_current=dict(symbol='CME_MINI:MNQ1!',interval='30S',continuous_back_adjusted=True,market_UI='open_not_latency_certificate',chart_style='Candles',rows=len(tv)-1,first=tv[1][0],last=tv[-1][0],columns=tv[0],volume_present='volume' in [c.lower() for c in tv[0]],delta_present=any('delta' in c.lower() for c in tv[0]),sha256=core.digest(copy),footprint_menu_present=True,calculation_and_plan_current_not_certified=True),Dref_2020=ref,no_NQ_November_complete_dataset_identified=True,no_live_collection_connected=True))
    paths=[Path(__file__),Path(__file__).with_name('nq_s01_policy.py'),Path(__file__).with_name('test_nq_s01.py'),PROTOCOL,core.ROOT/'docs/NQ_RELAUNCH_2026-11-27.md',minute26.CACHE,minute26.OUT/'source_manifest.json',minute26.OUT/'source_audit.json',minute_history.PRIVATE/'normalizers.json',minute_history.PRIVATE/'events2026.json',minute_history.old.source.base26.CAL,OUT/'data_inventory.json']
    core.save(OUT/'freeze.json',dict(status='before_first_S01_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},Dref=ref,methods=['G','V'],new_fits=0,bootstrap=dict(seed=271127,replicates=2000,unit='whole_NY_session_week'),primary_tolerance_total_points=20,zone_total_points=40,scaled_only_secondary=True,development_reused=True))
    print('S01 source inventory and code frozen; Dref',ref,flush=True)


def verify():
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def score(signal,day,half):
    j=0 if signal['side']=='H' else 1;known=day['target_known'];error=signal['center']-day['target'][j] if known else None
    hit=bool(known and abs(error)<=half+1e-8);first=day['first1m'];delay=None if first is None else (signal['emitted_at']-first[j])/60
    timing='uncertified' if delay is None else 'anticipation' if delay<0 else 'near_formation' if delay<=5 else 'late_confirmation'
    return dict(hit=hit,error_points=error,error_ticks=None if error is None else error/.25,error_bps=None if error is None else error/signal['center']*10000,timing=timing,delay_minutes=delay,strict_hit=hit and timing=='anticipation')


def summarize(ledger,days):
    weeks=sorted(set(str(pd.Timestamp(d['day']).to_period('W-SUN')) for d in days));table={};weekly={}
    for method in ['G','V']:
        rr=[r for r in ledger if r['method']==method];n=sum(len(r['signals']) for r in rr);ww={w:dict(signals=0,correct=0) for w in weeks}
        for r in rr:
            w=str(pd.Timestamp(r['day']).to_period('W-SUN'));ww[w]['signals']+=len(r['signals']);ww[w]['correct']+=sum(s['scores']['point_fixed']['hit'] for s in r['signals'])
        results={}
        for mode in ['point_fixed','zone_fixed','point_scaled','zone_scaled']:
            H=L=joint=union=sh=sl=sjoint=sunion=correct=0
            for r in rr:
                hits={s['side']:s['scores'][mode]['hit'] for s in r['signals']};strict={s['side']:s['scores'][mode]['strict_hit'] for s in r['signals']}
                h=bool(hits.get('H',False));l=bool(hits.get('L',False));hh=bool(strict.get('H',False));ll=bool(strict.get('L',False));H+=h;L+=l;joint+=h and l;union+=h or l;sh+=hh;sl+=ll;sjoint+=hh and ll;sunion+=hh or ll
            correct=H+L
            results[mode]=dict(correct=correct,false_or_unverified=n-correct,precision=correct/n if n else None,correct_per_week=correct/len(weeks),H=H,L=L,joint=joint,union=union,strict_H=sh,strict_L=sl,strict_joint=sjoint,strict_union=sunion)
        flat=[s for r in rr for s in r['signals']];known=[s for s in flat if s['scores']['point_fixed']['error_points'] is not None]
        numeric=lambda x:dict(n=len(x),mean=float(np.mean(x)) if x else None,median=float(np.median(x)) if x else None)
        table[method]=dict(n_days=155,signals=n,signal_days=sum(bool(r['signals']) for r in rr),no_signal_days=sum(not r['signals'] for r in rr),weeks=len(weeks),weeks_without_signal=sum(v['signals']==0 for v in ww.values()),signals_per_week=n/len(weeks),counts=results,timing_all_signals={t:sum(s['scores']['point_fixed']['timing']==t for s in flat) for t in ['anticipation','near_formation','late_confirmation','uncertified']},abs_error_points=numeric([abs(s['scores']['point_fixed']['error_points']) for s in known]),abs_error_ticks=numeric([abs(s['scores']['point_fixed']['error_ticks']) for s in known]),abs_error_bps=numeric([abs(s['scores']['point_fixed']['error_bps']) for s in known]),abs_error_D20=numeric([abs(s['scores']['point_fixed']['error_points'])/s['D20'] for s in known]),minutes_to_close=numeric([s['minutes_to_close'] for s in flat]),recognition_delay_minutes=numeric([s['scores']['point_fixed']['delay_minutes'] for s in flat if s['scores']['point_fixed']['delay_minutes'] is not None and s['scores']['point_fixed']['delay_minutes']>=0]),current_price_distance_points=numeric([abs(s['center']-s['current_close']) for s in flat]),missing_error_targets=n-len(known),scaled_point_halfwidth=numeric([s['halfwidths']['point_scaled'] for s in flat]),scaled_zone_halfwidth=numeric([s['halfwidths']['zone_scaled'] for s in flat]))
        weekly[method]=ww
    rng=np.random.default_rng(271127);delta=[]
    for draw in rng.integers(0,len(weeks),size=(2000,len(weeks))):
        totals={m:(sum(weekly[m][weeks[i]]['correct'] for i in draw),sum(weekly[m][weeks[i]]['signals'] for i in draw)) for m in ['G','V']}
        if all(totals[m][1]>0 for m in totals):delta.append(totals['V'][0]/totals['V'][1]-totals['G'][0]/totals['G'][1])
    ci=np.quantile(delta,[.025,.975]).tolist() if len(delta)>=100 else None
    v=table['V']['counts']['point_fixed'];passed=v['precision'] is not None and v['precision']>=.6 and v['correct_per_week']>=1 and ci is not None and ci[0]>0
    return dict(results=table,weekly=weekly,precision_delta_week_bootstrap=dict(ci95=ci,valid_replicates=len(delta),replicates=2000,seed=271127),gate_passed=passed,all_weeks_including_boundary_partial_weeks=weeks)


def prepare():
    verify();days,norm,ref=read_inputs();assert ref==json.loads((OUT/'freeze.json').read_text())['Dref']
    df=pd.read_parquet(minute26.CACHE);df['t']=core.epoch_seconds(df.timestamp);df['av']=core.epoch_seconds(df.available_at);groups={cid:z.set_index('t') for cid,z in df.groupby('instrument_id',sort=False)}
    cal=pd.read_csv(minute_history.old.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);calendar={d:z for d,z in cal.groupby('session',sort=True)}
    ledger=[];candidates=[];coverage=[];version=core.digest(OUT/'freeze.json')
    for day in days:
        z=calendar[day['day']];expected=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);b=groups[day['contract']].reindex(expected);a=np.column_stack([expected,b[['open','high','low','close','volume','av']].to_numpy(float)]);n=norm[day['day']]
        assert n['D20_max_end'] is None or n['D20_max_end']<day['start'];assert n['volume_max_end'] is None or n['volume_max_end']<day['start']
        signals,cc,q=replay(a,expected,day['end'],n['D20'],n['hour_values']);coverage.append(dict(day=day['day'],**q,geometry_candidates=len(cc)))
        # Truth attaches only AFTER irreversible publication replay.
        for c in cc:candidates.append(dict(day=day['day'],event=c,point_outcome=score(c,day,10)))
        for method,ss in signals.items():
            decorated=[]
            for side,s in ss.items():
                half=widths(n['D20'],ref);payload=dict(day=day['day'],contract=day['contract'],method=method,side=side,emitted_at=s['emitted_at'],center=s['center'],halfwidths=half,version=version)
                decorated.append({**s,'D20':n['D20'],'halfwidths':half,'minutes_to_close':(day['end']-s['emitted_at'])/60,'payload':payload,'payload_sha256':hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest(),'scores':{k:score(s,day,v) for k,v in half.items()}})
            ledger.append(dict(day=day['day'],method=method,signals=decorated))
    core.save(PRIVATE/'signals2026.json',ledger);core.save(PRIVATE/'candidates2026.json',candidates);core.save(OUT/'coverage.json',coverage)
    evaluation=summarize(ledger,days);evaluation.update(development_reused=True,no_fit=True,freeze_sha256=version,unknown_targets=sum(not d['target_known'] for d in days),source_dates=[days[0]['day'],days[-1]['day']]);core.save(OUT/'evaluation.json',evaluation)
    report='# S01 — signaux rares, premier résultat 2026\n\n155 séances du 2 janvier au 6 août, développement réutilisé. Signal ponctuel ±10 ; zone ±20 séparée. Prix émis = close réellement disponible.\n\n|Politique|Signaux|Corrects ponctuels|Précision|Corrects/semaine|Joint /155|Union /155|\n|---|---:|---:|---:|---:|---:|---:|\n'
    for method,r in evaluation['results'].items():
        p=r['counts']['point_fixed'];report+=f"|{method}|{r['signals']}|{p['correct']}|{p['precision']}|{p['correct_per_week']}|{p['joint']}|{p['union']}|\n"
    report+='\nPorte exploratoire passée : '+str(evaluation['gate_passed'])+'. IC95 de différence de précision par semaines : '+str(evaluation['precision_delta_week_bootstrap'])+'.\n\nToutes les semaines, y compris semaines partielles aux bornes, restent comptées. Largeurs proportionnelles secondaires uniquement, sans remplacer le score fixe. Ni volume signé ni absorption prouvée. Voir evaluation.json pour zones, temps/erreurs et abstentions. Aucun flux live raccordé et aucune prévision prospective revendiquée.\n'
    with (core.ROOT/'docs/NQ_S01_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(report)
    print(json.dumps({k:dict(signals=v['signals'],point=v['counts']['point_fixed'],timing=v['timing_all_signals']) for k,v in evaluation['results'].items()}), 'gate',evaluation['gate_passed'],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare']);a=p.parse_args();globals()[a.action]()
