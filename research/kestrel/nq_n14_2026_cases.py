"""Separate authorized 2026 input revision; original Q01 remains immutable."""
"""Q01 separate case revision: frozen geometry plus conservative label quarantine."""
from pathlib import Path
import argparse
import json
import math
import numpy as np
import pandas as pd
from . import nq_n01 as core
from .nq_quality_q01 import intersecting_dates
from .nq_n14_2026 import NEW,CAL,AUDIT

OUT=core.ROOT/'research/kestrel/nq_n03_20261126';PRIVATE=core.ROOT/'data/databento/nq_n03_20261126'

def cr_errors(levels,target):
    chat=float(np.mean(levels));c=float(np.mean(target));rhat=float(levels[0]-levels[1]);r=float(target[0]-target[1])
    return dict(center_abs=abs(chat-c),range_abs=abs(rhat-r),range_signed=rhat-r,
        joint_error=abs(chat-c)+abs(rhat-r)/2,center_signed=chat-c)

def cases():
    d=pd.concat([pd.read_parquet(core.DATA),pd.read_parquet(NEW)],ignore_index=True)
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)])
    a=a[np.argsort(a[:,0],kind='stable')];g=core.grouped(a);bycontract={cid:a[a[:,1]==cid] for cid in np.unique(a[:,1])}
    cal=pd.read_csv(CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);plan=core.contract_plan(g,cal.session.unique())
    known_audit={r['day']:r for r in json.loads((core.OUT/'data_audit.json').read_text(encoding='utf-8'))['sessions']}
    known_audit.update({r['day']:r for r in json.loads(AUDIT.read_text())['sessions']})
    out=[];ranges=[]
    for day,z in cal.groupby('session',sort=True):
        start=float(z.s.min());end=float(z.e.max());cid=plan[day];known=known_audit[day]['target_known'] and not intersecting_dates(pd.Timestamp(start,unit='s',tz='UTC'),pd.Timestamp(end,unit='s',tz='UTC'))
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

