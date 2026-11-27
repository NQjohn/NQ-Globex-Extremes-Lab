"""Shared as-of NQ cases and separately labelled retrospective C/R diagnostic."""
from pathlib import Path
import argparse
import json
import math
import numpy as np
import pandas as pd
from . import nq_n01 as core

OUT=core.ROOT/'research/kestrel/nq_n03_20261126';PRIVATE=core.ROOT/'data/databento/nq_n03_20261126'

def cr_errors(levels,target):
    chat=float(np.mean(levels));c=float(np.mean(target));rhat=float(levels[0]-levels[1]);r=float(target[0]-target[1])
    return dict(center_abs=abs(chat-c),range_abs=abs(rhat-r),range_signed=rhat-r,
        joint_error=abs(chat-c)+abs(rhat-r)/2,center_signed=chat-c)

def cases():
    d=pd.read_parquet(core.DATA);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)])
    a=a[np.argsort(a[:,0],kind='stable')];g=core.grouped(a);bycontract={cid:a[a[:,1]==cid] for cid in np.unique(a[:,1])}
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);plan=core.contract_plan(g,cal.session.unique())
    known_audit={r['day']:r for r in json.loads((core.OUT/'data_audit.json').read_text(encoding='utf-8'))['sessions']}
    out=[];ranges=[]
    for day,z in cal.groupby('session',sort=True):
        start=float(z.s.min());end=float(z.e.max());cid=plan[day];known=known_audit[day]['target_known']
        assert cid==known_audit[day]['contract']
        b=g.get(day,a[:0]);b=b[(b[:,1]==cid)&(b[:,0]>=start)&(b[:,0]<end)] if cid is not None else a[:0]
        target=np.array([b[:,3].max(),b[:,4].min()]) if known else None
        first=np.array([b[np.flatnonzero(b[:,col]==target[i])[0],0] for i,col in enumerate([3,4])]) if known else None
        scale=float(np.median(ranges[-20:])) if len(ranges)>=20 else np.nan
        for clock in ['18:00','00:00']:
            freeze=core.stamp(day,clock);bb=bycontract.get(cid,a[:0]);recent=bb[(bb[:,7]<=freeze)&(bb[:,7]>=freeze-4*86400)]
            current=core.prefix(b,freeze);anchor=float(recent[-1,5]) if len(recent) else None
            age=None if not len(recent) else float(freeze-recent[-1,7]);prior=recent[recent[:,7]<=start];pw=None
            if len(prior):pw=prior[core.daykeys(prior[:,0])==core.daykeys([prior[-1,0]])[0]]
            window=pw if clock=='18:00' else current
            usable=bool(anchor is not None and window is not None and len(window) and pw is not None and len(pw)
                and np.isfinite(scale) and scale>0 and (clock=='18:00' or age<=300))
            x=None
            if usable:
                last=float(recent[-1,7]);old=recent[recent[:,7]<=last-3600];old4=recent[recent[:,7]<=last-4*3600]
                speed=(anchor-old[-1,5])/scale if len(old) else 0.
                base=[(anchor-window[0,2])/scale,(window[:,3].max()-window[:,4].min())/scale,(anchor-window[:,4].min())/scale,
                    speed,math.log(scale/anchor),(anchor-pw[:,3].max())/scale,(anchor-pw[:,4].min())/scale]
                hour=recent[recent[:,7]>=last-3600]
                rv1=float(np.sqrt(np.sum(np.diff(hour[:,5])**2))/scale)
                changes=np.diff(window[:,5]);rvwindow=float(np.sqrt(np.sum(changes**2))/scale)
                total=float(np.sum(abs(changes)));efficiency=abs(anchor-window[0,5])/total if total>0 else 0.
                ret4=(anchor-old4[-1,5])/scale if len(old4) else 0.
                x=np.array(base+[rv1,rvwindow,efficiency,ret4])
                assert recent[:,7].max()<=freeze and window[:,7].max()<=freeze
            past=np.array([current[:,3].max(),current[:,4].min()]) if clock=='00:00' and len(current) else None
            future=b[b[:,0]>=freeze];ft=np.array([future[:,3].max(),future[:,4].min()]) if known and len(future) else None
            y=None
            if usable and known:
                y=np.array([(target.mean()-anchor)/scale,math.log(max(.25,target[0]-target[1])/scale)])
            out.append(dict(day=day,cohort=core.cohort(day),clock=clock,pub=freeze,end=end,contract=cid,
                target_known=known,target=target,first=first,future_target=ft,scale=scale,anchor=anchor,anchor_age_seconds=age,
                features=x,y=y,past=past,post=future[future[:,0]>freeze][:,[0,3,4]],calendar_verified=bool(z.verified.all())))
        if known:ranges.append(float(target[0]-target[1]))
    return out

