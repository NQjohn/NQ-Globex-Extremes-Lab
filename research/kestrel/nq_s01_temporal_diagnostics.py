"""Supplementary clock/candidate counts; never changes an emission or gate."""
import json
import numpy as np
from . import nq_s01 as run
from . import nq_n01 as core


def main():
    days,_,_=run.read_inputs();byday={d['day']:d for d in days};ledger=json.loads((run.PRIVATE/'signals2026.json').read_text());candidates=json.loads((run.PRIVATE/'candidates2026.json').read_text());out={}
    for method in ['G','V']:
        rr=[r for r in ledger if r['method']==method];modes={}
        for mode in ['point_fixed','zone_fixed','point_scaled','zone_scaled']:
            hits1=dict(anticipation=0,near_formation=0,late_confirmation=0,uncertified=0);sH=sL=sJ=sU=0;lead=[];delay=[]
            for r in rr:
                d=byday[r['day']];strict={}
                for s in r['signals']:
                    j=0 if s['side']=='H' else 1;correct=s['scores'][mode]['hit'];strict[s['side']]=bool(correct and d['target_known'] and d['first'][j]>s['emitted_at'])
                    if correct:
                        hits1[s['scores'][mode]['timing']]+=1
                        if d['first1m'] is not None:
                            dt=(d['first1m'][j]-s['emitted_at'])/60
                            (lead if dt>0 else delay).append(abs(dt))
                h=strict.get('H',False);l=strict.get('L',False);sH+=h;sL+=l;sJ+=h and l;sU+=h or l
            stat=lambda x:dict(n=len(x),median=float(np.median(x)) if x else None)
            modes[mode]=dict(strict5m=dict(H=sH,L=sL,joint=sJ,union=sU,n_sessions=155),correct_signal_timing1m=hits1,correct_future_lead_minutes=stat(lead),correct_nonfuture_delay_minutes=stat(delay))
        out[method]=modes
    opportunities={}
    for name,cc in [('geometry_all',candidates),('geometry_volume3_all',[c for c in candidates if c['event']['volume_ratio5'] is not None and c['event']['volume_ratio5']>=3])]:
        opportunities[name]=dict(candidates=len(cc),point_correct=sum(c['point_outcome']['hit'] for c in cc),strict_point_correct=sum(c['point_outcome']['strict_hit'] for c in cc),not_a_budgeted_policy=True)
    core.save(run.OUT/'temporal_and_candidate_diagnostics.json',dict(status='descriptive_only_no_decision_or_gate_change',policies=out,candidate_opportunities=opportunities,first5m_is_coarser_not_improved_or_worse_forecasting=True))
    print(json.dumps(dict(policies=out,candidates=opportunities)),flush=True)


if __name__=='__main__':main()
