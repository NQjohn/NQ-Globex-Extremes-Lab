"""Separate already-formed extremes and compatible pre/post price contacts."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n05 as model

def contact(b,level,epsilon):
    return bool(len(b) and np.any((b[:,2]<=level+epsilon+1e-8)&(b[:,1]>=level-epsilon-1e-8)))

def main():
    assert (model.OUT/'evaluation.json').exists(),'Do not aggregate2024 before frozen selection/evaluation'
    d=pd.read_parquet(core.DATA,columns=['timestamp','instrument_id','high','low','available_at']);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.high,d.low,d.instrument_id,core.epoch_seconds(d.available_at)])
    days=core.daykeys(a[:,0]);cuts=np.r_[0,np.flatnonzero(days[1:]!=days[:-1])+1,len(a)]
    # Parquet is timestamp/contract sorted; no dependence on labels or selected variant.
    assert np.all(a[1:,0]>=a[:-1,0]);groups={days[i]:a[i:j] for i,j in zip(cuts[:-1],cuts[1:])}
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);bounds=cal.groupby('session').agg(s=('s','min'),e=('e','max')).to_dict('index')
    rows=json.loads((model.PRIVATE/'evaluation_private.json').read_text());details=[];results={}
    for r in rows:
        pub=core.epoch_seconds([r['publication_utc']])[0];bb=groups.get(r['day'],a[:0]);span=bounds[r['day']]
        b=bb[(bb[:,3]==r['contract'])&(bb[:,0]>=span['s'])&(bb[:,0]<span['e'])]
        pre=b[b[:,4]<=pub];boundary=b[b[:,0]==pub];post=b[b[:,0]>pub]
        formed=[False,False];at_boundary=[False,False]
        if r['target_known']:
            target=[b[:,1].max(),b[:,2].min()]
            for i,col in enumerate([1,2]):
                first=float(b[np.flatnonzero(b[:,col]==target[i])[0],0]);formed[i]=bool(first<pub);at_boundary[i]=bool(first==pub)
        for i,side in enumerate(['H','L']):
            level=None if r['levels'] is None else r['levels'][i]
            z=dict(day=r['day'],clock=r['clock'],method=r['method'],side=side,target_known=r['target_known'],forecast=r['forecast'],
                full_price_capture=bool(r['forecast'] and r['hit'][i]),final_extreme_already_formed=formed[i],final_extreme_boundary=at_boundary[i])
            for name,epsilon in [('level',0),('zone',20)]:
                p=False if level is None else contact(pre,level,epsilon);q=False if level is None else contact(post,level,epsilon);edge=False if level is None else contact(boundary,level,epsilon)
                if name=='level':assert q==r['level_touch'][i]
                else:assert q==r['zone_touch'][i]
                z[name]=dict(pre_observed=p,post_observed=q,boundary_compatible=edge,
                    pre_and_post=p and q,pre_without_post=p and not q,
                    pre_without_any_later_compatible_certified=bool(r['target_known'] and p and not q and not edge),
                    pre_only_boundary_ambiguous=p and not q and edge)
            details.append(z)
    for clock in ['18:00','00:00']:
        for method in model.METHODS:
            rr=[r for r in rows if r['clock']==clock and r['method']==method];dd=[r for r in details if r['clock']==clock and r['method']==method]
            side_results={}
            for side in ['H','L']:
                ss=[r for r in dd if r['side']==side];observed={}
                for kind in ['level','zone']:
                    observed[kind]={k:sum(r[kind][k] for r in ss) for k in ['pre_observed','post_observed','boundary_compatible','pre_and_post','pre_without_post','pre_without_any_later_compatible_certified','pre_only_boundary_ambiguous']}
                side_results[side]=dict(**observed,full_captures_with_final_extreme_already_formed=sum(r['full_price_capture'] and r['final_extreme_already_formed'] for r in ss))
            byday={(r['day'],r['side']):r for r in dd};past_joint=boundary_joint=0
            for r in rr:
                if not r['joint']:continue
                hh=byday[(r['day'],'H')];ll=byday[(r['day'],'L')]
                if hh['final_extreme_already_formed'] or ll['final_extreme_already_formed']:past_joint+=1
                elif hh['final_extreme_boundary'] or ll['final_extreme_boundary']:boundary_joint+=1
            assert sum(r['joint'] for r in rr)==sum(r['strict_joint'] for r in rr)+past_joint+boundary_joint
            results[clock+'/'+method]=dict(sessions=len(rr),price_joint=sum(r['joint'] for r in rr),strict_joint=sum(r['strict_joint'] for r in rr),
                joint_with_at_least_one_past_extreme=past_joint,joint_boundary_without_past_extreme=boundary_joint,sides=side_results)
    core.save(model.PRIVATE/'timing_details.json',details)
    core.save(model.OUT/'timing_audit.json',dict(status='retrospective_utility_diagnostic_not_model_selection',results=results,
        contacts='OHLC compatible, post excludes boundary5m; certified no-later-compatible also excludes any boundary compatibility and requires known complete target',
        serialization_incident='Initial audit private JSON serialization rejected numpy bool; partial file preserved locally, built-in bool conversion only; no model, selection or score changed',
        source_sha256=core.digest(Path(__file__)),result_sha256=core.digest(model.OUT/'evaluation.json'),designated_holdout_rows_read=0))
    print(json.dumps(results,indent=2))

if __name__=='__main__':main()
