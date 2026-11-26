"""Fixed B pure invented-measure fitter. No loaders, forecasts or fallback."""
from dataclasses import dataclass
from fractions import Fraction
import math
import time
import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits
from src.numerics.spline_local_gradient_v57r1 import log_density_real_query,BatchDomainError

X=np.array([-3.,-1.,1.,3.]);X.setflags(write=False)
INITIAL=np.array([-3.,2.,2.,2.,1.,1.,1.,1.]);INITIAL.setflags(write=False)
BOUNDS=np.array([[-6,0]]+[[.05,6]]*3+[[.05,5]]*4,dtype=float);BOUNDS.setflags(write=False)

class GlobalSchemaError(ValueError):pass
class StatisticalUnresolved(ArithmeticError):pass

def ro(a):
    a=np.array(a,dtype=float,copy=True);a.setflags(write=False);return a

@dataclass(frozen=True)
class StateData:
    state:int
    observations:np.ndarray
    alpha:np.ndarray
    means:np.ndarray
    scales:np.ndarray
    ids:tuple
    neff:float
    alpha_drift:str

@dataclass(frozen=True)
class FitResult:
    status:str
    blocks:tuple
    diagnostics:dict
    y:np.ndarray
    w:np.ndarray
    p:np.ndarray

def array(value,ndim):
    raw=np.asarray(value)
    if raw.ndim!=ndim or raw.dtype.kind not in 'fiu':raise GlobalSchemaError('Real numeric array schema')
    return np.array(raw,dtype=float,copy=True)

def drift(a):return str(sum((Fraction(float(v)) for v in np.ravel(a)),Fraction())-1)

def prepare(y,w,p):
    y=array(y,2);w=array(w,1);p=array(p,1)
    if y.shape!=(len(w),2) or p.shape!=(4,) or not 0<len(w)<=504:raise GlobalSchemaError('Measure dimensions')
    if any(not np.isfinite(a).all() or (a<0).any() for a in (y,w,p)):raise GlobalSchemaError('Finite nonnegative measure required')
    allowance=64*np.finfo(float).eps
    if abs(math.fsum(w)-1)>allowance or abs(math.fsum(p)-1)>allowance:raise GlobalSchemaError('Global sum arithmetic fence')
    state=(y[:,0]>1e-9).astype(int)+2*(y[:,1]>1e-9).astype(int)
    totals=[math.fsum(w[state==s]) for s in range(4)]
    if abs(math.fsum(totals)-math.fsum(w))>allowance:raise GlobalSchemaError('State partition weight fence')
    meta={'weight_exact_drift':drift(w),'probability_exact_drift':drift(p),'state_weight_sums':totals}
    blocks=[]
    # ALL required-state checks precede any solver.
    for s in (1,2,3):
        if p[s]==0:continue
        ids=np.flatnonzero((state==s)&(w>0));minimum,eff=(48,40) if s==3 else (24,20)
        if len(ids)<minimum or totals[s]<=0:raise StatisticalUnresolved('State%d unsupported/sparse'%s)
        alpha=w[ids]/totals[s];neff=1/math.fsum(float(a*a) for a in alpha)
        if neff<eff:raise StatisticalUnresolved('State%d effective support'%s)
        cols=[0,1] if s==3 else [0 if s==1 else 1]
        logs=np.log(y[ids][:,cols]);means=[];scales=[]
        for col in logs.T:
            mean=math.fsum(float(a*v) for a,v in zip(alpha,col))
            var=math.fsum(float(a*(v-mean)**2) for a,v in zip(alpha,col))
            if not math.isfinite(var) or var<1e-6:raise StatisticalUnresolved('State%d log variance'%s)
            means.append(mean);scales.append(math.sqrt(var))
        standardized=(logs-np.array(means))/np.array(scales)
        if not np.isfinite(standardized).all() or (np.abs(standardized)>12).any():raise StatisticalUnresolved('State%d observation domain'%s)
        blocks.append(StateData(s,ro(standardized),ro(alpha),ro(means),ro(scales),tuple(int(i) for i in ids),neff,drift(alpha)))
    return ro(y),ro(w),ro(p),tuple(blocks),meta

def reconstruct(theta):
    knots=np.empty(4,dtype=np.float64);knots[0]=theta[0]
    for j in range(3):knots[j+1]=float(knots[j]+theta[j+1])
    return knots,theta[4:8]

def chain(g):
    gy=g[:,4:8]
    return np.column_stack([gy.sum(axis=1),*[gy[:,r+1:].sum(axis=1) for r in range(3)],g[:,8:12]])

def scalar(theta,query,alpha):
    knots,d=reconstruct(theta);n=len(query)
    out=log_density_real_query(query,np.tile(X,(n,1)),np.tile(knots,(n,1)),np.tile(d,(n,1)))
    penalty=.01*(np.mean((knots-X)**2)+np.mean(np.log(d)**2))
    py=.005*(knots-X);pd=.005*np.log(d)/d
    pg=np.r_[py.sum(),*[py[r+1:].sum() for r in range(3)],pd]
    value=-math.fsum(float(a*v) for a,v in zip(alpha,out.log_density))+penalty
    grad=-np.sum(alpha[:,None]*chain(out.gradient),axis=0)+pg
    return value,grad,out.query_gradient,penalty

