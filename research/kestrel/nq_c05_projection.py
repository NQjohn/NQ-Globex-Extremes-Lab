"""Two fixed closed candles; no final-day label is accepted by this interface."""
import numpy as np
from .nq_c04_projection import project, tick, decide


def candle(array,expected,left,right,pub,contract,name):
    expected=np.asarray(expected,float)
    if contract is None or not len(expected) or np.any(np.diff(expected)<=0):return None
    if expected[0]<left or expected[-1]+300>right or right>pub:return None
    z=array[(array[:,0]>=left)&(array[:,0]<right)]
    if len(z)!=len(expected) or not np.array_equal(z[:,0],expected):return None
    if not np.isfinite(z).all() or not np.all(z[:,1]==contract):return None
    if np.any(z[:,7]<z[:,0]+300) or np.any(z[:,7]>pub):return None
    if np.any(z[:,3]<np.maximum(z[:,2],z[:,5])) or np.any(z[:,4]>np.minimum(z[:,2],z[:,5])):return None
    a=float(z[0,2]);b=float(z[-1,5])
    if abs(b-a)<.25:return None
    value=project(a,b)
    return dict(id=name,kind=name,available_at=float(z[:,7].max()),
                a=dict(t=float(z[0,0]),price=a,contract=int(contract)),
                b=dict(t=float(z[-1,0]+300),price=b,contract=int(contract)),
                value=tick(value) if np.isfinite(value) else value,
                expected_first=float(expected[0]),expected_last=float(expected[-1]),
                source_slots=len(expected),left=left,right=right,amplitude=abs(b-a))


def snapshot(array,intervals,pub,contract,scale,past,baseline,ordinal):
    legs=[]
    for name,expected,left,right in intervals:
        l=candle(array,expected,left,right,pub,contract,name)
        if l is None:
            base=None if baseline is None else list(baseline)
            return [],{m:dict(levels=base,selected=[None,None],clusters=[],reason='source_or_zero_leg_common') for m in ['projection','placebo']}
        legs.append(l)
    if len(legs)!=2:raise ValueError('Exactly H4 and H1 are required')
    return legs,decide(legs,scale,past,baseline,ordinal)
