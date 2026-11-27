"""Independent first-trigger, source, normalizer and score audit. No fit."""
from bisect import bisect_right
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i01 as run
from . import nq_n01 as core


def main():
    run.verify();cc={c['day']:c for c in run.cases() if c['clock']=='00:00' and c['day']>='2025-01-01'}
    d=pd.read_parquet(run.base26.NEW);a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)])
    source={int(cid):a[a[:,1]==cid] for cid in np.unique(a[:,1])}
    cal=pd.read_csv(run.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    spans={day:[(float(r.s),float(r.e)) for r in z.itertuples()] for day,z in cal.groupby('session',sort=True)}
    defs={1:[],4:[]}
    for day,z in cal.groupby('session',sort=True):
        start=float(z.s.min())
        for h in [1,4]:
            for k in range(24//h):
                left=start+k*h*3600;right=left+h*3600
                parts=[np.arange(max(left,s),min(right,e),300) for s,e in spans[day] if max(left,s)<min(right,e)]
                if parts:defs[h].append(dict(bucket=f'{day}/{h}/{k}',right=right,times=np.concatenate(parts),verified=bool(z.verified.all())))
    ends={h:[r['right'] for r in defs[h]] for h in [1,4]}
    normals={r['day']:r for r in json.loads((run.PRIVATE/'normalizers.json').read_text())}
    archives={r['day']:r for r in json.loads((run.PRIVATE/'events.json').read_text())}
    rows=json.loads((run.PRIVATE/'signals.json').read_text());rowmap={(r['day'],r['method']):r for r in rows}
    assert len(archives)==155 and len(rowmap)==len(rows)==465
    history=[];events_checked=0;signals_checked=0
    for day,c in cc.items():
        start=min(s for s,e in spans[day]);end=max(e for s,e in spans[day]);cid=c['contract'];raw=source.get(cid,np.empty((0,8)))
        expected=np.concatenate([np.arange(s,e,300) for s,e in spans[day]])
        b=raw[np.isin(raw[:,0],expected)];lookup={float(r[0]):r for r in b}
        if day.startswith('2026'):
            n=normals[day];past=history[-20:]
            assert n['source_days']==[r['day'] for r in past] and all(r['end']<start for r in past)
            for h in range(24):
                values=[r['volumes'][h] for r in past if h in r['volumes']]
                val=float(np.median(values)) if len(values)>=10 and np.median(values)>0 else None
                assert n['counts'][str(h)]==len(values) and n['values'][str(h)]==val
            events=archives[day]['events']
            for e in events:
                t=e['sweep_start'];z=lookup[t];prev=lookup[t-300];side=e['side'];h=e['horizon'];j=3 if side=='H' else 4
                assert t>=start+300 and z[7]<=t+300 and prev[7]<=t
                ref=defs[h][bisect_right(ends[h],t)-1];assert ref['bucket']==e['reference_bucket'] and ref['right']==e['reference_available_at']<=t and ref['verified']
                refbars=raw[np.isin(raw[:,0],ref['times'])];refbars=refbars[np.argsort(refbars[:,0],kind='stable')]
                assert np.array_equal(refbars[:,0],ref['times']) and np.all(refbars[:,7]<=ref['right'])
                level=float(refbars[:,3].max() if side=='H' else refbars[:,4].min())
                assert level==e['reference'] and z[j]==e['wick']
                assert (prev[5]<=level and z[3]>=level+.25) if side=='H' else (prev[5]>=level and z[4]<=level-.25)
                hour=pd.Timestamp(t,unit='s',tz='UTC').tz_convert('America/New_York').hour;den=n['values'][str(hour)]
                assert e['sweep_volume']==z[6] and e['normalizer']==den
                assert e['effort_ratio']==(None if den is None else z[6]/den)
                assert abs(e['body_fraction']-abs(z[5]-z[2])/(z[3]-z[4]))<1e-12
                if e['status']=='confirmed':
                    confirmed=None
                    for tt in [t,t+300,t+600]:
                        current=lookup.get(tt)
                        if current is None or not np.isfinite(current).all() or current[7]>tt+300:break
                        reclaim=current[5]<level if side=='H' else current[5]>level
                        if reclaim:confirmed=tt+300;break
                    assert confirmed==e['available_at']
                events_checked+=1
            for method in run.METHODS:
                row=rowmap[(day,method)];ss=row['signals'];assert len(ss)<=2
                basis='effort_rejection' if method=='matched_running_extreme' else method
                for side in ['H','L']:
                    eligible=[e for e in events if e['side']==side and e['status']=='confirmed' and e['available_at']<=end-3600 and
                              (basis=='first_rejection' or (e['effort_ratio'] is not None and e['effort_ratio']>=1.5 and e['body_fraction']<=.25))]
                    if not eligible:assert side not in ss;continue
                    chosen=min(eligible,key=lambda e:(e['available_at'],e['horizon']));s=ss[side]
                    assert s['event']==chosen and s['emitted_at']==chosen['available_at'] and s['minutes_until_close']>=60
                    at=s['emitted_at'];bar=lookup[at-300];assert s['current_close']==bar[5]
                    prefix=b[(b[:,7]<=at)&np.isfinite(b).all(axis=1)&(b[:,7]==b[:,0]+300)&(b[:,6]>=0)]
                    center=chosen['wick'] if method!='matched_running_extreme' else float(prefix[:,3].max() if side=='H' else prefix[:,4].min())
                    assert s['center']==center and center*4==round(center*4)
                    j=0 if side=='H' else 1;err=None if not c['target_known'] else center-c['target'][j]
                    hit=bool(c['target_known'] and abs(err)<=20+1e-8)
                    assert s['hit']==hit and s['error']==err
                    assert s['strict_hit']==bool(hit and c['first'][j]>at)
                    assert s['distance_current_to_center']==abs(center-bar[5])
                    signals_checked+=1
        if c['target_known']:
            valid=b[np.isfinite(b).all(axis=1)&(b[:,6]>=0)&(b[:,7]<=end)]
            hours=pd.to_datetime(valid[:,0],unit='s',utc=True).tz_convert('America/New_York').hour.to_numpy()
            history.append(dict(day=day,end=end,volumes={int(h):float(np.median(valid[hours==h,6])) for h in np.unique(hours)}))
    evaluation=json.loads((run.OUT/'evaluation.json').read_text())
    for m,v in evaluation['results'].items():
        rr=[r for r in rows if r['method']==m];assert v['signals']==sum(len(r['signals']) for r in rr)
        for key,count in v['captures'].items():
            def own(r):
                hits=[bool(r['signals'].get(s,{}).get('strict_hit' if key.startswith('strict') else 'hit',False)) for s in ['H','L']]
                return all(hits) if key.endswith('joint') else any(hits) if key.endswith('union') else hits[0 if key.endswith('H') else 1]
            assert count==sum(own(r) for r in rr)
    core.save(run.OUT/'independent_audit.json',dict(status='PASS_recorded_events_and_all_first_triggers_local_source_not_supplier_certification',sessions=155,events_checked=events_checked,signals_checked=signals_checked,
        all_source_normalizers_reconstructed=True,all_first_trigger_choices_and_scores_verified=True,cap_two_total_one_per_side_verified=True,end_buffer60_verified=True,
        limit='validates recorded attempts and first choices among them, not independent completeness of event generation',audit_sha256=core.digest(Path(__file__))))
    print('I01 audit PASS',events_checked,signals_checked)


if __name__=='__main__':main()
