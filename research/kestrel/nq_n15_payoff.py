"""Original-measure marginal payoff: strict scenario extensions only."""
import numpy as np
from .nq_n14_sum import candidate_grid,marginal_mass,optimize as n14

def optimize(points,past,epsilon=20,tick=.25,weights=None):
    if past is None:return n14(points,epsilon,tick,past,weights)
    p=np.asarray(points,float);w=np.ones(len(p)) if weights is None else np.asarray(weights,float)
    assert len(p) and np.isfinite(p).all() and np.isfinite(w).all() and np.all(w>=0) and w.sum()>0
    active=np.column_stack([p[:,0]>past[0]+1e-8,p[:,1]<past[1]-1e-8])
    xs,ys=candidate_grid(p,epsilon,tick,past)
    h=marginal_mass(p[:,0],xs,w*active[:,0],epsilon);l=marginal_mass(p[:,1],ys,w*active[:,1],epsilon)
    best_l=[];k=0
    for j in range(len(ys)):
        if l[j]>l[k]+1e-12:k=j
        best_l.append(k)
    best=-np.inf;point=None
    for i,x in enumerate(xs):
        stop=np.searchsorted(ys,x+1e-8,side='right')
        if stop==0:continue
        j=best_l[stop-1];score=h[i]+l[j]
        if score>best+1e-10:best=float(score);point=np.array([x,ys[j]])
    assert point is not None
    marginal=(w[:,None]*active*(abs(p-point)<=epsilon+1e-8)).sum(axis=0)/w.sum()
    assert abs(marginal.sum()-best/w.sum())<1e-8
    return point,dict(expected_extension_side_captures=float(marginal.sum()),H=float(marginal[0]),L=float(marginal[1]),extension_mass_H=float(np.sum(w*active[:,0])/w.sum()),extension_mass_L=float(np.sum(w*active[:,1])/w.sum()))
