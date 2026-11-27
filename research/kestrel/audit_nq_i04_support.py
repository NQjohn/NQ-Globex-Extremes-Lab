"""Independent vectorized count versus iterative minute catalogue and oracle summary."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i02 as run
from . import nq_i04_build as build
from . import nq_n01 as core


def main():
    result=json.loads((build.OUT/'results.json').read_text());frozen=json.loads((build.OUT/'diagnostic_freeze.json').read_text())
    assert core.digest(core.ROOT/'research/kestrel/nq_i04_support.py')==frozen['script_sha256']
    days=json.loads((run.PRIVATE/'events2026.json').read_text());df=pd.read_parquet(build.CACHE);df['t']=core.epoch_seconds(df.timestamp);df['av']=core.epoch_seconds(df.available_at)
    cal=pd.read_csv(run.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    clocks=['results5m_clock','results1m_clock_certified_subset_all155_denominator'];counts={clock:{name:{reading:{key:0 for key in rr['counts']} for reading,rr in values.items()} for name,values in result[clock].items()} for clock in clocks};total=dict(records=0,all_closes=0);near_total=dict(records=0,all_closes=0);certified=0;broken=0
    for day in days:
        z=cal[cal.session==day['day']];expected=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);b=df[(df.instrument_id==day['contract'])&df.t.isin(expected)].set_index('t').reindex(expected)
        assert not b.index.duplicated().any();v=b[['open','high','low','close','volume','av']].to_numpy();valid=np.isfinite(v).all(axis=1)&(v[:,5]==expected+60)&(v[:,4]>=0)&(v[:,1]>=np.maximum(v[:,0],v[:,3]))&(v[:,2]<=np.minimum(v[:,0],v[:,3]))&(v[:,1]>=v[:,2]);cut=expected+60<=day['end']-3600
        broken+=int((~valid[cut]).any());first1=None
        if day['target_known'] and valid.all():
            t=[v[:,1].max(),v[:,2].min()];f=[expected[np.flatnonzero(v[:,1]==t[0])[0]],expected[np.flatnonzero(v[:,2]==t[1])[0]]]
            if np.array_equal(t,day['target']) and np.array_equal(np.floor(np.asarray(f)/300)*300,day['first']):first1=np.asarray(f);certified+=1
        usable=np.cumprod(valid.astype(int)).astype(bool)&cut;vv=v[usable];times=expected[usable]+60
        centers=np.column_stack([np.maximum.accumulate(vv[:,1]),np.minimum.accumulate(vv[:,2])]) if len(vv) else np.empty((0,2))
        records=np.vstack([np.ones(2,bool),np.column_stack([np.diff(centers[:,0])>0,np.diff(centers[:,1])<0])]) if len(vv) else np.empty((0,2),bool);near=abs(centers-vv[:,3,None])<=20+1e-8
        for name,mask in [('records',records),('all_closes',np.ones(centers.shape,bool))]:
            total[name]+=int(mask.sum());near_total[name]+=int((mask&near).sum())
            for clock in clocks:
                label_ok=day['target_known'] if clock==clocks[0] else first1 is not None;first=np.asarray(day['first']) if clock==clocks[0] and label_ok else first1
                for reading in counts[clock][name]:
                    active=mask&near if reading=='with_current_distance20' else mask
                    hit=active&(abs(centers-np.asarray(day['target']))<=20+1e-8) if label_ok else np.zeros(centers.shape,bool)
                    for prefix in ['', 'strict_', 'past_', 'boundary_']:
                        m=hit.copy()
                        if label_ok and prefix:m&=(first>times[:,None] if prefix=='strict_' else first<times[:,None] if prefix=='past_' else first==times[:,None])
                        flags=m.any(axis=0)
                        for j,side in enumerate(['H','L']):counts[clock][name][reading][prefix+side]+=int(flags[j])
                        if prefix!='boundary_':counts[clock][name][reading][prefix+'joint']+=int(flags.all());counts[clock][name][reading][prefix+'union']+=int(flags.any())
    assert certified==result['certified_minute_first_sessions'];assert broken==result['days_prefix_broken']
    for clock in clocks:
        for name in total:
            for reading in counts[clock][name]:
                r=result[clock][name][reading];assert r['counts']==counts[clock][name][reading],(clock,name,reading);assert r['total_candidates']==total[name];assert r['candidates_within_current20']==near_total[name]
    audit=dict(status='PASS_separate_vectorized_count_shared_raw_and5m_targets',days=len(days),certified_minute_first_sessions=certified,broken_prefix_days=broken,candidate_counts=total,near_candidate_counts=near_total,all_capture_counts_both_clocks_reconstructed=True,results_sha256=core.digest(build.OUT/'results.json'),script_sha256=core.digest(Path(__file__)),limitation='not supplier receipt certification; no learned policy and no proof a cap2 selector achieves oracle support')
    core.save(build.OUT/'independent_count_audit.json',audit);print(audit,flush=True)


if __name__=='__main__':main()
