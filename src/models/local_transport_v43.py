"""State-preserving local LOO log-positive transport of original022scenarios."""
import hashlib,json
import numpy as np
from src.models.extension_distributions import MonthlyDistribution,target_pairs,states
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

COVARIATES=('high_barrier_atr','low_barrier_atr','log_atr_anchor')


def physical_geometry(rows):
    values=[]
    for r in rows:
        h,l=r['observed'];a=r['anchor'];atr=r['atr']
        if not np.isfinite([h,l,a,atr]).all() or a<=0 or atr<=0 or not l<=a<=h:
            raise ValueError('Finite known local-transport geometry required')
        values.append([(h-a)/atr,(a-l)/atr,np.log(atr/a)])
    return np.array(values,dtype=float)


def _ridge_moments(x,z,weights):
    x=np.asarray(x,dtype=float);z=np.asarray(z,dtype=float);w=np.asarray(weights,dtype=float)
    if z.ndim==1:z=z[:,None]
    if x.ndim!=2 or x.shape[1]!=3 or len(x)!=len(z) or w.shape!=(len(x),):raise ValueError('Invalid local ridge design')
    if not all(np.isfinite(a).all() for a in [x,z,w]) or (w<0).any() or w.sum()<=0:
        raise FloatingPointError('Invalid local ridge values')
    u=w/w.sum()
    return dict(u=u,sum_squares=float(np.sum(u*u)),mean_x=np.sum(u[:,None]*x,axis=0),
        mean_z=np.sum(u[:,None]*z,axis=0),xx=x.T@(u[:,None]*x),xz=x.T@(u[:,None]*z),z=z)


def loo_ridge_slope(x,z,weights,excluded,moments=None):
    """Weighted OTHER-row ridge with unpenalized intercept, neff_other scale.

    Guard uses this frozen rank-deletion order: normalize full group once,
    remaining=1-u_i, square=sum(u*u)-u_i*u_i, neff=remaining**2/square.
    Compare that computed value directly with20; no tunable tolerance.
    """
    x=np.asarray(x,dtype=float);z=np.asarray(z,dtype=float)
    if z.ndim==1:z=z[:,None]
    m=_ridge_moments(x,z,weights) if moments is None else moments
    ui=m['u'][excluded];remaining=1-ui;square=m['sum_squares']-ui*ui
    if remaining<=0 or square<=0:return np.zeros((3,z.shape[1])),0.,False
    neff=float(remaining*remaining/square)
    if neff<20:return np.zeros((3,z.shape[1])),neff,False
    mx=(m['mean_x']-ui*x[excluded])/remaining;mz=(m['mean_z']-ui*z[excluded])/remaining
    covariance_x=(m['xx']-ui*np.outer(x[excluded],x[excluded]))/remaining-np.outer(mx,mx)
    covariance_x=(covariance_x+covariance_x.T)*.5
    covariance_xz=(m['xz']-ui*np.outer(x[excluded],z[excluded]))/remaining-np.outer(mx,mz)
    slope=np.linalg.solve(neff*covariance_x+10*np.eye(3),neff*covariance_xz)
    if not np.isfinite(slope).all():raise FloatingPointError('Nonfinite local ridge slope')
    return slope,neff,True


def transport_positive_support(y,weights,x,x_query,publication=None):
    original=np.asarray(y,dtype=float);w=np.asarray(weights,dtype=float);x=np.asarray(x,dtype=float)
    q=np.asarray(x_query,dtype=float)
    if original.shape!=(len(w),2) or x.shape!=(len(w),3) or q.shape!=(3,):raise ValueError('Support geometry alignment required')
    if not all(np.isfinite(a).all() for a in [original,w,x,q]) or (original<0).any() or (w<0).any():
        raise ValueError('Finite original support and geometry required')
    adjusted=original.copy();source_state=states(original);diagnostics={}
    for state in [1,2,3]:
        ids=np.flatnonzero((source_state==state)&(w>0));axes=[j for j in [0,1] if state&(1<<j)]
        info=dict(positive_weight_rows=len(ids),active_axes=axes,eligible_rows=0,sparse_rows=0,attempted_rows=0,
            counter_scope='attempted_rows_before_state_fallback',
            adjusted_rows=0,min_other_neff=None,max_other_neff=None,identity_fallback_reason=None)
        diagnostics[str(state)]=info
        if not len(ids):continue
        sx=x[ids];sz=np.log(original[np.ix_(ids,axes)]);sw=w[ids]
        other_neff=[]
        try:
            moments=_ridge_moments(sx,sz,sw)
            for local_i,global_i in enumerate(ids):
                info['attempted_rows']+=1
                slope,neff,eligible=loo_ridge_slope(sx,sz,sw,local_i,moments)
                other_neff.append(neff)
                if not eligible:info['sparse_rows']+=1;continue
                info['eligible_rows']+=1;shift=(q-sx[local_i])@slope
                if not np.isfinite(shift).all():raise FloatingPointError('Nonfinite local shift')
                if np.all(shift==0):continue
                transformed=sz[local_i]+shift
                with np.errstate(over='raise',invalid='raise',under='ignore'):
                    values=np.exp(transformed)
                if not np.isfinite(values).all() or (values<=1e-9).any():raise FloatingPointError('Changed numerical extension state')
                # Finiteness alone is insufficient for Scott's squared moments.
                # These float-domain guards are not learned magnitude caps.
                with np.errstate(over='raise',invalid='raise'):
                    squared=values*values
                    if publication is not None:
                        for axis,value in zip(axes,values):
                            projected=(publication['observed'][axis]+(1 if axis==0 else -1)*value*publication['atr'])
                            if not np.isfinite(projected):raise FloatingPointError('Unsafe numerical price projection')
                if not np.isfinite(squared).all():raise FloatingPointError('Unsafe numerical second moment')
                adjusted[global_i,axes]=values
            if not np.array_equal(states(adjusted[ids]),source_state[ids]):raise FloatingPointError('Changed numerical extension state')
        except (FloatingPointError,np.linalg.LinAlgError) as error:
            adjusted[ids]=original[ids]
            info['identity_fallback_reason']=type(error).__name__+': '+str(error)
        info['min_other_neff']=float(min(other_neff)) if other_neff else None
        info['max_other_neff']=float(max(other_neff)) if other_neff else None
        info['adjusted_rows']=int(np.any(adjusted[ids]!=original[ids],axis=1).sum())
    assert np.array_equal(states(adjusted),source_state)
    assert np.array_equal(adjusted[w==0],original[w==0])
    positive=original>1e-9
    log_shift=float(np.max(np.abs(np.log(adjusted[positive])-np.log(original[positive])))) if positive.any() else 0.
    displacement=float(np.max(np.abs(adjusted-original))) if len(adjusted) else 0.
    outside=bool(np.any((q<x.min(axis=0))|(q>x.max(axis=0))))
    return adjusted,dict(state_diagnostics=diagnostics,adjusted_rows=int(np.any(adjusted!=original,axis=1).sum()),
        max_abs_log_shift=log_shift,max_abs_displacement_atr=displacement,query_outside_support_range=outside)


