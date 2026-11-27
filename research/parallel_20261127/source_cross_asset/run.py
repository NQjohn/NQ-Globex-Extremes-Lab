"""One preregistered, no-fit cross-asset rejection contrast on all18days."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
import pandas as pd
from . import audit_local as source
from .policy import replay

ROOT=source.ROOT;OUT=source.OUT;PRIVATE=ROOT/'data/databento/parallel_20261127/source_cross_asset'
PROTOCOL=ROOT/'docs/PARALLEL_SOURCE_CROSS_ASSET_20261127.md'

def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,indent=2,allow_nan=False)

def register():
    audit=json.loads((OUT/'source_audit.json').read_text());assert audit['gate_passed'] and audit['common_complete_days']==18
    paths=[Path(__file__),OUT/'policy.py',OUT/'test_policy.py',OUT/'audit_local.py',OUT/'source_audit.json',PROTOCOL,source.NQ,source.ES]
    save(OUT/'freeze.json',dict(status='before_first_cross_asset_policy_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):source.digest(p) for p in paths},methods=['B','D'],n_sessions=18,window_NY=['10:00','12:00'],halfwidths=[10,20],new_fits=0,availability='bar_start_plus60_seconds_not_extra_lag_not_received_at',gate='D_precision>=.60 AND D_correct>=4 AND D_precision>B_precision',development_reused=True))

def verify():
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert source.digest(Path(p))==h,p

def metric(s,target,first,half):
    j=0 if s['side']=='H' else 1;err=s['center']-target[j];hit=bool(abs(err)<=half+1e-8);delay=(s['emitted_at']-first[j])/60
    return dict(hit=hit,error_points=err,error_ticks=err/.25,error_bps=err/s['center']*10000,error_prefix_range=err/s['NQ_prefix_range'] if s['NQ_prefix_range']>0 else None,delay_minutes=delay,strict_hit=hit and delay<0,timing='future' if delay<0 else 'boundary' if delay==0 else 'near' if delay<=5 else 'late')

def wilson(k,n):
    if not n:return None
    p=k/n;z=1.959963984540054;den=1+z*z/n;mid=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return [mid-half,mid+half]

def summarize(rows):
    weeks=sorted(set(str(pd.Timestamp(r['day']).to_period('W-SUN')) for r in rows));result={}
    for method in ['B','D']:
        rr=[r for r in rows if r['method']==method];flat=[s for r in rr for s in r['signals']];counts={}
        for name in ['point','zone']:
            h=l=j=u=sh=sl=sj=su=0
            for r in rr:
                hit={s['side']:s[name]['hit'] for s in r['signals']};strict={s['side']:s[name]['strict_hit'] for s in r['signals']};H=hit.get('H',False);L=hit.get('L',False);SH=strict.get('H',False);SL=strict.get('L',False);h+=H;l+=L;j+=H and L;u+=H or L;sh+=SH;sl+=SL;sj+=SH and SL;su+=SH or SL
            k=h+l;n=len(flat);counts[name]=dict(correct=k,signals=n,precision=k/n if n else None,ci95_Wilson_descriptive=wilson(k,n),false_or_unknown=n-k,H=h,L=l,joint=j,union=u,strict_H=sh,strict_L=sl,strict_joint=sj,strict_union=su,correct_per_week=k/len(weeks))
        weekly={w:dict(signals=sum(len(r['signals']) for r in rr if str(pd.Timestamp(r['day']).to_period('W-SUN'))==w),correct=sum(s['point']['hit'] for r in rr if str(pd.Timestamp(r['day']).to_period('W-SUN'))==w for s in r['signals'])) for w in weeks}
        med=lambda v:dict(n=len(v),median=float(np.median(v)) if v else None)
        result[method]=dict(n_sessions=len(rr),signals=len(flat),signal_days=sum(bool(r['signals']) for r in rr),no_signal_days=sum(not r['signals'] for r in rr),weeks=len(weeks),weekly=weekly,counts=counts,point_correct_timing={key:sum(s['point']['hit'] and s['point']['timing']==key for s in flat) for key in ['future','boundary','near','late']},absolute_error_points=med([abs(s['point']['error_points']) for s in flat]),absolute_error_ticks=med([abs(s['point']['error_ticks']) for s in flat]),absolute_error_bps=med([abs(s['point']['error_bps']) for s in flat]),absolute_error_prefix_range=med([abs(s['point']['error_prefix_range']) for s in flat if s['point']['error_prefix_range'] is not None]),minutes_to_close=med([s['minutes_to_close'] for s in flat]),current_distance=med([abs(s['center']-s['current_close']) for s in flat]))
    d=result['D']['counts']['point'];b=result['B']['counts']['point'];passed=d['precision'] is not None and b['precision'] is not None and d['precision']>=.6 and d['correct']>=4 and d['precision']>b['precision']
    return dict(n_sessions=18,results=result,gate_passed=passed,no_independent_validation_claim=True,no_fit=True)

def evaluate():
    verify();frames={}
    for name,p in [('NQ',source.NQ),('ES',source.ES)]:
        d=pd.read_csv(p,usecols=['time','open','high','low','close','Volume']);d['t']=pd.DatetimeIndex(pd.to_datetime(d.time,utc=True)).as_unit('ns').asi8/1e9;frames[name]=d.set_index('t')
    rows=[];opportunities=[];coverage=[];version=source.digest(OUT/'freeze.json')
    for date in pd.bdate_range('2026-11-02','2026-11-25'):
        stamp=pd.Timestamp(date.date(),tz='America/New_York');start=(stamp-pd.Timedelta(days=1)+pd.Timedelta(hours=18)).timestamp();end=(stamp+pd.Timedelta(hours=17)).timestamp();expected=np.arange(start,end,60);arrays={}
        for name,d in frames.items():
            b=d.reindex(expected);arrays[name]=np.column_stack([expected,b[['open','high','low','close','Volume']].to_numpy(float),expected+60])
        emitted,cc,q=replay(arrays['NQ'],arrays['ES'],expected,end)
        # Closed labels are attached only after the causal replay for the day.
        a=arrays['NQ'];assert np.isfinite(a).all();target=[float(a[:,2].max()),float(a[:,3].min())];first=[float(expected[np.flatnonzero(a[:,2]==target[0])[0]]),float(expected[np.flatnonzero(a[:,3]==target[1])[0]])]
        for c in cc:opportunities.append(dict(day=str(date.date()),event=c,point=metric(c,target,first,10),zone=metric(c,target,first,20)))
        for method,ss in emitted.items():
            sig=[]
            for s in ss.values():
                payload=dict(day=str(date.date()),method=method,contract='NQZ2026',context_contract='ESZ2026',side=s['side'],emitted_at=s['emitted_at'],center=s['center'],point_halfwidth=10,zone_halfwidth=20,version=version)
                sig.append({**s,'minutes_to_close':(end-s['emitted_at'])/60,'point':metric(s,target,first,10),'zone':metric(s,target,first,20),'payload':payload,'payload_sha256':hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()})
            rows.append(dict(day=str(date.date()),method=method,signals=sig))
        coverage.append(dict(day=str(date.date()),**q,candidates=len(cc),divergence_candidates=sum(c['divergence'] for c in cc)))
    save(PRIVATE/'signals.json',rows);save(PRIVATE/'opportunities.json',opportunities);save(OUT/'coverage.json',coverage);result=summarize(rows)
    result['candidate_table']={name:dict(n=len(zz),point_correct=sum(z['point']['hit'] for z in zz),zone_correct=sum(z['zone']['hit'] for z in zz)) for name,zz in [('all_rejections',opportunities),('ES_divergent',[z for z in opportunities if z['event']['divergence']]),('ES_confirmed',[z for z in opportunities if not z['event']['divergence']])]};result['freeze_sha256']=version;save(OUT/'evaluation.json',result)
    print(json.dumps(result),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','evaluate']);args=p.parse_args();globals()[args.action]()
