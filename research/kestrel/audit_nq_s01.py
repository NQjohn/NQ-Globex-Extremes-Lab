"""Independent candidate enumeration from source arrays, then signal checks."""
import json
import hashlib
import numpy as np
import pandas as pd
from . import nq_s01 as run
from . import nq_n01 as core


def independent(values,expected,end,scale,norms):
    if scale is None or not np.isfinite(scale) or scale<=0:return []
    a=values;n=len(a);valid=np.isfinite(a).all(axis=1)&(a[:,0]==expected)&(a[:,6]==expected+60)&(a[:,5]>=0)&(a[:,4]>0)&(a[:,2]>=np.maximum(a[:,1],a[:,4]))&(a[:,3]<=np.minimum(a[:,1],a[:,4]))&(a[:,2]>=a[:,3])
    prefix=np.logical_and.accumulate(valid);high=np.maximum.accumulate(a[:,2]);low=np.minimum.accumulate(a[:,3]);idx=np.arange(n)
    lastH=np.maximum.accumulate(np.where(np.r_[True,a[1:,2]>high[:-1]],idx,-1));lastL=np.maximum.accumulate(np.where(np.r_[True,a[1:,3]<low[:-1]],idx,-1))
    hours=pd.to_datetime(expected,unit='s',utc=True).tz_convert('America/New_York').hour.to_numpy();out=[]
    for i in range(25,n):
        pub=float(expected[i]+60)
        if pub>end-1800:break
        if not prefix[i] or expected[i]-expected[i-25]!=1500:continue
        for side,sign,rec,old,last in [('H',1,high[i],high[i-5],lastH[i]),('L',-1,low[i],low[i-5],lastL[i])]:
            age=pub-expected[last]-60;progress=sign*(rec-old);move=sign*(a[i-5,4]-a[i-25,4])
            if last<i-4 or age<120 or age>240 or move<scale/10 or progress<0 or progress>scale/50 or abs(a[i,4]-rec)>10+1e-8:continue
            nv=[norms.get(str(int(h))) for h in hours[i-4:i+1]];ratio=float(np.sum(a[i-4:i+1,5])/sum(nv)) if all(v is not None and np.isfinite(v) and v>0 for v in nv) else None
            out.append(dict(side=side,emitted_at=pub,center=float(a[i,4]),volume_ratio5=ratio))
    return out


def main():
    run.verify();days,norm,ref=run.read_inputs();ledger=json.loads((run.PRIVATE/'signals2026.json').read_text());recorded=json.loads((run.PRIVATE/'candidates2026.json').read_text());byday={d['day']:d for d in days}
    df=pd.read_parquet(run.minute26.CACHE);df['t']=core.epoch_seconds(df.timestamp);df['av']=core.epoch_seconds(df.available_at);groups={cid:z.set_index('t') for cid,z in df.groupby('instrument_id')}
    cal=pd.read_csv(run.minute_history.old.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);calendar={d:z for d,z in cal.groupby('session')};count=0;independent_days={}
    for d in days:
        z=calendar[d['day']];expected=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);b=groups[d['contract']].reindex(expected);a=np.column_stack([expected,b[['open','high','low','close','volume','av']].to_numpy(float)]);n=norm[d['day']]
        cc=independent(a,expected,d['end'],n['D20'],n['hour_values']);old=[r['event'] for r in recorded if r['day']==d['day']];assert len(cc)==len(old),(d['day'],len(cc),len(old))
        for c,r in zip(cc,old):
            for k in c:
                if c[k] is None:assert r[k] is None
                elif isinstance(c[k],str):assert c[k]==r[k]
                else:assert abs(c[k]-r[k])<1e-9
        count+=len(cc);independent_days[d['day']]=cc
    for r in ledger:
        d=byday[r['day']];expected_signals={}
        for c in independent_days[r['day']]:
            if r['method']=='V' and (c['volume_ratio5'] is None or c['volume_ratio5']<3):continue
            expected_signals.setdefault(c['side'],c)
        assert len(r['signals'])==len(expected_signals)<=2 and len({s['side'] for s in r['signals']})==len(r['signals'])
        for s in r['signals']:
            c=expected_signals[s['side']];assert s['emitted_at']==c['emitted_at'] and s['center']==c['center']==s['current_close']
            assert s['payload_sha256']==hashlib.sha256(json.dumps(s['payload'],sort_keys=True).encode()).hexdigest()
            assert s['halfwidths']==run.widths(norm[d['day']]['D20'],ref)
            for mode,half in s['halfwidths'].items():
                j=0 if s['side']=='H' else 1;hit=bool(d['target_known'] and abs(s['center']-d['target'][j])<=half+1e-8)
                strict=bool(hit and d['first1m'] is not None and d['first1m'][j]>s['emitted_at'])
                assert s['scores'][mode]['hit']==hit and s['scores'][mode]['strict_hit']==strict
    old=json.loads((run.OUT/'evaluation.json').read_text());again=run.summarize(ledger,days);assert old['results']==again['results'] and old['precision_delta_week_bootstrap']==again['precision_delta_week_bootstrap'] and old['gate_passed']==again['gate_passed']
    core.save(run.OUT/'independent_audit.json',dict(status='PASS_independent_source_candidate_enumeration_first_signals_prices_and_captures',days=155,candidates=count,signal_rows=sum(len(r['signals']) for r in ledger),current_price_centers_verified=True,full_candidate_enumeration_independent=True,summary_bootstrap_code_shared=True,minute_certification_reused_I05=True,availability='bar_end_assumed_not_receipt',supplier_not_independently_certified=True,gate_passed=False))
    print('S01 audit PASS',155,count,sum(len(r['signals']) for r in ledger),flush=True)


if __name__=='__main__':main()
