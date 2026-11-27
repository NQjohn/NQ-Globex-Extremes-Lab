"""Independent source predicate/reclaim audit and all-ledger recomputation."""
import json
from pathlib import Path
from bisect import bisect_right
from collections import defaultdict
import numpy as np
import pandas as pd
from . import nq_c03 as model

def main():
    model.verify();core=model.core;cases={c['day']:c for c in model.cases() if c['clock']=='00:00'};events=json.loads((model.PRIVATE/'events.json').read_text());windows=json.loads((model.PRIVATE/'extreme_windows.json').read_text());opps=pd.read_parquet(model.PRIVATE/'opportunities.parquet');cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    d=pd.read_parquet(core.DATA);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC');a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)]);a=a[np.lexsort((a[:,1],a[:,0]))];bycid={int(cid):a[a[:,1]==cid] for cid in np.unique(a[:,1])};active={};buckets={};ends={1:[],4:[]};names={1:[],4:[]}
    for day,z in cal.groupby('session',sort=True):
        spans=[(float(r.s),float(r.e)) for r in z.itertuples()];start=min(s for s,e in spans);active[day]=set(np.concatenate([np.arange(s,e,300) for s,e in spans]).tolist())
        for h in [1,4]:
            for k in range(24//h):
                left=start+k*h*3600;right=left+h*3600;expected=np.concatenate([np.arange(max(left,s),min(right,e),300) for s,e in spans if max(left,s)<min(right,e)]) if any(max(left,s)<min(right,e) for s,e in spans) else np.array([])
                if len(expected):name=f'{day}/{h}/{k}';buckets[name]=(right,expected,bool(z.verified.all()));ends[h].append(right);names[h].append(name)
    def raw(cid,t,day):
        if t not in active[day] or cid not in bycid:return None
        z=bycid[cid];i=int(np.searchsorted(z[:,0],t))
        if i==len(z) or z[i,0]!=t:return None
        r=z[i]
        return r if np.isfinite(r).all() and r[7]<=t+300 and r[3]>=max(r[2],r[5]) and r[4]<=min(r[2],r[5]) else None
    reference_cache={};confirmed=defaultdict(dict)
    for e in events:
        c=cases[e['day']];cid=int(c['contract']);start=e['sweep_start'];h=e['horizon'];side=e['side'];bar=raw(cid,start,e['day']);previous=raw(cid,start-300,e['day']);assert bar is not None and previous is not None
        assert e['reference_bucket']==names[h][bisect_right(ends[h],start)-1];right,expected,verified=buckets[e['reference_bucket']];assert verified and right<=start and e['reference_available_at']==right and np.all(expected<start)
        key=(cid,e['reference_bucket'])
        if key not in reference_cache:
            z=bycid[cid];idx=np.searchsorted(z[:,0],expected);assert np.all(idx<len(z));r=z[idx];np.testing.assert_array_equal(r[:,0],expected);assert np.all(r[:,7]<=right);reference_cache[key]=(float(r[:,3].max()),float(r[:,4].min()))
        high,low=reference_cache[key];level=low if side=='L' else high;wick=float(bar[4] if side=='L' else bar[3]);assert e['reference']==level and e['wick']==wick
        assert (previous[5]>=level and wick<=level-.25) if side=='L' else (previous[5]<=level and wick>=level+.25)
        opening=raw(cid,c['pub'],e['day']);known_open=opening is not None and c['pub']+300<=start
        b=-1 if not known_open else int(wick<=opening[2]-.25 if side=='L' else wick>=opening[2]+.25);assert b==e['B_sweep']
        observed=[];resolved=None;incomplete=False
        for j in range(3):
            r=raw(cid,start+300*j,e['day'])
            if r is None:incomplete=True;break
            observed.append(float(r[4] if side=='L' else r[3]));inside=r[5]>level if side=='L' else r[5]<level
            if inside:resolved=start+300*(j+1);break
        if resolved is not None:
            assert e['status']=='confirmed' and e['available_at']==resolved and e['confirmation_close']==raw(cid,resolved-300,e['day'])[5]
            confirmed[(e['day'],side,resolved)][h]=e
        elif incomplete:assert e['status']=='censored' and e['available_at'] is None
        else:assert e['status']=='expired' and e['resolved_at']==start+900 and e['available_at'] is None
        running=min(observed) if side=='L' else max(observed);assert running==e['running_extreme']
    event_ids={(r['day'],r['id']):r for r in events};rowchecks=0;groups={}
    for (day,side),z in opps.groupby(['day','side'],observed=True,sort=True):
        z=z.sort_values('t');groups[(str(day),str(side))]=z;c=cases[str(day)];j=0 if side=='H' else 1
        known=c['target_known'];target_end=float(c['first'][j]+300) if known else None
        expected_labels=np.full(len(z),-1) if not known else (abs(z.t.to_numpy()-target_end)<=1800).astype(int);np.testing.assert_array_equal(z.near_extreme,expected_labels)
        astates={};cstates={}
        for h in [1,4]:
            eligible=(z.bar_observed&z.contiguous&z[f'reference{h}_known']).astype(int).to_numpy();observable=np.convolve(eligible,np.ones(3,dtype=int),'full')[:len(z)]==3;aa=np.where(observable,0,-1);co=np.where(observable,0,-1)
            for index,t in enumerate(z.t):
                e=confirmed.get((str(day),str(side),t),{}).get(h)
                if e is not None:aa[index]=1;co[index]=e['B_sweep']
            np.testing.assert_array_equal(z[f'A{h}'],aa);np.testing.assert_array_equal(z[f'C{h}'],co);astates[h]=aa;cstates[h]=co
        combine=np.where((cstates[1]==1)|(cstates[4]==1),1,np.where((cstates[1]<0)|(cstates[4]<0),-1,0));np.testing.assert_array_equal(z.C,combine)
        for r in z[z.C==1].itertuples():
            candidates=[e for e in confirmed[(str(day),str(side),r.t)].values() if e['B_sweep']==1];selected=min(candidates,key=lambda e:e['horizon']);assert r.event_id==selected['id']
        rowchecks+=len(z)
    casechecks=0
    for r in windows:
        if not r['target_known']:assert r['status'] is None;continue
        z=groups[(r['day'],r['side'])];part=z[(z.t>=r['anchor']-1800)&(z.t<=r['anchor']+1800)];truncated=r['status']['truncated'];value=1 if np.any(part.C==1) else -1 if truncated or not len(part) or np.any(part.C==-1) else 0;assert r['status']['C']==value
        if value==1:
            first=part[part.C==1].iloc[0];assert first.event_id==r['status']['first_event_id'];e=event_ids[(r['day'],int(first.event_id))];j=0 if r['side']=='H' else 1
            for name,field in [('sweep_wick','wick'),('confirmation_close','confirmation_close'),('reference','reference')]:assert abs(r['price_errors'][name]-(e[field]-cases[r['day']]['target'][j]))<1e-8
        casechecks+=1
    evidence=dict(status='implementation_and_source_arithmetic_audit_not_supplier_certification',events_independently_checked=len(events),source_reference_buckets=len(reference_cache),all_opportunity_labels_and_C_states_checked=rowchecks,known_extreme_windows_checked=casechecks,qualifying_H1_H4_priority_verified=True,frozen_run_sha256=core.digest(model.OUT/'run.json'),source_sha256=core.digest(core.DATA),audit_sha256=core.digest(Path(__file__)),no_STDV_or_N18_fit=True,no2025plus_source=True)
    core.save(model.OUT/'independent_audit.json',evidence);print(json.dumps(evidence,indent=2),flush=True)

if __name__=='__main__':main()
