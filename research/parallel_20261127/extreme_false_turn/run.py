"""2026 reused-development experiment; private inputs remain read-only."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from .remaining_envelope import donor,prefix_state,replay

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'research/parallel_20261127/extreme_false_turn'
PRIVATE=ROOT/'data/databento/parallel_20261127/extreme_false_turn'
LEGACY=Path('D:/Projets/Kestrel/source/data/databento')
HIST=LEGACY/'nq_i05_2026/selected_contract_1min_2020_2025.parquet'
CURRENT=LEGACY/'nq_i04_2026/selected_contract_1min_2026.parquet'
META=LEGACY/'nq_i02_2026/development_events.json'
META26=LEGACY/'nq_i02_2026/events2026.json'
CAL=ROOT/'research/kestrel/nq_n14_2026_authorized/calendar.csv'
PROTOCOL=ROOT/'docs/PARALLEL_EXTREME_FALSE_TURN_20261127.md'


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,o):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(o,f,indent=2,allow_nan=False)
def epoch(x):return pd.DatetimeIndex(pd.to_datetime(x,utc=True)).as_unit('ns').asi8/1e9


def stream_list(path):
    decoder=json.JSONDecoder();buf='';ended=False;started=False
    with path.open(encoding='utf-8') as f:
        while True:
            if not buf and not ended:
                chunk=f.read(65536);ended=not chunk;buf+=chunk
            buf=buf.lstrip()
            if not started:
                if not buf:raise ValueError('Missing JSON list')
                assert buf[0]=='[';buf=buf[1:];started=True;continue
            buf=buf.lstrip(' ,\r\n\t')
            if buf.startswith(']'):return
            try:o,n=decoder.raw_decode(buf)
            except json.JSONDecodeError:
                if ended:raise
                chunk=f.read(65536);ended=not chunk;buf+=chunk;continue
            yield o;buf=buf[n:]


def metadata():
    fields=['day','start','end','contract','target_known','target','first']
    result=[]
    for path in [META,META26]:
        for d in stream_list(path):
            if '2025-01-01'<=d['day']<='2026-08-06':result.append({k:d[k] for k in fields})
    assert [d['day'] for d in result]==sorted(set(d['day'] for d in result))
    assert sum(d['day'].startswith('2026') for d in result)==155
    return result


def register():
    paths=[Path(__file__),OUT/'remaining_envelope.py',OUT/'test_remaining_envelope.py',PROTOCOL,HIST,CURRENT,META,META26,CAL]
    save(OUT/'freeze.json',dict(status='before_first_parallel_envelope_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):digest(p) for p in paths},policies=['T','V'],pool=60,min_pool=40,threshold=.8,local_scale_window=60,deadline_minutes_before_close=30,new_fits=0,tolerances=[10,20],source_2026_reused=True))


def verify():
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert digest(Path(p))==h,p


def classify(s,d,first,half):
    j=0 if s['side']=='H' else 1;error=s['center']-d['target'][j] if d['target_known'] else None;hit=bool(error is not None and abs(error)<=half+1e-8)
    delta=None if first is None else (first[j]-s['emitted_at'])/60
    timing='uncertified' if delta is None else 'strict_future' if delta>0 else 'boundary' if delta==0 else 'near_formation' if delta>=-5 else 'late_confirmation'
    return dict(hit=hit,strict_hit=hit and timing=='strict_future',timing=timing,lead_minutes=delta,error_points=error)


def phase(pub):
    h=pd.Timestamp(pub,unit='s',tz='UTC').tz_convert('America/New_York').hour
    return '18-00' if h>=18 else '00-08' if h<8 else '08-12' if h<12 else '12-17'


def wilson(k,n):
    if not n:return None
    z=1.959963984540054;p=k/n;den=1+z*z/n;mid=(p+z*z/(2*n))/den;half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [mid-half,mid+half]
def desc(x):return dict(n=len(x),mean=float(np.mean(x)) if x else None,median=float(np.median(x)) if x else None)


def summarize(rows,candidates,days):
    weeks=sorted(set(str(pd.Timestamp(d['day']).to_period('W-SUN')) for d in days));policies={}
    for method in ['T','V']:
        rr=[r for r in rows if r['method']==method];ss=[s for r in rr for s in r['signals']];n=len(ss);counts={}
        for mode in ['point','zone']:
            H=L=joint=union=sh=sl=sjoint=sunion=0
            for r in rr:
                hh={s['side']:s[mode]['hit'] for s in r['signals']};ff={s['side']:s[mode]['strict_hit'] for s in r['signals']};h=hh.get('H',False);l=hh.get('L',False);fh=ff.get('H',False);fl=ff.get('L',False)
                H+=h;L+=l;joint+=h and l;union+=h or l;sh+=fh;sl+=fl;sjoint+=fh and fl;sunion+=fh or fl
            counts[mode]=dict(H=H,L=L,joint=joint,union=union,correct=H+L,false_or_unknown=n-H-L,precision=(H+L)/n if n else None,precision_CI95=wilson(H+L,n),correct_per_week=(H+L)/len(weeks),strict_H=sh,strict_L=sl,strict_joint=sjoint,strict_union=sunion)
        weekly={w:dict(signals=sum(len(r['signals']) for r in rr if str(pd.Timestamp(r['day']).to_period('W-SUN'))==w),correct=sum(s['point']['hit'] for r in rr if str(pd.Timestamp(r['day']).to_period('W-SUN'))==w for s in r['signals'])) for w in weeks};known=[s for s in ss if s['point']['error_points'] is not None]
        policies[method]=dict(n=155,signals=n,signal_days=sum(bool(r['signals']) for r in rr),no_signal_days=sum(not r['signals'] for r in rr),weeks=len(weeks),weeks_without_signal=sum(w['signals']==0 for w in weekly.values()),weekly=weekly,counts=counts,correct_timing={t:sum(s['point']['hit'] and s['point']['timing']==t for s in ss) for t in ['strict_future','boundary','near_formation','late_confirmation','uncertified']},abs_error_points=desc([abs(s['point']['error_points']) for s in known]),abs_error_ticks=desc([abs(s['point']['error_points'])/.25 for s in known]),abs_error_bps=desc([abs(s['point']['error_points'])/s['center']*10000 for s in known]),abs_error_local_sigma=desc([abs(s['point']['error_points'])/s['sigma'] for s in known]),minutes_to_close=desc([s['minutes_to_close'] for s in ss]),current_price_distance=desc([abs(s['center']-s['current_close']) for s in ss]))
    diagnostics={};brier={};matched={}
    known=[c for c in candidates if c['outcome']['error_points'] is not None]
    for method in ['T','V']:
        grouped=defaultdict(list);clock=defaultdict(list)
        for c in known:
            y=int(c['outcome']['hit']);p=c['score_'+method];grouped[(c['day'],c['side'])].append((p,y));clock[(c['side'],c['clock'])].append((p,y))
        brier[method]=dict(day_side_groups=len(grouped),candidate_rows=len(known),brier=float(np.mean([np.mean([(p-y)**2 for p,y in v]) for v in grouped.values()])) if grouped else None,logloss=float(np.mean([np.mean([-y*np.log(np.clip(p,1e-6,1-1e-6))-(1-y)*np.log(np.clip(1-p,1e-6,1-1e-6)) for p,y in v]) for v in grouped.values()])) if grouped else None)
        diffs=[]
        for v in clock.values():
            yes=[p for p,y in v if y];no=[p for p,y in v if not y]
            if yes and no:diffs.append(float(np.mean(yes)-np.mean(no)))
        matched[method]=dict(exact_NY_minute_side_groups_with_both_classes=len(diffs),mean_true_minus_false_score=float(np.mean(diffs)) if diffs else None,constant_groups_not_used_in_this_statistic=len(clock)-len(diffs))
    for ph in ['18-00','00-08','08-12','12-17']:
        cc=[c for c in known if c['phase']==ph];yes=[c for c in cc if c['outcome']['hit']];no=[c for c in cc if not c['outcome']['hit']]
        diagnostics[ph]=dict(near_record_opportunities=len(cc),true=len(yes),false=len(no),prevalence=len(yes)/len(cc) if cc else None,score_true={m:desc([c['score_'+m] for c in yes]) for m in ['T','V']},score_false={m:desc([c['score_'+m] for c in no]) for m in ['T','V']})
    v=policies['V']['counts']['point'];passed=v['precision_CI95'] is not None and v['precision_CI95'][0]>.5 and v['correct_per_week']>=1
    return dict(policies=policies,diagnostic_by_phase=diagnostics,weighted_scores=brier,matched_exact_clock_score_separation=matched,exploratory_usable_gate=passed,not_independent_validation=True,unknown_days=sum(not d['target_known'] for d in days),candidate_unknown_rows=sum(c['outcome']['error_points'] is None for c in candidates))


def prepare():
    verify();meta=metadata();frames=[pd.read_parquet(HIST,filters=[('timestamp','>=',pd.Timestamp('2025-01-01',tz='UTC'))]),pd.read_parquet(CURRENT)];df=pd.concat(frames,ignore_index=True);del frames
    df['t']=epoch(df.timestamp);df['av']=epoch(df.available_at);groups={cid:z.set_index('t') for cid,z in df.groupby('instrument_id',sort=False)};del df
    cal=pd.read_csv(CAL);cal['s']=epoch(cal.start);cal['e']=epoch(cal.end);calendar={d:z for d,z in cal.groupby('session')};history=[];ledger=[];candidate_archive=[];coverage=[];version=digest(OUT/'freeze.json');evaluated=[]
    for num,d in enumerate(meta):
        z=calendar[d['day']];expected=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);b=groups[d['contract']].reindex(expected);a=np.column_stack([expected,b[['open','high','low','close','volume','av']].to_numpy(float)]);end_clock=pd.Timestamp(d['end'],unit='s',tz='UTC').tz_convert('America/New_York').strftime('%H:%M')
        if d['day'].startswith('2026'):
            signals,cc,q=replay(a,expected,d['start'],d['end'],end_clock,history)
        # Actual outcomes are not an input to replay. Build them only now.
        intact,_,_,_=prefix_state(a,expected);complete=bool(intact.all());first=None;target_match=False
        if complete and d['target_known']:
            actual=[float(a[:,2].max()),float(a[:,3].min())];ff=[float(expected[np.flatnonzero(a[:,2]==actual[0])[0]]),float(expected[np.flatnonzero(a[:,3]==actual[1])[0]])];target_match=np.array_equal(actual,d['target'])
            if target_match and np.array_equal(np.floor(np.asarray(ff)/300)*300,d['first']):first=ff
        if d['day'].startswith('2026'):
            evaluated.append(d);coverage.append(dict(day=d['day'],full_grid_complete=complete,target_known=d['target_known'],minute_certified=first is not None,target_match=target_match,**q))
            for c in cc:
                out=classify(c,d,first,10)
                # On complete truth grids, the mathematical barrier identity
                # must agree with direct full-target capture for EVERY query.
                if complete and d['target_known'] and target_match:
                    i=int((np.flatnonzero(expected+60==c['emitted_at']))[0]);j=0 if c['side']=='H' else 1
                    excursion=max(0,float(a[i+1:,2].max())-c['center']) if j==0 else max(0,c['center']-float(a[i+1:,3].min()))
                    assert out['hit']==bool(excursion<=10+1e-8)
                candidate_archive.append({**c,'day':d['day'],'phase':phase(c['emitted_at']),'clock':pd.Timestamp(c['emitted_at'],unit='s',tz='UTC').tz_convert('America/New_York').strftime('%H:%M'),'outcome':out})
            for method,ss in signals.items():
                rows=[]
                for s in ss.values():
                    payload=dict(day=d['day'],method=method,side=s['side'],publication=s['emitted_at'],center=s['center'],contract=d['contract'],point_halfwidth=10,zone_halfwidth=20,version=version)
                    rows.append({**s,'payload':payload,'payload_sha256':hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest(),'point':classify(s,d,first,10),'zone':classify(s,d,first,20),'minutes_to_close':(d['end']-s['emitted_at'])/60})
                ledger.append(dict(day=d['day'],method=method,signals=rows))
        if complete and d['target_known'] and target_match:
            new=donor(a,expected,d['day'],d['end'],end_clock);assert new is not None;history.append(new)
        if num%50==0:print('remaining-envelope',num,d['day'],'closed donors',len(history),flush=True)
    assert len(evaluated)==155
    save(PRIVATE/'signals.json',ledger);save(PRIVATE/'candidates.json',candidate_archive);save(OUT/'coverage.json',coverage);e=summarize(ledger,candidate_archive,evaluated);e.update(freeze_sha256=version,source_date_range=[evaluated[0]['day'],evaluated[-1]['day']],candidate_rows=len(candidate_archive));save(OUT/'evaluation.json',e)
    text='# Risque restant : première comparaison 2026\n\n155séances Jan2–Aug6, développement réutilisé. Signal±10, zone±20, banque60joursclos/mêmehorloge, seuilunique.80.\n\n|Méthode|Signaux|Corrects ponctuels|Précision|Corrects/semaine|Joint/155|Union/155|\n|---|---:|---:|---:|---:|---:|---:|\n'
    for m,r in e['policies'].items():
        p=r['counts']['point'];text+=f"|{m}|{r['signals']}|{p['correct']}|{p['precision']}|{p['correct_per_week']}|{p['joint']}|{p['union']}|\n"
    text+='\nPorte exploratoire exploitable : '+str(e['exploratory_usable_gate'])+'. Les fréquences empiriques de donneurs ne sont pas des probabilités live certifiées. Voir evaluation.json pour fauxretournements aux mêmes horloges, précision temporelle, incertitudes et données manquantes. Aucun seuil réajusté.\n'
    (OUT/'RESULTS.md').write_text(text,encoding='utf-8',newline='\n');print(json.dumps(dict(policies=e['policies'],weighted_scores=e['weighted_scores'],gate=e['exploratory_usable_gate'])),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare']);a=p.parse_args();globals()[a.action]()
