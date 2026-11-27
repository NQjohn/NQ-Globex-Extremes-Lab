"""Weighted causal logistic base and monotone out-of-time calibration."""
import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits
from .nq_c02 import logit,sigmoid


def pool_days(days,side,cutoff,calibration=False):
    pool=[]
    for d in days:
        if d['end']>=cutoff or not d['target_known']:continue
        rows=[r for r in d['candidates'] if r['side']==side and r.get('y') is not None and (r.get('raw') is not None if calibration else r.get('features') is not None)]
        if rows:pool.append((d,rows))
    return pool[-252:]


def arrays(pool,calibration):
    xx=[];yy=[];ww=[];positive=negative=0
    for day,rows in pool:
        y=np.array([r['y'] for r in rows],float);positive+=int(np.any(y==1));negative+=int(np.any(y==0))
        xx.extend([[float(logit(r['raw']))] for r in rows] if calibration else [r['features'] for r in rows]);yy.extend(y);ww.extend([1/len(rows)]*len(rows))
        if calibration:
            assert all(r['base_latest_end']<r['emitted_at'] and r['base_cutoff']<=r['emitted_at'] for r in rows)
    return np.array(xx,float),np.array(yy,float),np.array(ww,float),positive,negative


def fit_base(days,side,cutoff):
    pool=pool_days(days,side,cutoff);meta=dict(cutoff=cutoff,fit_days=[d['day'] for d,r in pool],latest_end=max((d['end'] for d,r in pool),default=None),ready=False,reason=None)
    if len(pool)<120:meta['reason']='min120days';return None,meta
    x,y,w,pos,neg=arrays(pool,False);meta.update(positive_days=pos,negative_days=neg,rows=len(y),weight_total=float(w.sum()))
    if pos<20 or neg<20:meta['reason']='class_day_min20';return None,meta
    mean=np.average(x,axis=0,weights=w);scale=np.sqrt(np.maximum(np.average((x-mean)**2,axis=0,weights=w),1e-6));z=np.column_stack([np.ones(len(x)),(x-mean)/scale])
    prior=float((w@y+1)/(w.sum()+2));beta=np.zeros(z.shape[1]);beta[0]=float(logit(prior));penalty=np.diag([1e-6]+[10.]*(z.shape[1]-1))
    with threadpool_limits(limits=1):
        for iteration in range(50):
            p=sigmoid(z@beta);g=z.T@(w*(p-y))+penalty@beta;h=z.T@((w*p*(1-p))[:,None]*z)+penalty
            try:step=np.linalg.solve(h,g)
            except np.linalg.LinAlgError:meta['reason']='singular';return None,meta
            beta-=step
            if not np.isfinite(beta).all():meta['reason']='nonfinite';return None,meta
            if np.max(abs(step))<1e-8:
                meta.update(ready=True,iterations=iteration+1)
                return dict(beta=beta.tolist(),mean=mean.tolist(),scale=scale.tolist(),prior=prior),meta
    meta['reason']='nonconvergence50';return None,meta


def predict_base(model,features):
    if model is None or features is None:return None
    x=np.array(features,float)
    if x.shape!=(9,) or not np.isfinite(x).all():return None
    return float(sigmoid(np.r_[1.,(x-np.array(model['mean']))/np.array(model['scale'])]@np.array(model['beta'])))


def fit_calibration(scored_days,side,cutoff):
    pool=pool_days(scored_days,side,cutoff,True);meta=dict(cutoff=cutoff,fit_days=[d['day'] for d,r in pool],latest_end=max((d['end'] for d,r in pool),default=None),ready=False,reason=None)
    if not pool:meta['reason']='no_prequential_scores';return None,meta
    x,y,w,pos,neg=arrays(pool,True);prior=float((w@y+1)/(w.sum()+2));meta.update(prior=prior,positive_days=pos,negative_days=neg,rows=len(y),weight_total=float(w.sum()))
    if len(pool)<120 or pos<20 or neg<20:meta['reason']='minimum_support';return None,meta
    z=np.column_stack([np.ones(len(x)),x]);penalty=np.array([1e-6,10.])
    def objective(beta):
        linear=z@beta;p=sigmoid(linear)
        return float(np.sum(w*(np.logaddexp(0,linear)-y*linear))+.5*np.sum(penalty*beta**2)),z.T@(w*(p-y))+penalty*beta
    with threadpool_limits(limits=1):
        result=minimize(objective,np.array([float(logit(prior)),0.]),jac=True,method='L-BFGS-B',bounds=[(None,None),(0,None)],options=dict(maxiter=100,ftol=1e-9,gtol=1e-9))
    if not result.success or not np.isfinite(result.x).all():meta['reason']='optimizer_failure';return None,meta
    meta.update(ready=True,iterations=int(result.nit));return dict(beta=result.x.tolist(),prior=prior),meta


def calibrated(model,raw):
    if model is None or raw is None:return None
    return float(sigmoid(np.array([1.,float(logit(raw))])@np.array(model['beta'])))


def select_signals(candidates,threshold,session_end):
    result={}
    for r in sorted(candidates,key=lambda r:(r['emitted_at'],0 if r['side']=='H' else 1)):
        side=r['side']
        p=r.get('probability')
        if r['emitted_at']>session_end-3600:continue
        if side not in result and p is not None and np.isfinite(p) and 0<=p<=1 and p>=threshold:
            from copy import deepcopy
            allowed=['side','emitted_at','center','current_close','event','features','feature_reason','last_observed_extreme_available_at','raw','probability','base_cutoff','base_latest_end','calibration_cutoff','calibration_latest_end','baseline_probability']
            result[side]={k:deepcopy(r[k]) for k in allowed if k in r}
    assert len(result)<=2
    return result
