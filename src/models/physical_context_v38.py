"""914parameter temporal coverage model with matched physical skip inputs."""
import hashlib,json
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from src.models.temporal_budget_v37 import TemporalBudgetRectangle
from src.models.temporal_coverage_v36 import windows,initial_parameters
from src.models.sequence_analogue_v32 import sequence
from src.models.distribution_forest_v15 import coverage_embedding
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.prediction.zones import width

PARAMETERS=914;FIELDS=('span_atr','high_barrier_atr','low_barrier_atr')


def geometry(row,width_model):
    h,l=row['observed'];a=row['anchor'];atr=row['atr']
    if not np.isfinite([h,l,a,atr]).all() or atr<=0 or not l<=a<=h:
        raise ValueError('Invalid known physical publication context')
    span=np.floor(width(width_model,a)*4)/4
    return np.array([span/atr,(h-a)/atr,(a-l)/atr])


def unpack(theta):
    theta=np.asarray(theta,dtype=float)
    if theta.shape!=(PARAMETERS,):raise ValueError('Frozen914 parameter architecture')
    return theta[:16].reshape(2,2,4),theta[16:18],theta[18:850].reshape(13,64),theta[850:]


def initial_context_parameters(rewards):
    old=initial_parameters(rewards)
    return np.r_[old[:658],np.zeros(192),old[658:]]


def logits(theta,x,skip):
    conv,bias,head,intercept=unpack(theta)
    hidden=np.tanh(np.einsum('ntkc,fkc->ntf',windows(x),conv)+bias)
    design=np.column_stack([hidden.reshape(len(x),10),skip])
    return design@head+intercept


def loss_gradient(theta,x,skip,rewards):
    conv,bias,head,intercept=unpack(theta);n=len(x);patch=windows(x)
    hidden=np.tanh(np.einsum('ntkc,fkc->ntf',patch,conv)+bias)
    design=np.column_stack([hidden.reshape(n,10),skip]);z=design@head+intercept
    loss=np.sum(np.logaddexp(0,z)-rewards*z)/n+5*(np.sum(conv*conv)+np.sum(head*head))/n
    error=(expit(z)-rewards)/n
    gh=design.T@error+10*head/n;gb=error.sum(axis=0)
    back=(error@head[:10].T).reshape(n,5,2)*(1-hidden*hidden)
    gc=np.einsum('ntf,ntkc->fkc',back,patch)+10*conv/n
    gcb=back.sum(axis=(0,1))
    return float(loss),np.r_[gc.ravel(),gcb,gh.ravel(),gb]


def masked_skip(values,median,scale,kind):
    standardized=(np.asarray(values)-median)/scale
    return np.zeros_like(standardized) if kind=='blank' else standardized


