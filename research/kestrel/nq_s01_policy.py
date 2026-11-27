"""Sparse price/aggregate-volume stall rule; never an aggressor delta."""
from copy import deepcopy
import numpy as np
import pandas as pd


def widths(scale,reference):
    if not np.isfinite(scale) or not np.isfinite(reference) or scale<=0 or reference<=0:raise ValueError('Invalid causal scale')
    return dict(point_fixed=10.,zone_fixed=20.,point_scaled=float(np.ceil(10*scale/reference/.25)*.25),zone_scaled=float(np.ceil(20*scale/reference/.25)*.25))


def replay(values,expected,end,scale,norms):
    """No target, first, final-quality or future totals accepted by this API."""
    assert len(values)==len(expected) and np.all(np.diff(expected)>0)
    signals={m:{} for m in ['G','V']};candidates=[];rh=[];rl=[];last={};broken=False
    valid_scale=scale is not None and np.isfinite(scale) and scale>0
    hours=pd.to_datetime(expected,unit='s',utc=True).tz_convert('America/New_York').hour.to_numpy()
    for i,(t,r) in enumerate(zip(expected,values)):
        pub=float(t+60)
        if pub>end-1800:break
        valid=np.isfinite(r).all() and r[0]==t and r[6]==pub and r[5]>=0 and r[2]>=max(r[1],r[4]) and r[3]<=min(r[1],r[4]) and r[2]>=r[3] and r[4]>0
        if not valid:broken=True
        if broken:continue
        if not rh or r[2]>rh[-1]:last['H']=i
        if not rl or r[3]<rl[-1]:last['L']=i
        rh.append(float(r[2]) if not rh else max(rh[-1],float(r[2])));rl.append(float(r[3]) if not rl else min(rl[-1],float(r[3])))
        if i<25 or not valid_scale or not np.all(np.diff(expected[i-25:i+1])==60):continue
        normal=[norms.get(int(h),norms.get(str(int(h)))) for h in hours[i-4:i+1]]
        volume_ready=all(v is not None and np.isfinite(v) and v>0 for v in normal)
        ratio=float(values[i-4:i+1,5].sum()/sum(normal)) if volume_ready else None
        for side,sign,record,progress in [('H',1,rh[-1],rh[-1]-rh[i-5]),('L',-1,rl[-1],rl[i-5]-rl[-1])]:
            age=pub-(float(expected[last[side]])+60)
            move=sign*float(values[i-5,4]-values[i-25,4])
            if last[side]<i-4 or not 120<=age<=240 or move<.10*scale or not 0<=progress<=.02*scale or abs(float(r[4])-record)>10+1e-8:continue
            center=float(r[4]);assert center*4==round(center*4),'Input close not on NQ tick'
            c=dict(side=side,emitted_at=pub,center=center,current_close=center,record=record,record_last_new_available_at=float(expected[last[side]]+60),age_seconds=age,prior_move_points=move,record_progress_points=progress,volume_ratio5=ratio,source_last_available=pub)
            candidates.append(deepcopy(c))
            for method in ['G','V']:
                if side in signals[method]:continue
                if method=='V' and (ratio is None or ratio<3):continue
                signals[method][side]=deepcopy(c)
        assert all(len(v)<=2 for v in signals.values())
    return signals,candidates,dict(prefix_broken=broken)
