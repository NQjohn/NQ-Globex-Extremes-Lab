"""Explicit remaining-path risk, empirical clocks, two immutable signal policies."""
from copy import deepcopy
import numpy as np


def prefix_state(a,expected):
    a=np.asarray(a,float);expected=np.asarray(expected,float)
    assert len(a)==len(expected) and np.all(np.diff(expected)>0)
    valid=np.isfinite(a).all(axis=1)&(a[:,0]==expected)&(a[:,6]==expected+60)&(a[:,5]>=0)&(a[:,4]>0)&(a[:,2]>=np.maximum(a[:,1],a[:,4]))&(a[:,3]<=np.minimum(a[:,1],a[:,4]))&(a[:,2]>=a[:,3])
    intact=np.logical_and.accumulate(valid);high=np.maximum.accumulate(a[:,2]);low=np.minimum.accumulate(a[:,3]);sigma=np.full(len(a),np.nan)
    for i in range(60,len(a)):
        if intact[i] and expected[i]-expected[i-60]==3600:
            sigma[i]=max(.25,float(np.sqrt(np.mean(np.diff(a[i-60:i+1,4])**2))))
    return intact,high,low,sigma


def donor(a,expected,day,end,end_clock):
    intact,_,_,sigma=prefix_state(a,expected)
    if not intact.all():return None
    upper=np.maximum.accumulate(a[::-1,2])[::-1];lower=np.minimum.accumulate(a[::-1,3])[::-1]
    future=np.full((len(a),2),np.nan)
    if len(a)>1:
        future[:-1,0]=np.maximum(0,upper[1:]-a[:-1,4]);future[:-1,1]=np.maximum(0,a[:-1,4]-lower[1:])
    return dict(day=day,end=end,end_clock=end_clock,sigma=sigma,future=future)


def scores(bank,remaining,end_clock,sigma):
    rows=[];ids=[]
    for d in bank:
        i=len(d['sigma'])-remaining-1
        if d['end_clock']==end_clock and 0<=i<len(d['sigma']) and np.isfinite(d['sigma'][i]) and np.isfinite(d['future'][i]).all():
            rows.append([*d['future'][i],d['sigma'][i]]);ids.append(d['day'])
    if len(rows)<40:return None,ids
    r=np.asarray(rows);T=np.mean(r[:,:2]<=10+1e-8,axis=0);V=np.mean(r[:,:2]/r[:,2,None]<=10/sigma+1e-8,axis=0)
    return dict(T=T.tolist(),V=V.tolist()),ids


def replay(a,expected,start,end,end_clock,history):
    # No current target, first occurrence, future excursion or final quality.
    bank=[d for d in history if d['end']<start][-60:]
    intact,high,low,sigma=prefix_state(a,expected);signals={m:{} for m in ['T','V']};candidates=[];ready=0
    for i,t in enumerate(expected):
        pub=float(t+60)
        if pub>end-1800:break
        if not intact[i] or not np.isfinite(sigma[i]):continue
        close=float(a[i,4]);near=[abs(close-high[i])<=10+1e-8,abs(close-low[i])<=10+1e-8]
        if not any(near):continue
        pp,ids=scores(bank,len(a)-i-1,end_clock,float(sigma[i]))
        if pp is None:continue
        ready+=1
        for j,side in enumerate(['H','L']):
            if not near[j]:continue
            c=dict(side=side,emitted_at=pub,center=close,current_close=close,sigma=float(sigma[i]),remaining_minutes=len(a)-i-1,score_T=pp['T'][j],score_V=pp['V'][j],donors=ids,latest_donor_end=max(d['end'] for d in bank if d['day'] in ids))
            assert c['latest_donor_end']<start and close*4==round(close*4)
            candidates.append(c)
            for method in signals:
                if side not in signals[method] and pp[method][j]>=.80:
                    signals[method][side]=deepcopy(c)
        assert all(len(s)<=2 for s in signals.values())
    return signals,candidates,dict(bank_days=[d['day'] for d in bank],prefix_broken=not bool(intact.all()),scorable_near_record_minutes=ready)
