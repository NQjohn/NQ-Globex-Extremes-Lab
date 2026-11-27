"""Exact marginal-sum tick decision under order and known-prefix bounds."""
import numpy as np
from .joint_rectangle import centers

def marginal_mass(values,candidates,w,epsilon):
    order=np.argsort(values,kind='stable');v=values[order];cw=np.r_[0,np.cumsum(w[order])]
    lo=np.searchsorted(v,candidates-epsilon-1e-8,side='left');hi=np.searchsorted(v,candidates+epsilon+1e-8,side='right')
    return cw[hi]-cw[lo]

def candidate_grid(points,epsilon=20,tick=.25,past=None):
    p=np.asarray(points,float);both=np.unique(np.r_[centers(p[:,0],epsilon,tick),centers(p[:,1],epsilon,tick)])
    if past is not None:both=np.unique(np.r_[both,past])
    xs=both.copy();ys=both.copy()
    if past is not None:
        xs=np.unique(np.r_[xs,past[0]]);ys=np.unique(np.r_[ys,past[1]])
        xs=xs[xs>=past[0]-1e-8];ys=ys[ys<=past[1]+1e-8]
    return xs,ys

def optimize(points,epsilon=20,tick=.25,past=None,weights=None):
    p=np.asarray(points,float);w=np.ones(len(p)) if weights is None else np.asarray(weights,float)
    assert len(p) and np.isfinite(p).all() and np.isfinite(w).all() and np.all(w>=0) and w.sum()>0
    xs,ys=candidate_grid(p,epsilon,tick,past);h=marginal_mass(p[:,0],xs,w,epsilon);l=marginal_mass(p[:,1],ys,w,epsilon)
    prefix=[];best_index=0
    for k in range(len(ys)):
        if l[k]>l[best_index]+1e-12:best_index=k
        prefix.append(best_index)
    best=-np.inf;point=None
    for i,a in enumerate(xs):
        stop=np.searchsorted(ys,a+1e-8,side='right')
        if stop==0:continue
        k=prefix[stop-1];score=float(h[i]+l[k])
        if score>best+1e-10:best=score;point=np.array([a,ys[k]])
    assert point is not None and point[0]>=point[1]
    hit=abs(p-point)<=epsilon+1e-8;mass=(hit*w[:,None]).sum(axis=0)/w.sum();joint=float(w[np.all(hit,axis=1)].sum()/w.sum())
    assert abs(float(mass.sum())-best/w.sum())<1e-8
    return point,dict(expected_side_count=float(mass.sum()),marginal_H=float(mass[0]),marginal_L=float(mass[1]),joint=joint,union=float(mass.sum()-joint))
