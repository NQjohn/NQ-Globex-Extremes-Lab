"""All-case historical feature/donor/decision replay plus sampled native source audit."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from . import nq_n16 as model
from .nq_n03 import scenarios,record
from .nq_n14_sum import candidate_grid

def main():
    model.verify();core=model.core;contexts={r['day']:r for r in json.loads(model.CONTEXTS.read_text())};cc=[c for c in model.cases() if c['clock']=='00:00'];d=pd.read_parquet(core.DATA,columns=['timestamp','contract','open','high','low','close','volume']);parent={}
    for r in d.itertuples():parent[(r.contract,pd.Timestamp(r.timestamp).timestamp())]=r
    source_checked=0
    for c in cc:
        s=contexts[c['day']]
        if not s['available']:continue
        assert s['instrument_id']==c['contract'];assert s['parents']==71
        times=core.epoch_seconds([z['parent'] for z in s['intervals']]);th=core.epoch_seconds([z['first_high_interval'] for z in s['intervals']]);tl=core.epoch_seconds([z['first_low_interval'] for z in s['intervals']])
        np.testing.assert_array_equal(times,np.arange(c['pub']-21600,c['pub']-300,300))
        assert np.all(th>=times) and np.all(th<times+300) and np.all(tl>=times) and np.all(tl<times+300) and np.max(np.r_[th,tl])+65<=c['pub']
        widths=np.array([parent[(s['contract'],t)].high-parent[(s['contract'],t)].low for t in times]);value=float(widths@(th-tl)/(300*widths.sum())) if widths.sum()>0 else 0.
        assert abs(value-s['value'])<1e-12;assert s['same_interval_ties']==sum(th==tl);source_checked+=1
    # Sample predetermined by source availability rank, never by model performance.
    available=[c for c in cc if contexts[c['day']]['available']];sample=available[::100];sampled=0;f=pq.ParquetFile(model.source.SOURCE);index=f.schema.names.index('timestamp')
    for c in sample:
        s=contexts[c['day']];start=pd.Timestamp(c['pub']-21600,unit='s',tz='UTC');end=pd.Timestamp(c['pub']-300,unit='s',tz='UTC');parts=[]
        for i in range(f.num_row_groups):
            stat=f.metadata.row_group(i).column(index).statistics
            if stat.max>=start and stat.min<end:
                assert stat.max<pd.Timestamp('2025-01-01',tz='UTC');parts.append(f.read_row_group(i).to_pandas())
        a=pd.concat(parts);a=a[(a.session==c['day'])&(a.contract==s['contract'])&(a.timestamp>=start)&(a.timestamp<end)]
        for z in s['intervals']:
            t=pd.Timestamp(z['parent']);b=a[(a.timestamp>=t)&(a.timestamp<t+pd.Timedelta(minutes=5))].sort_values('timestamp');p=parent[(s['contract'],t.timestamp())]
            assert [b.open.iloc[0],b.high.max(),b.low.min(),b.close.iloc[-1],int(b.volume.sum())]==[p.open,p.high,p.low,p.close,int(p.volume)]
            assert b.loc[b.high==p.high,'timestamp'].min()==pd.Timestamp(z['first_high_interval']);assert b.loc[b.low==p.low,'timestamp'].min()==pd.Timestamp(z['first_low_interval'])
        sampled+=1
    rows=[]
    for name in ['development.json','evaluation_private.json']:rows+=json.loads((model.PRIVATE/name).read_text())
    predictions={(r['day'],r['method']):r for r in rows};archive={(r['day'],r['method']):r for r in json.loads((model.PRIVATE/'raw_archive.json').read_text())};hist={m:[] for m in model.METHODS[1:]};banks={m:[] for m in hist};decisions=fitchecks=0
    for c in cc:
        s=contexts[c['day']];pending=[]
        qa=archive[(c['day'],'quality13')];va=archive[(c['day'],'order13')]
        assert qa['fit_days']==va['fit_days'] and qa['donor_days']==va['donor_days']
        for method in model.METHODS[1:]:
            r=predictions[(c['day'],method)];log=archive[(c['day'],method)];h=hist[method][-252:];b=banks[method][-252:]
            assert log['fit_days']==[z['day'] for z in h] and log['donor_days']==[z['day'] for z in b]
            assert all(z['end']<c['pub'] for z in h) and all(z['fit_end']<z['publication']<z['end']<c['pub'] for z in b)
            extra=s['value'] if s['available'] and method=='order13' else 0. if s['available'] else np.nan
            x=None if c['features'] is None else np.r_[c['features'],int(s['available']),extra];raw=None if r['raw_prediction'] is None else np.array(r['raw_prediction'])
            assert log['extras']==[int(s['available']),None if not s['available'] else float(extra)]
            if x is not None:
                assert len(x)==13;np.testing.assert_array_equal(x[:11],c['features'])
                if method=='quality13' and s['available']:assert x[-1]==0.
            assert (raw is not None)==(x is not None and len(h)>=60);ready=raw is not None and len(b)>=60;assert ready==r['forecast']
            if raw is not None and c['day'] in ['2021-01-04','2023-01-03','2024-12-30']:np.testing.assert_array_equal(model.q.nonlinear(h,x),raw);fitchecks+=1
            if ready:
                p=scenarios(raw+np.array([z['error'] for z in b]),c);assert c['past'] is not None;xs,ys=candidate_grid(p,past=c['past'])
                mh=np.sum(abs(xs[:,None]-p[None,:,0])<=20+1e-8,axis=1);ml=np.sum(abs(ys[:,None]-p[None,:,1])<=20+1e-8,axis=1)
                levels=np.array([xs[np.flatnonzero(mh==mh.max())[0]],ys[np.flatnonzero(ml==ml.max())[0]]]);np.testing.assert_array_equal(levels,r['levels']);decisions+=1
            else:levels=None if r['levels'] is None else np.array(r['levels'])
            recomputed=record(c,method,ready,levels,None)
            for key in ['hit','joint','strict_joint','first_H_future','first_L_future','target_known','level_touch','zone_touch']:assert recomputed[key]==r[key]
            if c['y'] is not None:pending.append((method,dict(day=c['day'],x=x,y=c['y'],end=c['end']),None if raw is None else dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=r['max_fit_label_end'])))
        for method,h,b in pending:
            hist[method].append(h)
            if b is not None:banks[method].append(b)
    core.save(model.OUT/'independent_audit.json',dict(cases=len(cc),all_available_profiles_recomputed=source_checked,native_source_samples=sampled,native_parents_sampled=71*sampled,all_new_decisions_independently_maximized=decisions,raw_prediction_refits=fitchecks,all_causal_histories_and_banks_verified=True,all_capture_and_timing_flags_verified=True,no2025plus_read=True,script_sha256=core.digest(Path(__file__))))
    with (core.ROOT/'docs/NQ_N16_RESULTS.md').open('a',encoding='utf-8',newline='\n') as out:out.write(f'\nAudit :{source_checked}profils réagrégés indépendamment,source5s relue sur{sampled}journées prédéterminées/{sampled*71}parents,{decisions}décisions vérifiées par comptage matriciel indépendant,{fitchecks}refits,banques causales et captures/temps vérifiés. Audit d’implémentation, pas validation externe.\n')
    print('N16 independent audit passed',source_checked,sampled,decisions,fitchecks,flush=True)

if __name__=='__main__':main()
