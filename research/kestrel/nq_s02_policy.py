"""Two clocks, identical causal failed-retest state machines."""
from copy import deepcopy
import numpy as np


def replay(values,expected,end,D5,Q):
    assert len(values)==len(expected) and np.all(np.diff(expected)>0)
    signals={m:{} for m in ['T','V']};state={m:{s:None for s in ['H','L']} for m in signals};steps={m:0 for m in signals};trace=[];residue=0.;high=low=None;broken=False
    ready=D5 is not None and Q is not None and np.isfinite(D5) and np.isfinite(Q) and D5>0 and Q>0
    for i,(t,r) in enumerate(zip(expected,values)):
        pub=float(t+60)
        if pub>end-1800:break
        valid=np.isfinite(r).all() and r[0]==t and r[6]==pub and r[5]>=0 and r[4]>0 and r[2]>=max(r[1],r[4]) and r[3]<=min(r[1],r[4]) and r[2]>=r[3]
        if not valid:broken=True
        if broken or not ready:continue
        high=float(r[2]) if high is None else max(high,float(r[2]));low=float(r[3]) if low is None else min(low,float(r[3]));residue+=float(r[5])
        volstep=residue>=Q
        if volstep:residue%=Q
        due=dict(T=(i+1)%14==0,V=volstep)
        for method in signals:
            for side,sign,record in [('H',1,high),('L',-1,low)]:
                old=state[method][side]
                if old is not None and sign*(record-old['anchor'])>10:
                    trace.append(dict(method=method,side=side,time=pub,kind='invalidated'));state[method][side]=None
            if not due[method]:continue
            steps[method]+=1
            for side,sign,record in [('H',1,high),('L',-1,low)]:
                if side in signals[method]:continue
                old=state[method][side];close=float(r[4])
                if old is None:
                    if abs(close-record)<=10:
                        state[method][side]=dict(anchor=record,phase='armed',available_at=pub);trace.append(dict(method=method,side=side,time=pub,kind='armed',anchor=record))
                elif old['phase']=='armed':
                    # A retest requires first leaving the +/-10 band. This
                    # geometric guard is fixed before the first S02 score.
                    if sign*(old['anchor']-close)>=max(10.25,.05*D5):
                        old['phase']='retraced';old['retraced_at']=pub;trace.append(dict(method=method,side=side,time=pub,kind='retraced'))
                elif abs(close-old['anchor'])<=10:
                    assert pub>old['retraced_at']>old['available_at']
                    assert close*4==round(close*4)
                    signals[method][side]=dict(side=side,emitted_at=pub,center=close,current_close=close,anchor=old['anchor'],armed_at=old['available_at'],retraced_at=old['retraced_at'],D5=D5,Q=Q,source_last_available=pub)
            assert len(signals[method])<=2
    return deepcopy(signals),trace,dict(steps=steps,prefix_broken=broken,final_volume_residue=residue)
