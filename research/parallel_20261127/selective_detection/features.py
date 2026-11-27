"""Causal close-at-record candidates, with no target accepted by interface."""
import numpy as np
import pandas as pd


def candidates(a,expected,start,end,scale,norm):
    assert len(a)==len(expected) and np.all(np.diff(expected)>0)
    rows=[];hi=lo=None;lastH=lastL=None;opening=None;rv2=0.;broken=False
    hours=pd.to_datetime(expected,unit='s',utc=True).tz_convert('America/New_York')
    ready=scale is not None and np.isfinite(scale) and scale>0
    for i,(t,r) in enumerate(zip(expected,a)):
        pub=float(t+60)
        if pub>end-3600:break
        valid=np.isfinite(r).all() and r[0]==t and r[6]==pub and r[5]>=0 and r[4]>0 and r[2]>=max(r[1],r[4]) and r[3]<=min(r[1],r[4]) and r[2]>=r[3]
        if not valid:broken=True
        if broken:continue
        if opening is None:opening=float(r[1])
        if hi is None or r[2]>=hi:hi=float(r[2]);lastH=pub
        if lo is None or r[3]<=lo:lo=float(r[3]);lastL=pub
        if i==0:rv2+=(r[4]-r[1])**2
        elif expected[i]-expected[i-1]==60:rv2+=(r[4]-a[i-1,4])**2
        if i<30 or not ready or expected[i]-expected[i-30]!=1800:continue
        delta=np.diff(a[i-30:i+1,4]);path=float(abs(delta).sum());rv30=float(np.sqrt(np.square(delta).sum()));stamp=hours[i];angle=2*np.pi*(stamp.hour*60+stamp.minute+1)/1440
        med=[norm.get(str(h.hour),norm.get(h.hour)) for h in hours[i-4:i+1]];available=all(v is not None and np.isfinite(v) and v>0 for v in med);volume=float(np.log1p(a[i-4:i+1,5].sum()/sum(med))) if available else 0.
        for side,sign,record,last in [(0,1,hi,lastH),(1,-1,lo,lastL)]:
            close=float(r[4]);distance=abs(close-record)
            if distance>10+1e-8:continue
            x=[(i+1)/len(expected),float(np.sin(angle)),float(np.cos(angle)),distance/10,(hi-lo)/scale,sign*(close-opening)/scale,(pub-last)/3600,sign*(close-a[i-5,4])/scale,sign*(close-a[i-30,4])/scale,rv30/scale,sign*float(delta.sum())/path if path else 0.,float(np.sqrt(rv2))/scale,volume,float(available)]
            assert np.isfinite(x).all() and close*4==round(close*4)
            rows.append(dict(side=side,pub=pub,center=close,x=x,scale=float(scale)))
    return rows,dict(prefix_broken=broken)


def closed_pool(days,cutoff,side):
    return [d for d in days if d['end']<cutoff and d['known'] and np.any(d['side']==side)][-252:]


def weighted_quantile(scores,weights,q=.99):
    scores=np.asarray(scores);weights=np.asarray(weights);assert len(scores)==len(weights) and len(scores) and np.all(weights>0)
    order=np.argsort(scores,kind='stable');cum=np.cumsum(weights[order]);return float(scores[order[np.searchsorted(cum,q*cum[-1],side='left')]])
