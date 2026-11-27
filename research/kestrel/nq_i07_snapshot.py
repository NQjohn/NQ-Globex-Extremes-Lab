"""09:25 snapshot only; no outcome/first/final-quality parameter."""
import numpy as np


def snapshot(values,expected,pub,end,scale):
    # timestamp,O,H,L,C,V,available_at, exact expected active prefix to pub.
    if pub>end-1800:return dict(published=False,reason='after_declared_deadline')
    if not len(expected) or expected[-1]+60!=pub or len(values)!=len(expected):return dict(published=False,reason='missing_publication_slot')
    assert np.all(np.diff(expected)>0)
    valid=np.isfinite(values).all(axis=1)&(values[:,0]==expected)&(values[:,6]==expected+60)&(values[:,5]>=0)&(values[:,2]>=np.maximum(values[:,1],values[:,4]))&(values[:,3]<=np.minimum(values[:,1],values[:,4]))&(values[:,2]>=values[:,3])
    if not valid.all():return dict(published=False,reason='incomplete_prefix')
    high=float(values[:,2].max());low=float(values[:,3].min());opening=float(values[0,1]);close=float(values[-1,4]);features=None
    adjacent=np.diff(expected)==60;delta=np.r_[values[0,4]-values[0,1],np.diff(values[:,4])[adjacent]];path=float(np.sum(abs(delta)));rv=float(np.sqrt(np.sum(delta**2)))
    if scale is not None and np.isfinite(scale) and scale>0 and close>0:
        features=[float(np.log(scale/close)),(high-low)/scale,(close-opening)/scale,abs(float(delta.sum()))/path if path>0 else 0.,rv/scale]
    return dict(published=True,reason=None,high=high,low=low,opening=opening,current_close=close,features=features,source_last_available=float(values[-1,6]),transitions_used=len(delta),pause_transitions_excluded=int((~adjacent).sum()),path_points=path,RV_points=rv)


def levels(predictions,high,low,scale):
    """All four projections guarded before tick; common fallback if any fails."""
    reference=[float(high),float(low)]
    if scale is None or not np.isfinite(scale) or scale<=0 or any(v is None for v in predictions.values()):return {m:reference.copy() for m in ['U','P']},'unready_common_reference'
    outputs={}
    for method,zz in predictions.items():
        z=np.asarray(zz,float)
        if z.shape!=(2,) or not np.isfinite(z).all():return {m:reference.copy() for m in ['U','P']},'invalid_common_reference'
        with np.errstate(over='ignore',invalid='ignore'):
            extension=np.maximum(0.,np.expm1(z))*scale;raw=np.array([high+extension[0],low-extension[1]])
        if not np.isfinite(raw).all() or np.any(raw<=0) or raw[0]<raw[1]:return {m:reference.copy() for m in ['U','P']},'invalid_common_reference'
        tick=np.rint(raw/.25)*.25;tick[0]=max(tick[0],high);tick[1]=min(tick[1],low)
        if not np.isfinite(tick).all() or np.any(tick<=0):return {m:reference.copy() for m in ['U','P']},'invalid_common_reference'
        outputs[method]=tick.tolist()
    return outputs,'learned'
