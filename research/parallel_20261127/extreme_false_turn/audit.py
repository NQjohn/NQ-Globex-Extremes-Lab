"""Independent source checks on fixed-position queries; all causality/count checks."""
import json
import numpy as np
import pandas as pd
from . import run


def main():
    run.verify();candidates=json.loads((run.PRIVATE/'candidates.json').read_text());signals=json.loads((run.PRIVATE/'signals.json').read_text());meta=run.metadata();md={d['day']:d for d in meta}
    assert len(signals)==310 and all(not r['signals'] for r in signals)
    for c in candidates:
        assert len(c['donors'])>=40 and len(c['donors'])<=60 and len(set(c['donors']))==len(c['donors'])
        assert all(md[k]['end']<md[c['day']]['start'] and md[k]['target_known'] for k in c['donors'])
        assert c['score_T']<.8 and c['score_V']<.8
    sample=candidates[::137];needed={c['day'] for c in sample}|{k for c in sample for k in c['donors']}
    df=pd.concat([pd.read_parquet(run.HIST,filters=[('timestamp','>=',pd.Timestamp('2025-01-01',tz='UTC'))]),pd.read_parquet(run.CURRENT)],ignore_index=True);df['t']=run.epoch(df.timestamp);df['av']=run.epoch(df.available_at);groups={cid:z.set_index('t') for cid,z in df.groupby('instrument_id')}
    cal=pd.read_csv(run.CAL);cal['s']=run.epoch(cal.start);cal['e']=run.epoch(cal.end);calendar={d:z for d,z in cal.groupby('session')};arrays={}
    for key in needed:
        d=md[key];z=calendar[key];tt=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);b=groups[d['contract']].reindex(tt);a=np.column_stack([tt,b[['open','high','low','close','volume','av']].to_numpy(float)]);arrays[key]=(tt,a)
    checked=0
    for c in sample:
        d=md[c['day']];tt,a=arrays[c['day']];i=int(np.flatnonzero(tt+60==c['emitted_at'])[0]);assert np.isfinite(a[:i+1]).all() and np.all(a[:i+1,6]==tt[:i+1]+60)
        assert tt[i]-tt[i-60]==3600;scale=max(.25,float(np.sqrt(np.mean(np.diff(a[i-60:i+1,4])**2))))
        assert scale==c['sigma'] and a[i,4]==c['center'];j=0 if c['side']=='H' else 1;record=float(a[:i+1,2].max()) if j==0 else float(a[:i+1,3].min());assert abs(record-c['center'])<=10+1e-8
        values=[]
        for key in c['donors']:
            bt,b=arrays[key];k=len(bt)-c['remaining_minutes']-1;assert k>=60 and bt[k]-bt[k-60]==3600
            ds=max(.25,float(np.sqrt(np.mean(np.diff(b[k-60:k+1,4])**2))))
            up=max(0,float(b[k+1:,2].max())-float(b[k,4]));down=max(0,float(b[k,4])-float(b[k+1:,3].min()));values.append([up if j==0 else down,ds])
        v=np.asarray(values);raw=float(np.mean(v[:,0]<=10+1e-8));scaled=float(np.mean(v[:,0]/v[:,1]<=10/scale+1e-8));assert raw==c['score_T'] and scaled==c['score_V']
        if d['target_known']:
            error=c['center']-d['target'][j];assert c['outcome']['error_points']==error and c['outcome']['hit']==(abs(error)<=10+1e-8)
        checked+=1
    e=json.loads((run.OUT/'evaluation.json').read_text());known=[d for d in meta if d['day'].startswith('2026')];again=run.summarize(signals,candidates,known);assert again['policies']==e['policies'] and again['weighted_scores']==e['weighted_scores']
    run.save(run.OUT/'audit.json',dict(status='PASS_independent_sampled_source_scores_and_all_query_causality',all_queries=len(candidates),independent_source_queries=checked,sampling='every137th_record_in_chronological_side_order_not_outcome_selected',source_donor_score_reconstruction_independent=True,all_signal_policies_verified_zero=True,summary_code_shared=True,complete_candidate_generation_not_independently_reenumerated=True,supplier_receipt_not_certified=True,private_inputs_copied=False))
    print('Audit PASS',len(candidates),checked,flush=True)


if __name__=='__main__':main()