def objective(theta,data):
    theta=np.asarray(theta,dtype=float)
    if theta.shape!=((17,) if data.state==3 else (8,)) or not np.isfinite(theta).all():raise StatisticalUnresolved('Objective coordinate schema')
    bounds=np.vstack([BOUNDS,BOUNDS,[-2,2]]) if data.state==3 else BOUNDS
    if ((theta<bounds[:,0])|(theta>bounds[:,1])).any():raise StatisticalUnresolved('Objective bounds')
    a=data.alpha;t=data.observations[:,0]
    value,g,_,penalty=scalar(theta[:8],t,a)
    if data.state==3:
        residual=data.observations[:,1]-theta[16]*t
        v,gq,score,pq=scalar(theta[8:16],residual,a)
        gc=math.fsum(float(x*z*q) for x,z,q in zip(a,t,score))+.02*theta[16]
        value+=v+.01*theta[16]**2;g=np.r_[g,gq,gc];penalty+=pq+.01*theta[16]**2
    if not math.isfinite(value) or not np.isfinite(g).all():raise StatisticalUnresolved('Nonfinite objective')
    return float(value),ro(g),float(penalty)

def projected(theta,g,bounds):return np.asarray(theta)-np.clip(np.asarray(theta)-g,bounds[:,0],bounds[:,1])

class CountedObjective:
    def __init__(self,data):
        self.data=data;self.calls=0;self.rejected_requests=0;self.last=None;self.cached_final=False;self.attempted=None
    def __call__(self,theta):
        self.attempted=ro(theta)
        if self.calls>=200:
            self.rejected_requests+=1;raise StatisticalUnresolved('Hard200 objective budget')
        self.calls+=1
        value,g,penalty=objective(theta,self.data)
        self.last=(ro(theta),value,g,penalty)
        return value,g.copy()
    def final(self,theta):
        if self.last is not None and np.array_equal(self.last[0],theta):self.cached_final=True
        else:self(theta)
        return self.last

def fit_measure(y,w,p):
    start=time.perf_counter();records=[];blocks=[];meta={}
    # Preserve supplied arrays even when statistical admission rejects.
    yy=array(y,2);ww=array(w,1);pp=array(p,1)
    try:
        yy,ww,pp,prepared,meta=prepare(yy,ww,pp)
        with threadpool_limits(limits=1):
            for data in prepared:
                theta=np.r_[INITIAL,INITIAL,0.] if data.state==3 else INITIAL.copy()
                bounds=np.vstack([BOUNDS,BOUNDS,[-2,2]]) if data.state==3 else BOUNDS
                counter=CountedObjective(data)
                record={'state':data.state,'calls':0,'rejected_requests':0,'donors':len(data.ids),'neff':data.neff,'alpha_drift':data.alpha_drift}
                records.append(record)
                try:
                    result=minimize(counter,theta,jac=True,method='L-BFGS-B',bounds=bounds,
                      options={'maxiter':100,'maxfun':200,'maxls':20,'ftol':1e-10,'gtol':1e-6})
                    last,value,g,penalty=counter.final(result.x)
                    pg=projected(last,g,bounds);norm=float(np.max(np.abs(pg)))
                    record.update(success=bool(result.success),message=str(result.message),iterations=int(result.nit),
                      objective=value,penalty=penalty,projected_gradient=norm,
                      active_lower=np.flatnonzero(last==bounds[:,0]).tolist(),active_upper=np.flatnonzero(last==bounds[:,1]).tolist())
                    if not result.success or norm>1e-6:raise StatisticalUnresolved('Solver success/stationarity required')
                    physical_jacobian=math.fsum(float(a*(sum(np.log(data.scales))+sum(np.log(yy[i,j]) for j in ([0,1] if data.state==3 else [0 if data.state==1 else 1])))) for a,i in zip(data.alpha,data.ids))
                    record['physical_nll']=value-penalty+physical_jacobian
                    blocks.append((data.state,ro(last),data.means,data.scales))
                except (StatisticalUnresolved,BatchDomainError,FloatingPointError,OverflowError) as exc:
                    record['termination_reason']=type(exc).__name__+': '+str(exc)
                    raise
                finally:
                    record.update(calls=counter.calls,rejected_requests=counter.rejected_requests,cached_final=counter.cached_final,
                      last_attempted=None if counter.attempted is None else counter.attempted.tolist())
        status='RESOLVED_SYNTHETIC_ONLY'
    except (StatisticalUnresolved,BatchDomainError,FloatingPointError,OverflowError) as exc:
        status='UNRESOLVED';blocks=[];meta['error']=type(exc).__name__+': '+str(exc)
    meta.update(attempts=records,elapsed_seconds=time.perf_counter()-start,solver_count=len(records),zones_published=0,fallback_activated=False)
    return FitResult(status,tuple(blocks),meta,ro(yy),ro(ww),ro(pp))