def diagnostic():
    cc=cases();lookup={(c['day'],c['clock']):c for c in cc};records=[]
    for family in ['nq_n01','nq_n02']:
        private=core.ROOT/f'data/databento/{family}_20261126'
        for name in ['development.json','evaluation_private.json']:
            rows=json.loads((private/name).read_text(encoding='utf-8'))
            for r in rows:
                if r['cohort']=='initial' or not r['forecast'] or not r['target_known']:continue
                c=lookup[(r['day'],r['clock'])];assert c['target_known']
                levels=np.array(r['levels']);target=c['target'];e=cr_errors(levels,target)
                np.testing.assert_allclose(abs(levels-target),r['error'],atol=1e-7)
                assert abs(max(r['error'])-e['joint_error'])<1e-7
                records.append(dict(family=family,method=r['method'],day=r['day'],clock=r['clock'],cohort=r['cohort'],
                    known_scale=c['scale'],known_range_over_scale=0. if c['past'] is None else float((c['past'][0]-c['past'][1])/c['scale']),**e))
    result={}
    for cohort in ['validation','evaluation']:
        for clock in ['18:00','00:00']:
            for method in core.METHODS+['kde_global','kde_context']:
                rr=[r for r in records if r['cohort']==cohort and r['clock']==clock and r['method']==method]
                key=f'{cohort}/{clock}/{method}';n=len(rr)
                if not n:continue
                center=np.array([r['center_abs'] for r in rr]);ran=np.array([r['range_abs'] for r in rr]);joint=center+ran/2
                result[key]=dict(known_forecast_sessions=n,price_joint=int(sum(joint<=20+1e-8)),
                    C_abs_quantiles=np.quantile(center,[.25,.5,.75,.9]).tolist(),R_abs_quantiles=np.quantile(ran,[.25,.5,.75,.9]).tolist(),
                    C_MAE=float(center.mean()),R_MAE=float(ran.mean()),range_underestimated=int(sum(r['range_signed']<0 for r in rr)),
                    oracle_future_center_known_count=int(sum(ran<=40+1e-8)),oracle_future_range_known_count=int(sum(center<=20+1e-8)),
                    corr_C_error_known_D=float(np.corrcoef(center,[r['known_scale'] for r in rr])[0,1]),
                    corr_R_error_known_D=float(np.corrcoef(ran,[r['known_scale'] for r in rr])[0,1]))
    core.save(PRIVATE/'N01_N02_CR_diagnostic_private.json',records)
    core.save(OUT/'N01_N02_CR_diagnostic.json',dict(status='RETROSPECTIVE_ORACLES_USE_FUTURE_NOT_FEASIBLE_PREDICTIONS',
        identity='max(abs(Hhat-H),abs(Lhat-L)) = abs(Chat-C) + abs(Rhat-R)/2',
        results=result,source_sha256=core.digest(Path(__file__)),baseline_label_check='all known N01/N02 errors reproduced from identical raw full-session targets'))
    print(json.dumps({k:v for k,v in result.items() if k.startswith('evaluation/') and (k.endswith('/median') or k.endswith('/kde_global'))},indent=2))

if __name__=='__main__':diagnostic()
