"""Vectorized source/feature reconstruction independent of sequential builder."""
import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i05_cache as cache
from . import nq_i04_build as minute26
from . import nq_i02 as old
from . import nq_n01 as core


def main():
    days=json.loads((cache.PRIVATE/'development_events.json').read_text())+json.loads((cache.PRIVATE/'events2026.json').read_text());original=json.loads((old.PRIVATE/'development_events.json').read_text())+json.loads((old.PRIVATE/'events2026.json').read_text());original_by={d['day']:d for d in original}
    norms={d['day']:d for d in json.loads((cache.PRIVATE/'normalizers.json').read_text())};coverage={d['day']:d for d in json.loads((cache.OUT/'source_coverage.json').read_text())}
    df=pd.concat([pd.read_parquet(cache.CACHE),pd.read_parquet(minute26.CACHE)],ignore_index=True);df['t']=core.epoch_seconds(df.timestamp);df['av']=core.epoch_seconds(df.available_at);grouped={cid:d.set_index('t') for cid,d in df.groupby('instrument_id',sort=False)};del df
    cal=pd.read_csv(old.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);calendars={d:z for d,z in cal.groupby('session',sort=True)}
    ranges=[d for d in original if d['day']<'2020-01-01' and d['target_known']];volume_history=[];max_difference=0.;checked=0;first_cert=0
    for day in days:
        name=day['day'];gold=original_by[name];assert all(day[k]==gold[k] for k in ['target_known','target','first','contract','start','end'])
        z=calendars[name];expected=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);b=grouped.get(day['contract']);b=b.reindex(expected) if b is not None else pd.DataFrame(index=expected,columns=['open','high','low','close','volume','av']);v=b[['open','high','low','close','volume','av']].to_numpy(float)
        valid=np.isfinite(v).all(axis=1)&(v[:,5]==expected+60)&(v[:,4]>=0)&(v[:,1]>=np.maximum(v[:,0],v[:,3]))&(v[:,2]<=np.minimum(v[:,0],v[:,3]))&(v[:,1]>=v[:,2]);full=bool(valid.all())
        range_days=ranges[-20:];assert all(d['end']<day['start'] for d in range_days);scale=float(np.median([d['target'][0]-d['target'][1] for d in range_days])) if len(range_days)>=20 else None
        n=norms[name];assert n['D20']==scale and n['D20_source_days']==[d['day'] for d in range_days]
        past=volume_history[-20:];assert all(d['end']<day['start'] for d in past);assert n['volume_source_days']==[d['day'] for d in past]
        normalizers={}
        for hour in range(24):
            values=[h['volumes'][hour] for h in past if hour in h['volumes']];median=float(np.median(values)) if values else None;normalizers[hour]=median if len(values)>=10 and median>0 else None
            assert n['hour_values'][str(hour)]==normalizers[hour] and n['hour_counts'][str(hour)]==len(values)
        usable=np.cumprod(valid.astype(int)).astype(bool)&(expected+60<=day['end']-3600);w=v[usable];times=expected[usable]+60
        if len(w):
            centers=np.column_stack([np.maximum.accumulate(w[:,1]),np.minimum.accumulate(w[:,2])]);record_hits=np.column_stack([w[:,1]==centers[:,0],w[:,2]==centers[:,1]])
            indices=np.arange(len(w));last_indices=np.column_stack([np.maximum.accumulate(np.where(record_hits[:,j],indices,0)) for j in range(2)]);near=abs(centers-w[:,3,None])<=20+1e-8
            ii,jj=np.nonzero(near);assert len(day['candidates'])==len(ii)
            pub_ny=pd.to_datetime(times,unit='s',utc=True).tz_convert('America/New_York');hours=pd.to_datetime(times-60,unit='s',utc=True).tz_convert('America/New_York').hour.to_numpy();angle=2*np.pi*(pub_ny.hour.to_numpy()*60+pub_ny.minute.to_numpy())/1440
            ratio=np.array([w[k,4]/normalizers[hours[k]] if normalizers[hours[k]] is not None else np.nan for k in indices]);known=np.isfinite(ratio)
            first_expected={};noon_expected={}
            for row,k,j in zip(day['candidates'],ii,jj):
                side=['H','L'][j];assert row['side']==side and row['emitted_at']==times[k] and row['center']==centers[k,j] and row['current_close']==w[k,3];assert row['last_observed_extreme_available_at']==times[last_indices[k,j]]
                if scale is None or not np.isfinite(scale) or scale<=0:assert row['features'] is None
                else:
                    extension=(centers[k,0]-w[0,0]) if j==0 else (w[0,0]-centers[k,1]);feat=np.array([(times[k]-day['start'])/(day['end']-day['start']),(times[k]-times[last_indices[k,j]])/(day['end']-day['start']),abs(centers[k,j]-w[k,3])/scale,extension/scale,math.log1p(ratio[k]) if known[k] else 0.,float(known[k]),np.sin(angle[k]),np.cos(angle[k]),0.]);delta=float(np.max(abs(feat-row['features'])));assert delta<1e-12;max_difference=max(max_difference,delta)
                assert row['y']==(int(abs(centers[k,j]-day['target'][j])<=20+1e-8) if day['target_known'] else None)
                if side not in first_expected:first_expected[side]=row
                if pub_ny[k].hour==12 and pub_ny[k].minute==0:noon_expected[side]=row
                checked+=1
            for key,control in [('first_candidate',first_expected),('clock12',noon_expected)]:
                assert set(day[key])==set(control)
                for side,row in control.items():assert day[key][side]=={k:v for k,v in row.items() if k!='y'}
        else:assert not day['candidates'] and not day['clock12'] and not day['first_candidate']
        minute_first=None
        if day['target_known'] and full:
            target=[float(v[:,1].max()),float(v[:,2].min())];f=[float(expected[np.flatnonzero(v[:,1]==target[0])[0]]),float(expected[np.flatnonzero(v[:,2]==target[1])[0]])]
            if np.array_equal(target,day['target']) and np.array_equal(np.floor(np.asarray(f)/300)*300,day['first']):minute_first=f;first_cert+=1
        assert day['first1m']==minute_first and coverage[name]['full_minute_grid_complete']==full
        if day['target_known']:
            ranges.append(day)
            if full:
                hours=pd.to_datetime(expected,unit='s',utc=True).tz_convert('America/New_York').hour.to_numpy();volume_history.append(dict(day=name,end=day['end'],volumes={int(h):float(np.median(v[hours==h,4])) for h in np.unique(hours)}))
    result=dict(status='PASS_vectorized_source_features_labels_and_closed_normalizers',sessions=len(days),candidate_rows=checked,max_feature_absolute_difference=max_difference,minute_first_certifiable_days=first_cert,controls_reconstructed=True,source_labels_shared_with_Q01=True,normalizers_from_real_minute_volume=True,audit_sha256=core.digest(Path(__file__)),source_manifest_sha256=core.digest(cache.OUT/'source_manifest.json'))
    core.save(cache.OUT/'independent_source_audit.json',result);print(result,flush=True)


if __name__=='__main__':main()