class PhysicalContextRectangle(TemporalBudgetRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','blank','physical'):raise ValueError('Unknown frozen physical context')
        super().__init__(columns,'baseline' if kind=='baseline' else 'chronological')
        self.geometry_kind=kind

    def prepare(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for previous in self.fits.values():
            if previous['meta']['temporal_fit_cutoff']>current['cutoff']:raise ValueError('Backward query')
        old=self.fits.get(width_model)
        if old is not None and old['month']==current['session'][:7]:return old
        library=np.array([sequence(r) for r in history]);complete=np.isfinite(library).all(axis=(1,2))
        rows=[r for r,ok in zip(history,complete) if ok];x=library[complete]
        meta=dict(temporal_method='chronological',temporal_parameter_count=PARAMETERS,
            temporal_complete_training_sequences=len(rows),temporal_fit_cutoff=current['cutoff'],
            temporal_fit_latest_end=max((r['end'] for r in rows),default=None),
            temporal_training_sessions_sha256=hashlib.sha256(json.dumps([r['session'] for r in rows],separators=(',',':')).encode()).hexdigest(),
            temporal_optimizer_success=False,temporal_optimizer_status=None,
            temporal_optimizer_iterations=0,temporal_optimizer_function_evaluations=0,
            temporal_parameters_finite=False,temporal_nonconverged_parameters_usable=False,
            temporal_is_density=False,temporal_score_is_calibrated=False,temporal_optimizer_budget=2000,
            physical_context_mode=self.geometry_kind,physical_context_fields=list(FIELDS),
            physical_context_extra_weights_initialized_zero=True)
        fit=dict(month=current['session'][:7],meta=meta,theta=None,reason='insufficient_complete_training_sequences')
        if len(rows)>=180:
            raw=x.reshape(-1,4);median=np.median(raw,axis=0)
            iqr=np.quantile(raw,.75,axis=0)-np.quantile(raw,.25,axis=0);scale=np.where(iqr>1e-6,iqr,1.)
            values=np.array([geometry(r,width_model) for r in rows])
            skip_median=np.median(values,axis=0)
            skip_iqr=np.quantile(values,.75,axis=0)-np.quantile(values,.25,axis=0)
            skip_scale=np.where(skip_iqr>1e-6,skip_iqr,1.)
            x=(x-median)/scale;skip=masked_skip(values,skip_median,skip_scale,self.geometry_kind)
            reward=coverage_embedding(rows)[:,:64] if width_model=='W1' else coverage_embedding(rows)[:,64:]
            meta.update(temporal_channel_median=median.tolist(),temporal_channel_scale=scale.tolist(),
                physical_context_skip_median=skip_median.tolist(),physical_context_skip_scale=skip_scale.tolist())
            fit.update(median=median,scale=scale,skip_median=skip_median,skip_scale=skip_scale)
            try:
                result=minimize(loss_gradient,initial_context_parameters(reward),args=(x,skip,reward),jac=True,
                    method='L-BFGS-B',options=dict(maxiter=2000,ftol=1e-9,gtol=1e-6,maxls=20))
                if np.isfinite(result.x).all():value,gradient=loss_gradient(result.x,x,skip,reward)
                else:value,gradient=float('nan'),np.array([float('nan')])
                finite=bool(np.isfinite(result.x).all() and np.isfinite(value) and np.isfinite(gradient).all())
                meta.update(temporal_optimizer_success=bool(result.success),temporal_optimizer_status=int(result.status),
                    temporal_optimizer_iterations=int(result.nit),temporal_optimizer_function_evaluations=int(result.nfev),
                    temporal_optimizer_message=str(result.message),temporal_optimizer_objective=float(value) if np.isfinite(value) else None,
                    temporal_parameters_finite=finite,temporal_nonconverged_parameters_usable=finite and not bool(result.success))
                fit.update(theta=np.asarray(result.x) if finite else None,reason=None if finite else 'nonfinite_optimizer_parameters')
            except (ValueError,FloatingPointError,RuntimeError) as error:
                meta['temporal_optimizer_error_type']=type(error).__name__;fit['reason']='optimizer_exception'
        self.fits[width_model]=fit
        return fit

    def scores(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        if width_model not in ('W1','W2'):raise ValueError('Frozen caps only')
        reference=SmoothRectangle.forecast(self,history,current,width_model)
        for fit in self.fits.values():
            if fit['meta']['temporal_fit_cutoff']>current['cutoff']:raise ValueError('Backward query')
        fit=self.prepare(history,current,width_model);q=sequence(current)
        complete=bool(np.isfinite(q).all());reason=fit['reason']
        if not complete:reason='incomplete_current_sequence'
        meta={**fit['meta'],'temporal_query_complete':complete,
            'temporal_fallback':reason is not None,'temporal_fallback_reason':reason}
        if reason is not None:return None,meta,reference
        x=((q-fit['median'])/fit['scale'])[None,:,:]
        skip=masked_skip(geometry(current,width_model),fit['skip_median'],fit['skip_scale'],self.geometry_kind)[None,:]
        scores=expit(logits(fit['theta'],x,skip)[0])
        meta['physical_context_query_skip']=skip[0].tolist()
        if not np.isfinite(scores).all():
            return None,{**meta,'temporal_fallback':True,'temporal_fallback_reason':'nonfinite_query_scores'},reference
        return scores,meta,reference

    def forecast(self,history,current,width_model):
        result=super().forecast(history,current,width_model)
        return {**result,'metadata':{**result['metadata'],'physical_context_mode':self.geometry_kind}}
