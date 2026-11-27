"""Independent vectorized candidate/first-signal audit on all18source days."""
import hashlib,json
import numpy as np
import pandas as pd
from . import run

def main():
    run.verify();frames={}
    for name,p in [('NQ',run.source.NQ),('ES',run.source.ES)]:
        d=pd.read_csv(p,usecols=['time','open','high','low','close','Volume']);d['t']=pd.DatetimeIndex(pd.to_datetime(d.time,utc=True)).as_unit('ns').asi8/1e9;frames[name]=d.set_index('t')
    rows=json.loads((run.PRIVATE/'signals.json').read_text());recorded=json.loads((run.PRIVATE/'opportunities.json').read_text());by={(r['day'],r['method']):r for r in rows};total=0;checked=0
    for date in pd.bdate_range('2026-11-02','2026-11-25'):
        stamp=pd.Timestamp(date.date(),tz='America/New_York');start=(stamp-pd.Timedelta(days=1)+pd.Timedelta(hours=18)).timestamp();end=(stamp+pd.Timedelta(hours=17)).timestamp();tt=np.arange(start,end,60);n=frames['NQ'].reindex(tt)[['open','high','low','close','Volume']].to_numpy(float);e=frames['ES'].reindex(tt)[['open','high','low','close','Volume']].to_numpy(float);assert np.isfinite(n).all() and np.isfinite(e).all()
        nh=np.r_[-np.inf,np.maximum.accumulate(n[:,1])[:-1]];nl=np.r_[np.inf,np.minimum.accumulate(n[:,2])[:-1]];eh=np.r_[-np.inf,np.maximum.accumulate(e[:,1])[:-1]];el=np.r_[np.inf,np.minimum.accumulate(e[:,2])[:-1]]
        pub=tt+60;local=pd.to_datetime(pub,unit='s',utc=True).tz_convert('America/New_York');minute=local.hour*60+local.minute;window=(minute>=600)&(minute<=720)&(pub<=end-1800)&(np.arange(len(tt))>0)
        H=window&(n[:,1]>=nh+.25)&(n[:,3]<n[:,0])&(n[:,1]-n[:,3]<=10);L=window&(n[:,2]<=nl-.25)&(n[:,3]>n[:,0])&(n[:,3]-n[:,2]<=10)
        cc=[]
        for i in np.flatnonzero(H|L):
            for side,mask,div in [('H',H,e[i,1]<=eh[i]-.25),('L',L,e[i,2]>=el[i]+.25)]:
                if mask[i]:cc.append(dict(side=side,emitted_at=float(pub[i]),center=float(n[i,3]),divergence=bool(div)))
        old=[r for r in recorded if r['day']==str(date.date())];assert len(cc)==len(old)
        for c,o in zip(cc,old):
            for k in c:assert c[k]==o['event'][k]
        total+=len(cc);target=[float(n[:,1].max()),float(n[:,2].min())];first=[float(tt[np.flatnonzero(n[:,1]==target[0])[0]]),float(tt[np.flatnonzero(n[:,2]==target[1])[0]])]
        for method in ['B','D']:
            chosen={}
            for c in cc:
                if method=='B' or c['divergence']:chosen.setdefault(c['side'],c)
            signals=by[(str(date.date()),method)]['signals'];assert len(signals)==len(chosen)<=2
            for s in signals:
                c=chosen[s['side']];assert s['center']==c['center']==s['current_close'] and s['emitted_at']==c['emitted_at'];assert s['payload_sha256']==hashlib.sha256(json.dumps(s['payload'],sort_keys=True).encode()).hexdigest();j=0 if s['side']=='H' else 1
                for name,half in [('point',10),('zone',20)]:
                    hit=bool(abs(c['center']-target[j])<=half+1e-8);strict=hit and first[j]>c['emitted_at'];assert s[name]['hit']==hit and s[name]['strict_hit']==strict
                checked+=1
    evaluation=json.loads((run.OUT/'evaluation.json').read_text());again=run.summarize(rows);assert evaluation['results']==again['results'] and evaluation['gate_passed']==again['gate_passed']
    run.save(run.OUT/'independent_audit.json',dict(status='PASS_independent_vectorized_source_candidates_first_signals_and_price_captures',days=18,candidates=total,signals=checked,source_NQ_ES_grids_complete=18,shared_summary_code=True,received_at_not_certified=True,no_fit=True,gate_passed=False));print('Cross-asset audit PASS',18,total,checked,flush=True)

if __name__=='__main__':main()
