"""Independent prefix reconstruction, chronological pools and selected replays."""
import hashlib
import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i02 as run
from . import nq_n01 as core


def main():
    run.verify();dev=json.loads((run.PRIVATE/'development_events.json').read_text());ev=json.loads((run.PRIVATE/'events2026.json').read_text());days=dev+ev
    d=pd.concat([pd.read_parquet(core.DATA),pd.read_parquet(run.source.base26.NEW)],ignore_index=True)
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)]);a=a[np.argsort(a[:,0],kind='stable')];del d
    bycid={int(cid):a[a[:,1]==cid] for cid in np.unique(a[:,1])}
    cal=pd.read_csv(run.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    spans={day:[(float(r.s),float(r.e)) for r in z.itertuples()] for day,z in cal.groupby('session',sort=True)}
    normalizers={r['day']:r for r in json.loads((run.PRIVATE/'source_normalizers.json').read_text())};history=[];ranges=[];refcache={};features_checked=0;clock_checked=0
    for index,day in enumerate(days):
        stamp=day['day'];start=day['start'];end=day['end'];raw=bycid.get(day['contract'],np.empty((0,8)))
        expected=np.concatenate([np.arange(s,e,300) for s,e in spans[stamp]])
        b_all=raw[(raw[:,0]>=start)&(raw[:,0]<end)];b=b_all[np.isin(b_all[:,0],expected)];lookup={float(r[0]):r for r in b}
        assert normalizers[stamp]['source_days']==[h['day'] for h in history[-20:]] and all(h['end']<start for h in history[-20:])
        D=float(np.median(ranges[-20:])) if len(ranges)>=20 else None
        norm={};counts={}
        for h in range(24):
            vals=[r['volumes'][h] for r in history[-20:] if h in r['volumes']];counts[h]=len(vals);norm[h]=float(np.median(vals)) if len(vals)>=10 and np.median(vals)>0 else None
        valid={t:bool(t in lookup and np.isfinite(lookup[t]).all() and lookup[t][7]==t+300 and lookup[t][6]>=0 and lookup[t][3]>=max(lookup[t][2],lookup[t][5]) and lookup[t][4]<=min(lookup[t][2],lookup[t][5])) for t in expected}
        def prefix(pub):
            ts=expected[expected<pub];complete=bool(len(ts) and all(valid[t] for t in ts));bars=np.array([lookup[t] for t in ts if valid[t]])
            return bars,complete
        for row in day['candidates']:
            pub=row['emitted_at'];side=row['side'];event=row['event'];p,complete=prefix(pub)
            assert pub<=end-3600 and event['available_at']==pub and event['reference_available_at']<=event['sweep_start']
            record=float(p[:,3].max() if side=='H' else p[:,4].min());last=float(p[p[:,3 if side=='H' else 4]==record,7].max())
            current=lookup[pub-300];assert row['center']==record and row['current_close']==current[5] and row['last_observed_extreme_available_at']==last
            key=(day['contract'],event['reference_bucket'])
            if key not in refcache:
                rday,hh,kk=event['reference_bucket'].split('/');hh=int(hh);kk=int(kk);left=min(s for s,e in spans[rday])+kk*hh*3600;right=left+hh*3600
                rt=np.concatenate([np.arange(max(left,s),min(right,e),300) for s,e in spans[rday] if max(left,s)<min(right,e)])
                rb=raw[np.isin(raw[:,0],rt)];assert len(rb)==len(rt) and np.all(rb[:,7]<=right)
                refcache[key]=(float(rb[:,3].max()),float(rb[:,4].min()),right)
            rh,rl,right=refcache[key];assert event['reference']==(rh if side=='H' else rl) and event['reference_available_at']==right
            sweep=lookup[event['sweep_start']];h=pd.Timestamp(event['sweep_start'],unit='s',tz='UTC').tz_convert('America/New_York').hour
            ratio=None if norm[h] is None else float(sweep[6]/norm[h]);assert event['normalizer']==norm[h] and event['normalizer_n']==counts[h] and event['effort_ratio']==ratio
            if not complete or D is None:assert row['features'] is None
            else:
                local=pd.Timestamp(pub,unit='s',tz='UTC').tz_convert('America/New_York');angle=2*np.pi*(local.hour*60+local.minute)/1440
                distance=record-current[5] if side=='H' else current[5]-record;extension=record-event['reference'] if side=='H' else event['reference']-record
                x=[(pub-start)/(end-start),(pub-last)/(end-start),distance/D,extension/D,0 if ratio is None else np.log1p(ratio),float(ratio is not None),np.sin(angle),np.cos(angle),event['horizon']/4]
                np.testing.assert_allclose(row['features'],x,rtol=0,atol=1e-12)
            j=0 if side=='H' else 1;label=None if not day['target_known'] else int(abs(record-day['target'][j])<=20+1e-8);assert row['y']==label;features_checked+=1
        if day['clock12']:
            noon=core.stamp(stamp,'12:00');p,complete=prefix(noon);assert complete and noon<=end-3600
            assert day['clock12']['H']['center']==p[:,3].max() and day['clock12']['L']['center']==p[:,4].min();clock_checked+=1
        if day['target_known']:
            target=[float(b_all[:,3].max()),float(b_all[:,4].min())];first=[float(b_all[b_all[:,3]==target[0],0].min()),float(b_all[b_all[:,4]==target[1],0].min())]
            assert day['target']==target and day['first']==first
            ranges.append(target[0]-target[1]);z=b[np.isfinite(b).all(axis=1)&(b[:,6]>=0)&(b[:,7]<=end)];hours=pd.to_datetime(z[:,0],unit='s',utc=True).tz_convert('America/New_York').hour.to_numpy()
            history.append(dict(day=stamp,end=end,volumes={int(h):float(np.median(z[hours==h,6])) for h in np.unique(hours)}))
        if index%500==0:print('I02 audit prefixes',index+1,flush=True)
    scored=json.loads((run.PRIVATE/'prequential_scores.json').read_text());byday={d['day']:d for d in scored};fits=json.loads((run.PRIVATE/'fit_archive.json').read_text());selected={};cal_first=next(f['month'] for f in fits if all(f['meta'][s]['calibration']['ready'] for s in ['H','L']));years=set();refits=0;max_diff=0.
    for f in fits:
        cutoff=f['cutoff'];assert cutoff==next(d['start'] for d in dev if d['day'][:7]==f['month'])
        for side in ['H','L']:
            for stage,ds,calib in [('base',dev,False),('calibration',scored,True)]:
                h=[]
                for d in ds:
                    if d['end']>=cutoff or not d['target_known']:continue
                    rr=[r for r in d['candidates'] if r['side']==side and r['y'] is not None and (r.get('raw') is not None if calib else r['features'] is not None)]
                    if rr:h.append((d,rr))
                h=h[-252:];meta=f['meta'][side][stage];assert meta['fit_days']==[d['day'] for d,r in h]
                assert meta['latest_end']==max((d['end'] for d,r in h),default=None)
                if meta['latest_end'] is not None:assert meta['latest_end']<cutoff
                if 'weight_total' in meta:assert abs(meta['weight_total']-len(h))<1e-9
        ready=all(f['meta'][s]['base']['ready'] for s in ['H','L'])
        if ready and (f['month'][:4] not in years or f['month']==cal_first):
            years.add(f['month'][:4]);models,meta=run.bundle(dev,[d for d in scored if d['end']<cutoff],cutoff);refits+=1
            for d in scored:
                if d['day'][:7]!=f['month']:continue
                fresh=run.score_day(d,models,meta)
                for a,b in zip(fresh['candidates'],d['candidates']):
                    for key in ['raw','probability']:
                        if a[key] is None:assert b[key] is None
                        else:max_diff=max(max_diff,abs(a[key]-b[key]));assert abs(a[key]-b[key])<1e-10
        print('I02 audit pool',f['month'],flush=True)
    final=json.loads((run.PRIVATE/'final_models.json').read_text());fresh,meta=run.bundle(dev,scored,run.FINAL_CUTOFF);assert fresh==final['models'] and meta==final['meta'];refits+=1
    for d in scored:
        for r in d['candidates']:
            if r['raw'] is not None:assert r['base_latest_end']<r['base_cutoff']<=r['emitted_at']
            if r['probability'] is not None:assert r['calibration_latest_end']<r['calibration_cutoff']<=r['emitted_at']
    sel=json.loads((run.OUT/'selection.json').read_text());validation=[d for d in scored if '2021-01-01'<=d['day']<'2024-01-01']
    def chosen(d,t):
        out={}
        for r in sorted(d['candidates'],key=lambda r:(r['emitted_at'],0 if r['side']=='H' else 1)):
            if r['emitted_at']<=d['end']-3600 and r.get('probability') is not None and r['probability']>=t and r['side'] not in out:out[r['side']]=r
        return out
    joints={}
    for t in run.THRESHOLDS:
        joints[str(t)]=sum(d['target_known'] and all(s in chosen(d,t) and abs(chosen(d,t)[s]['center']-d['target'][j])<=20+1e-8 for j,s in enumerate(['H','L'])) for d in validation)
        assert joints[str(t)]==sel['validation'][str(t)]['joint']
    assert sel['threshold']==max(run.THRESHOLDS,key=lambda t:(joints[str(t)],-t))
    scored26=json.loads((run.PRIVATE/'scored2026.json').read_text());rows=json.loads((run.PRIVATE/'signals2026.json').read_text());rowmap={(r['day'],r['method']):r for r in rows};assert len(rowmap)==310
    for day in scored26:
        predicted=run.score_day(day,final['models'],final['meta'])
        for x,y in zip(predicted['candidates'],day['candidates']):
            assert x['raw']==y['raw'] and x['probability']==y['probability']
        for method,sig in [('temporal',chosen(day,sel['threshold'])),('clock12',day['clock12'])]:
            output=rowmap[(day['day'],method)]['signals'];assert set(output)==set(sig) and len(output)<=2
            for side,s in output.items():
                source=sig[side];assert s['center']==source['center'] and s['emitted_at']==source['emitted_at']<=day['end']-3600
                payload=s['emission_payload'];assert all(k not in payload for k in ['y','target','first','target_known','day_final_total'])
                assert hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest()==s['emission_payload_sha256']
                j=0 if side=='H' else 1;hit=bool(day['target_known'] and abs(s['center']-day['target'][j])<=20+1e-8)
                assert s['hit']==hit and s['strict_hit']==bool(hit and day['first'][j]>s['emitted_at'])
    evaluation=json.loads((run.OUT/'evaluation.json').read_text())
    for method,z in evaluation['results'].items():
        rr=[r for r in rows if r['method']==method];assert z['signals']==sum(len(r['signals']) for r in rr)
        for k,v in z['captures'].items():assert v==sum(run.old.value(r,k) for r in rr)
    core.save(run.OUT/'independent_audit.json',dict(status='PASS_local_source_and_chronology_not_supplier_or_live_certification',source_days=len(days),feature_rows_reconstructed=features_checked,clock_snapshots_reconstructed=clock_checked,
        all_monthly_pools_verified=len(fits),selected_bundle_refits=refits,max_replayed_score_difference=max_diff,fit_algorithm_shared_in_replays=True,
        all2026scores_replayed=True,signals2026=sum(len(r['signals']) for r in rows),all_caps_and_emission_hashes_verified=True,
        all_fits_and_calibrations_exclude2026_labels=True,audit_sha256=core.digest(Path(__file__))))
    print('I02 audit PASS',features_checked,'features',refits,'selected bundle replays',max_diff)


if __name__=='__main__':main()
