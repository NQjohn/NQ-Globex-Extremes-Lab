"""Rebuild snapshots and replay trusted own models; no new policy/parameter search."""
import hashlib
import json
import math
from pathlib import Path
import pickle
import numpy as np
import pandas as pd
from . import nq_i07 as run
from . import nq_n01 as core


def main():
    run.verify();manifest=json.loads((run.OUT/'source_manifest.json').read_text());evaluation=json.loads((run.OUT/'evaluation_pre2026.json').read_text());assert not evaluation['gate_passed'] and evaluation['no2026_model_score'];assert manifest['case_sha256']==core.digest(run.PRIVATE/'cases2020_2023.json');assert evaluation['monthly_models_sha256']==core.digest(run.PRIVATE/'monthly_models.pickle')
    cases=json.loads((run.PRIVATE/'cases2020_2023.json').read_text());original=json.loads((run.labels.PRIVATE/'development_events.json').read_text());gold={d['day']:d for d in original};ranges=[];scales={}
    for d in original:
        if d['day']>'2023-12-29':break
        if len(ranges)>=20:scales[d['day']]=float(np.median([z[2] for z in ranges[-20:]]))
        if d['target_known']:ranges.append((d['day'],d['end'],d['target'][0]-d['target'][1]))
    df=pd.read_parquet(run.parent.source.cache.CACHE,filters=[('timestamp','<',pd.Timestamp('2024-01-01',tz='UTC'))]);df['t']=core.epoch_seconds(df.timestamp);df['av']=core.epoch_seconds(df.available_at);grouped={cid:np.column_stack([z.t,z[['open','high','low','close','volume']].to_numpy(),z.av]) for cid,z in df.groupby('instrument_id',sort=False)};del df
    cal=pd.read_csv(run.labels.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);calendar={d:z for d,z in cal.groupby('session',sort=True)};feature_error=0.;first_cert=0
    for d in cases:
        g=gold[d['day']];assert all(d[k]==g[k] for k in ['start','end','contract','target_known','target','first']);assert d['scale']==scales.get(d['day']);assert d['pub']==core.stamp(d['day'],'09:25')
        z=calendar[d['day']];expected=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);a=grouped.get(d['contract'],np.empty((0,7)));a=a[(a[:,0]>=d['start'])&(a[:,0]<d['end'])];lookup={float(r[0]):r for r in a};assert len(lookup)==len(a)
        full=np.array([lookup.get(float(t),np.full(7,np.nan)) for t in expected]);valid=np.isfinite(full).all(axis=1)&(full[:,6]==expected+60)&(full[:,5]>=0)&(full[:,2]>=np.maximum(full[:,1],full[:,4]))&(full[:,3]<=np.minimum(full[:,1],full[:,4]))&(full[:,2]>=full[:,3]);prefix=expected+60<=d['pub'];w=full[prefix];t=expected[prefix];eligible=bool(d['pub']<=d['end']-1800 and len(t) and t[-1]+60==d['pub'] and valid[prefix].all());assert eligible==d['snapshot']['published']
        if eligible:
            high=float(w[:,2].max());low=float(w[:,3].min());assert d['snapshot']['high']==high and d['snapshot']['low']==low and d['snapshot']['current_close']==w[-1,4]
            delta=[w[0,4]-w[0,1]]+[w[i,4]-w[i-1,4] for i in range(1,len(w)) if t[i]-t[i-1]==60];path=sum(abs(v) for v in delta);rv=math.sqrt(sum(v*v for v in delta));scale=d['scale'];features=None if scale is None or scale<=0 or w[-1,4]<=0 else [math.log(scale/w[-1,4]),(high-low)/scale,(w[-1,4]-w[0,1])/scale,abs(sum(delta))/path if path>0 else 0.,rv/scale]
            if features is None:assert d['snapshot']['features'] is None
            else:err=float(np.max(abs(np.asarray(features)-d['snapshot']['features'])));assert err<1e-12;feature_error=max(feature_error,err)
            if d['y'] is not None:assert np.max(abs(np.log1p(np.array([d['target'][0]-high,low-d['target'][1]])/scale)-d['y']))<1e-12
        minute=None
        if d['target_known'] and valid.all():
            extrema=[float(full[:,2].max()),float(full[:,3].min())];ff=[float(expected[np.flatnonzero(full[:,2]==extrema[0])[0]]),float(expected[np.flatnonzero(full[:,3]==extrema[1])[0]])]
            if np.array_equal(extrema,d['target']) and np.array_equal(np.floor(np.asarray(ff)/300)*300,d['first']):minute=ff;first_cert+=1
        assert d['first1m']==minute
    with (run.PRIVATE/'monthly_models.pickle').open('rb') as f:archive=pickle.load(f)
    months={a['month']:a for a in archive};rows=json.loads((run.PRIVATE/'predictions2020_2023.json').read_text());rowmap={(r['day'],r['method']):r for r in rows};assert len(rowmap)==3*len(cases)
    for month,a in months.items():
        cutoff=next(d['start'] for d in cases if d['day'][:7]==month);pool=[d for d in cases if d['end']<cutoff and d['y'] is not None and d['snapshot'].get('features') is not None][-252:];assert a['meta']['fit_days']==[d['day'] for d in pool] and a['meta']['latest_end']==max((d['end'] for d in pool),default=None);assert a['meta']['ready']==(len(pool)>=120)
        if a['models'] is not None:
            mean=np.mean([d['y'] for d in pool],axis=0);assert max(abs(a['models']['U'][j].predict(np.zeros((1,5)))[0]-mean[j]) for j in range(2))<1e-10
    for d in cases:
        a=months[d['day'][:7]];prices={m:None for m in ['R','U','P']}
        if d['snapshot']['published']:
            h=d['snapshot']['high'];l=d['snapshot']['low'];prices={m:[h,l] for m in prices}
            if a['models'] is not None and d['snapshot']['features'] is not None and d['scale']>0:
                candidate={};invalid=False
                for m in ['U','P']:
                    x=np.zeros((1,5)) if m=='U' else np.asarray([d['snapshot']['features']]);z=np.array([model.predict(x)[0] for model in a['models'][m]]);ext=np.maximum(0.,np.expm1(z))*d['scale'];raw=np.array([h+ext[0],l-ext[1]])
                    if not np.isfinite(raw).all() or np.any(raw<=0):invalid=True
                    tick=np.rint(raw/.25)*.25;candidate[m]=[max(h,float(tick[0])),min(l,float(tick[1]))]
                if not invalid:prices.update(candidate)
        for m,price in prices.items():
            r=rowmap[(d['day'],m)];assert r['prices']==price;payload=r['emission_payload'];assert payload['centers']==price and payload['published']==(price is not None);assert hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest()==r['emission_payload_sha256'];assert not any(k in payload for k in ['target','first','y','target_known'])
            if price is not None:assert payload['publication']==d['pub'] and len(price)==2 and all(b-a==40 for a,b in payload['zones'])
            hit=[bool(price is not None and d['target_known'] and abs(price[j]-d['target'][j])<=20+1e-8) for j in range(2)]
            for clock,key in [(d['first'],'metrics5m'),(d['first1m'],'metrics1m')]:
                future=[bool(hit[j] and clock is not None and clock[j]>d['pub']) for j in range(2)];expected=dict(H=int(hit[0]),L=int(hit[1]),joint=int(all(hit)),union=int(any(hit)),strict_H=int(future[0]),strict_L=int(future[1]),strict_joint=int(all(future)),strict_union=int(any(future)));assert r[key]==expected
    val=[r for r in rows if r['day']>='2021-01-01'];assert len(val)==2325
    for m,result in evaluation['results'].items():
        rr=[r for r in val if r['method']==m];assert len(rr)==775
        for clock,key in [('metrics5m','counts5m'),('metrics1m','counts1m')]:assert result[key]=={k:sum(r[clock][k] for r in rr) for k in rr[0][clock]}
    assert not evaluation['gate_passed'] and not (run.PRIVATE/'predictions2026.json').exists()
    summary=dict(status='PASS_source_features_pools_constant_control_models_payloads_and_both_clocks',cases=len(cases),monthly_pools=len(months),forecasts_replayed=len(rows),validation_days=775,max_feature_difference=feature_error,minute_certifiable_cases=first_cert,gate_failed=True,no2026_model_evaluation=True,model_prediction_implementation_shared=True,supplier_receipt_not_certified=True,audit_sha256=core.digest(Path(__file__)))
    core.save(run.OUT/'independent_audit.json',summary);print(summary,flush=True)


if __name__=='__main__':main()
