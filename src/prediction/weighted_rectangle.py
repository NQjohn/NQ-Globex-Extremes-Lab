"""Exact weighted paired rectangle, respecting known prefix support at publication."""
from math import ceil,floor
import numpy as np


def weighted_rectangle(points,weights,cap,observed=None):
    x=np.asarray(points,dtype=float).copy();w=np.asarray(weights,dtype=float).copy()
    if len(x)!=len(w) or not len(x) or not np.isfinite(x).all() or not np.isfinite(w).all() or (w<0).any() or w.sum()<=0:
        raise ValueError('Finite nonnegative predictive mass required')
    keep=w>0;x=x[keep];w=w[keep]/w[keep].sum();span=floor(cap/.25)*.25
    if observed is not None:
        x[:,0]=np.maximum(x[:,0],observed[0]);x[:,1]=np.minimum(x[:,1],observed[1])
    hs=np.ceil(x[:,0]/.25)*.25-span
    if observed is not None:hs=np.maximum(hs,ceil(observed[0]/.25)*.25)
    starts=np.unique(hs);lowers=np.unique(np.ceil(x[:,1]/.25)*.25-span)
    order=np.argsort(x[:,0],kind='stable');x=x[order];w=w[order]
    lefts=np.searchsorted(lowers,x[:,1]-span,side='left');rights=np.searchsorted(lowers,x[:,1],side='right')
    origins=np.searchsorted(lowers,np.ceil(x[:,1]/.25)*.25-span)
    counts=np.zeros(len(lowers));active=np.zeros(len(lowers),dtype=int)
    left=right=0;best=None;mass=-1.
    for lo in starts:
        while right<len(x) and x[right,0]<=lo+span:
            counts[lefts[right]:rights[right]]+=w[right];active[origins[right]]+=1;right+=1
        while left<right and x[left,0]<lo:
            counts[lefts[left]:rights[left]]-=w[left];active[origins[left]]-=1;left+=1
        candidate=np.where(active>0,counts,-1.)
        j=int(np.argmax(candidate));score=float(candidate[j])
        if score>mass+1e-12:
            mass=score;lower=float(lowers[j]);best=((float(lo),float(lo+span)),(lower,lower+span))
    return best,float(max(mass,0))
