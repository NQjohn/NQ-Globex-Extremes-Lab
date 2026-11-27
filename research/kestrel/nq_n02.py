"""Fixed-bandwidth joint-density ablation, isolated NQ-only worker."""
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.special import ndtr
from scipy.optimize import minimize
from . import nq_n01 as core

OUT=core.ROOT/'research/kestrel/nq_n02_20261126';PRIVATE=core.ROOT/'data/databento/nq_n02_20261126'
DIAGNOSTICS=[]

def joint_probability(levels,future,bw,past=None):
    zup=(levels+20-future)/bw;zlo=(levels-20-future)/bw
    pdf=lambda z:np.exp(-.5*z*z)/np.sqrt(2*np.pi)
    p=ndtr(zup)-ndtr(zlo);g=(pdf(zup)-pdf(zlo))/bw
    if past is not None:
        if levels[0]+20<past[0]:p[:,0]=0;g[:,0]=0
        elif levels[0]-20<=past[0]:p[:,0]=ndtr(zup[:,0]);g[:,0]=pdf(zup[:,0])/bw[0]
        if levels[1]-20>past[1]:p[:,1]=0;g[:,1]=0
        elif levels[1]+20>=past[1]:p[:,1]=ndtr(-zlo[:,1]);g[:,1]=-pdf(zlo[:,1])/bw[1]
    mass=float(np.mean(p[:,0]*p[:,1]))
    grad=np.array([np.mean(g[:,0]*p[:,1]),np.mean(p[:,0]*g[:,1])])
    return mass,grad

def predict(pool,x,scale,anchor,past,method):
    pool=pool[-252:]
    if method=='kde_context':
        xx=np.array([r['x'] for r in pool]);sd=xx.std(axis=0);sd[sd<1e-9]=1
        ii=np.argsort(np.sum(((xx-x)/sd)**2,axis=1),kind='stable')[:75];pool=[pool[i] for i in ii]
    future=anchor+np.array([r['y'] for r in pool])*scale
    n=len(future);bw=np.maximum(.25,np.std(future,axis=0,ddof=1)*n**(-1/6))
    impossible=float(np.mean(ndtr((future[:,1]-future[:,0])/np.sqrt(np.sum(bw*bw)))))
    full=future.copy()
    if past is not None:full[:,0]=np.maximum(full[:,0],past[0]);full[:,1]=np.minimum(full[:,1],past[1])
    distances=np.sum(((future[:,None,:]-future[None,:,:])/bw)**2,axis=2)
    dense=int(np.argmax(np.exp(-.5*distances).sum(axis=1)))
    starts=[np.median(full,axis=0),np.mean(full,axis=0),full[dense]]
    if past is not None:starts.append(np.array([past[0]+20,past[1]-20]))
    lower=full.min(axis=0)-20;upper=full.max(axis=0)+20
    if past is not None:lower[0]=past[0];upper[1]=past[1]
    candidates=[];successes=0
    for start in starts:
        start=np.clip(start,lower,upper)
        def objective(z):
            mass,grad=joint_probability(z,future,bw,past);return -mass,-grad
        result=minimize(objective,start,jac=True,method='SLSQP',bounds=list(zip(lower,upper)),
            constraints=[dict(type='ineq',fun=lambda z:z[0]-z[1],jac=lambda z:np.array([1.,-1.]))],
            options=dict(maxiter=100,ftol=1e-9))
        successes+=bool(result.success)
        for point in [start,result.x]:
            point=np.round(np.clip(point,lower,upper)/.25)*.25
            if past is not None:point[0]=max(point[0],past[0]);point[1]=min(point[1],past[1])
            if np.isfinite(point).all() and point[0]>=point[1]:
                candidates.append((joint_probability(point,future,bw,past)[0],point.copy()))
    mass,levels=sorted(candidates,key=lambda z:(-z[0],z[1][0],z[1][1]))[0]
    DIAGNOSTICS.append(dict(method=method,bandwidth=bw.tolist(),impossible_pair_mass=impossible,
        optimization_starts=len(starts),successful_starts=successes))
    return levels,float(mass)

def main():
    p=argparse.ArgumentParser();a=p.add_mutually_exclusive_group(required=True);a.add_argument('--prepare',action='store_true');a.add_argument('--select',action='store_true');a.add_argument('--evaluate',action='store_true');args=p.parse_args()
    variant=dict(wrapper_sha256=core.digest(Path(__file__)),core_sha256=core.digest(Path(core.__file__)),
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_N02_PROTOCOL.md'),methods=['kde_global','kde_context'],
        designated_holdout_rows_read=0,signal_files_read=0)
    if not args.prepare:assert json.loads((OUT/'variant.json').read_text(encoding='utf-8'))==variant
    core.OUT=OUT;core.PRIVATE=PRIVATE;core.METHODS=['kde_global','kde_context'];core.predict=predict
    if args.prepare:
        core.prepare();core.save(OUT/'variant.json',variant)
        summary={}
        for method in core.METHODS:
            rr=[r for r in DIAGNOSTICS if r['method']==method]
            summary[method]=dict(forecasts=len(rr),impossible_mass_quantiles=np.quantile([r['impossible_pair_mass'] for r in rr],[0,.5,.9,1]).tolist(),
                bandwidth_quantiles=np.quantile([r['bandwidth'] for r in rr],[0,.5,.9,1],axis=0).tolist(),
                total_starts=sum(r['optimization_starts'] for r in rr),successful_starts=sum(r['successful_starts'] for r in rr),
                all_starts_unsuccessful=sum(r['successful_starts']==0 for r in rr))
        core.save(OUT/'smoothing_diagnostics.json',summary)
    if args.select:core.select()
    if args.evaluate:core.evaluate()

if __name__=='__main__':main()
