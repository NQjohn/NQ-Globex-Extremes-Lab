"""Separate vectorized support count; shares source labels, not catalogue/count code."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i02 as run
from . import nq_n01 as core


def main():
    out=core.ROOT/'research/kestrel/nq_i03_support_2026_r1';frozen=json.loads((out/'freeze.json').read_text());assert frozen['script_sha256']==core.digest(core.ROOT/'research/kestrel/nq_i03_support.py')
    result=json.loads((out/'results.json').read_text());days=json.loads((run.PRIVATE/'events2026.json').read_text())
    df=pd.read_parquet(run.source.base26.NEW);df['epoch']=core.epoch_seconds(df.timestamp);df['av']=core.epoch_seconds(df.available_at)
    cal=pd.read_csv(run.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    counters={name:{key:{k:0 for k in value['counts']} for key,value in rr.items()} for name,rr in result['results'].items()};total={name:0 for name in counters};near_total={name:0 for name in counters}
    for day in days:
        z=cal[cal.session==day['day']];expected=np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()]);expected=expected[expected+300<=day['end']-3600]
        b=df[(df.instrument_id==day['contract'])&df.epoch.isin(expected)].set_index('epoch').reindex(expected)
        assert not b.index.duplicated().any()
        values=b[['open','high','low','close','volume','av']].to_numpy();valid=np.isfinite(values).all(axis=1)&(values[:,5]==expected+300)&(values[:,4]>=0)&(values[:,1]>=np.maximum(values[:,0],values[:,3]))&(values[:,2]<=np.minimum(values[:,0],values[:,3]))&(values[:,1]>=values[:,2])
        usable=np.cumprod(valid.astype(int)).astype(bool);v=values[usable];times=expected[usable]+300
        if len(v):
            centers=np.column_stack([np.maximum.accumulate(v[:,1]),np.minimum.accumulate(v[:,2])]);records=np.vstack([np.ones(2,bool),np.column_stack([np.diff(centers[:,0])>0,np.diff(centers[:,1])<0])]);proximity=abs(centers-v[:,3,None])<=20+1e-8
        else:centers=np.empty((0,2));records=np.empty((0,2),bool);proximity=np.empty((0,2),bool)
        for name,mask in [('records',records),('all_closes',np.ones(centers.shape,bool))]:
            total[name]+=int(mask.sum());near_total[name]+=int((mask&proximity).sum())
            for key in counters[name]:
                active=mask&proximity if key=='with_current_distance20' else mask
                hit=active&(abs(centers-np.asarray(day['target']))<=20+1e-8) if day['target_known'] else np.zeros(centers.shape,bool)
                for prefix in ['', 'strict_', 'past_', 'boundary_']:
                    subset=hit.copy()
                    if day['target_known'] and prefix:
                        first=np.asarray(day['first']);subset&=(first>times[:,None] if prefix=='strict_' else first<times[:,None] if prefix=='past_' else first==times[:,None])
                    flags=subset.any(axis=0)
                    for j,side in enumerate(['H','L']):counters[name][key][prefix+side]+=int(flags[j])
                    if prefix!='boundary_':counters[name][key][prefix+'joint']+=int(flags.all());counters[name][key][prefix+'union']+=int(flags.any())
    for name in counters:
        for key,counts in counters[name].items():
            actual=result['results'][name][key];assert counts==actual['counts'],(name,key,counts,actual['counts']);assert total[name]==actual['total_candidates'];assert near_total[name]==actual['candidates_within_current20']
    audit=dict(status='PASS_vectorized_source_count_not_supplier_or_independent_target_audit',days=len(days),all_capture_counts_reconstructed=True,total_candidates=total,near_candidates=near_total,results_sha256=core.digest(out/'results.json'),audit_sha256=core.digest(Path(__file__)),limitation='same Q01 target/first labels and raw supplier source; no executable forecast or independent supplier certification')
    core.save(out/'independent_count_audit.json',audit);print(audit,flush=True)


if __name__=='__main__':main()