class LocalTransportDistribution:
    def __init__(self,columns,kind):
        if kind not in ('zero','loo'):raise ValueError('Unknown frozen local transport')
        self.kind=kind;self.base=MonthlyDistribution(columns,'leaf_forest',manage_threads=False);self.last_cut=None

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        if self.last_cut is not None and self.last_cut>current['cutoff']:raise ValueError('Backward query')
        self.last_cut=current['cutoff'];refit=len(history)>=180 and self.base.month!=current['session'][:7]
        y,w,p,base_meta=self.base.samples(history,current,min_train)
        info=dict(local_transport_kind=self.kind,local_transport_covariates=list(COVARIATES),
            local_transport_original_neff=float(1/np.sum(w*w)),local_transport_below180_fallback=len(history)<180,
            local_transport_adjusted_rows=0,local_transport_state_diagnostics={},
            local_transport_state_probabilities_unchanged=True,local_transport_max_abs_log_shift=0.,
            local_transport_max_abs_displacement_atr=0.,local_transport_query_outside_support_range=None)
        if len(history)<180:return y,w,p,{**base_meta,**info}
        if refit:
            self.support_rows=[{**r,'observed':list(r['observed'])} for r in history]
            self.support_sessions=[r['session'] for r in self.support_rows]
            assert np.array_equal(target_pairs(self.support_rows),y),'Original monthly support identity changed'
            raw=physical_geometry(self.support_rows);self.median=np.median(raw,axis=0)
            iqr=np.quantile(raw,.75,axis=0)-np.quantile(raw,.25,axis=0)
            self.scale=np.where(iqr<1e-6,1.,iqr);self.x=(raw-self.median)/self.scale
        assert len(self.x)==len(y)==len(self.support_rows)
        info.update(local_transport_support_count=len(y),
            local_transport_support_sessions_sha256=hashlib.sha256(json.dumps(self.support_sessions,separators=(',',':')).encode()).hexdigest(),
            local_transport_fit_cutoff=base_meta['model_fit_cutoff'],local_transport_latest_end=base_meta['training_latest_end'],
            local_transport_covariate_median=self.median.tolist(),local_transport_covariate_scale=self.scale.tolist())
        query=(physical_geometry([current])[0]-self.median)/self.scale
        info['local_transport_query_outside_support_range']=bool(np.any((query<self.x.min(axis=0))|(query>self.x.max(axis=0))))
        if self.kind=='zero':return y,w,p,{**base_meta,**info}
        adjusted,diagnostics=transport_positive_support(y,w,self.x,query,publication=current)
        info.update(local_transport_state_diagnostics=diagnostics['state_diagnostics'],local_transport_adjusted_rows=diagnostics['adjusted_rows'],
            local_transport_max_abs_log_shift=diagnostics['max_abs_log_shift'],
            local_transport_max_abs_displacement_atr=diagnostics['max_abs_displacement_atr'],
            local_transport_query_outside_support_range=diagnostics['query_outside_support_range'])
        assert np.array_equal(states(adjusted),states(y))
        return adjusted,w,p,{**base_meta,**info}


class LocalTransportRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','zero','loo'):raise ValueError('Unknown frozen local transport')
        super().__init__(columns,'scott');self.kind=kind
        if kind!='baseline':self.model=LocalTransportDistribution(columns,kind)

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        result=super().forecast(history,current,width_model)
        meta={**result['metadata'],'local_transport_kind':self.kind}
        if self.kind=='baseline':
            meta.update(local_transport_max_abs_log_shift=0.,local_transport_max_abs_displacement_atr=0.,
                local_transport_query_outside_support_range=None)
        return {**result,'metadata':meta}
