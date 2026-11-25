"""Numerical refinement of the SAME Scott rectangle mass, never wider zones."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import ndtr
from src.models.smooth_rectangle_v12 import SmoothRectangle,interval_mass


def mass_gradient(x,y,w,b,span):
    x=np.asarray(x);u=(x+span-y)/b;v=(x-y)/b
    norm=np.maximum(ndtr(y/b),1e-15)
    m=(ndtr(u)-ndtr(v))/norm
    d=(np.exp(-u*u/2)-np.exp(-v*v/2))/(np.sqrt(2*np.pi)*b*norm)
    atoms=y<=1e-9
    m=np.where(atoms,x<=1e-9,m);d=np.where(atoms,0,d)
    return float(w@(m[:,0]*m[:,1])),np.array([w@(d[:,0]*m[:,1]),w@(m[:,0]*d[:,1])])


def refine(y,w,b,span,tick,baseline,phase=(0.,0.)):
    starts=[]
    for j in range(2):
        order=np.argsort(y[:,j],kind='stable');cdf=np.cumsum(w[order]);cdf[-1]=1
        q=np.interp(np.linspace(0,.95,24),cdf,y[order,j])
        raw=np.r_[0,np.maximum(q-span/2,0),np.maximum(q-span,0)]
        starts.append(np.unique(np.maximum((np.round(phase[j]+raw/tick)-phase[j])*tick,0)))
    hm=interval_mass(starts[0],span,y[:,0],b[0]);lm=interval_mass(starts[1],span,y[:,1],b[1])
    scores=(hm*w[None,:])@lm.T
    ids=np.argsort(-scores.ravel(),kind='stable')[:4]
    seeds=[np.array([starts[0][i],starts[1][j]]) for i,j in [np.unravel_index(int(k),scores.shape) for k in ids]]
    upper=np.maximum(y.max(axis=0),tick);candidates=[np.asarray(baseline,dtype=float),np.zeros(2)]
    calls=converged=0
    for free in [(0,1),(0,),(1,)]:
        selected=list(free);seen=set()
        for seed in seeds:
            initial=np.clip(seed[selected],tick,upper[selected]);key=tuple(initial)
            if key in seen:continue
            seen.add(key)
            def objective(z):
                x=np.zeros(2);x[selected]=z
                mass,g=mass_gradient(x,y,w,b,span)
                return -mass,-g[selected]
            fit=minimize(objective,initial,jac=True,method='L-BFGS-B',
                bounds=[(tick,upper[j]) for j in free],options=dict(maxiter=30,ftol=1e-10,gtol=1e-8,maxls=20))
            calls+=int(fit.nfev);converged+=int(fit.success)
            if np.isfinite(fit.x).all():
                x=np.zeros(2);x[selected]=fit.x;candidates.append(x)
    best=np.asarray(baseline,dtype=float);mass=mass_gradient(best,y,w,b,span)[0]
    for x in candidates:
        for i in [-1,0,1]:
            for j in [-1,0,1]:
                z=np.maximum(np.round(x/tick)+[i,j],0)*tick
                value=mass_gradient(z,y,w,b,span)[0]
                if value>mass+1e-12:best=z;mass=value
    return best,mass,dict(refinement_function_calls=calls,refinement_converged_runs=converged)


class RefinedRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('control','refined'):raise ValueError('Unknown frozen selector')
        super().__init__(columns,'scott');self.kind=kind

    def forecast(self,history,current,width_model):
        if current['session']>='2025-01-01':raise ValueError('Final reserve closed')
        if current.get('feature_source_latest') is not None and pd.Timestamp(current['feature_source_latest'])>pd.Timestamp(current['cutoff']):
            raise ValueError('Future features')
        original=super().forecast(history,current,width_model)
        base=original['predictive_rectangle_mass']
        if self.kind=='control':return {**original,'metadata':{**original['metadata'],'rectangle_selector':'control','selector_baseline_mass':base}}
        h,l=current['observed'];atr=current['atr'];span=original['hod_zone'][1]-original['hod_zone'][0]
        start=np.array([original['hod_zone'][0]-h,l-original['lod_zone'][1]])/atr
        x,mass,meta=refine(self.y,self.w,np.asarray(original['metadata']['kernel_bandwidth_atr']),span/atr,.25/atr,start,(h*4,-l*4))
        result=original
        if mass>base+1e-12:
            # Integer tick offsets from the known extreme, original total width.
            offset=np.round(x*atr*4)/4
            result={**original,'hod_zone':(float(h+offset[0]),float(h+offset[0]+span)),
                'lod_zone':(float(l-offset[1]-span),float(l-offset[1])), 'predictive_rectangle_mass':mass}
        return {**result,'metadata':{**original['metadata'],**meta,'rectangle_selector':'refined',
            'selector_baseline_mass':base,'selector_mass_gain':result['predictive_rectangle_mass']-base,
            'selector_global_optimum_certified':False}}
