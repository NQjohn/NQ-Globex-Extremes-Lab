"""Small supervised temporal filters with a fixed scrambled-adjacency control."""
import hashlib,json
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from src.models.sequence_analogue_v32 import sequence
from src.models.distribution_forest_v15 import coverage_embedding
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.models.coverage_policy_v35 import action_zones

PARAMETERS=722;PERMUTATION=np.array([0,2,4,1,3,5]);SEED=271828


def unpack(theta):
    theta=np.asarray(theta,dtype=float)
    if theta.shape!=(PARAMETERS,):raise ValueError('Frozen722 parameter architecture')
    return theta[:16].reshape(2,2,4),theta[16:18],theta[18:658].reshape(10,64),theta[658:]


def windows(x):return np.stack([x[:,:5,:],x[:,1:,:]],axis=2)


def logits(theta,x):
    conv,bias,head,intercept=unpack(theta)
    hidden=np.tanh(np.einsum('ntkc,fkc->ntf',windows(x),conv)+bias)
    return hidden.reshape(len(x),10)@head+intercept


def loss_gradient(theta,x,rewards):
    """Sum64 binary log-loss per session; ridge10 on weights, not biases."""
    conv,bias,head,intercept=unpack(theta);n=len(x);patch=windows(x)
    hidden=np.tanh(np.einsum('ntkc,fkc->ntf',patch,conv)+bias)
    flat=hidden.reshape(n,10);z=flat@head+intercept
    loss=np.sum(np.logaddexp(0,z)-rewards*z)/n+5*(np.sum(conv*conv)+np.sum(head*head))/n
    error=(expit(z)-rewards)/n
    gh=flat.T@error+10*head/n;gb=error.sum(axis=0)
    back=(error@head.T).reshape(n,5,2)*(1-hidden*hidden)
    gc=np.einsum('ntf,ntkc->fkc',back,patch)+10*conv/n
    gcb=back.sum(axis=(0,1))
    gradient=np.concatenate([gc.ravel(),gcb,gh.ravel(),gb])
    return float(loss),gradient


def initial_parameters(rewards):
    rng=np.random.default_rng(SEED)
    conv=rng.normal(0,.05,size=16);head=rng.normal(0,.05,size=640)
    p=(rewards.sum(axis=0)+1)/(len(rewards)+2)
    return np.r_[conv,np.zeros(2),head,np.log(p/(1-p))]


class TemporalCoverageRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','chronological','permuted'):raise ValueError('Unknown frozen temporal method')
        super().__init__(columns,'scott');self.kind=kind;self.fits={}

    def prepare(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for previous in self.fits.values():
            if previous['meta']['temporal_fit_cutoff']>current['cutoff']:raise ValueError('Backward query')
        old=self.fits.get(width_model)
        if old is not None and old['month']==current['session'][:7]:return old
        library=np.array([sequence(r) for r in history]);complete=np.isfinite(library).all(axis=(1,2))
        rows=[r for r,ok in zip(history,complete) if ok];x=library[complete]
        meta=dict(temporal_method=self.kind,temporal_parameter_count=PARAMETERS,
            temporal_complete_training_sequences=len(rows),temporal_fit_cutoff=current['cutoff'],
            temporal_fit_latest_end=max((r['end'] for r in rows),default=None),
            temporal_training_sessions_sha256=hashlib.sha256(json.dumps([r['session'] for r in rows],separators=(',',':')).encode()).hexdigest(),
            temporal_optimizer_success=False,temporal_optimizer_status=None,
            temporal_optimizer_iterations=0,temporal_optimizer_function_evaluations=0,
            temporal_parameters_finite=False,temporal_nonconverged_parameters_usable=False,
            temporal_is_density=False,temporal_score_is_calibrated=False)
        fit=dict(month=current['session'][:7],meta=meta,theta=None,
            reason='insufficient_complete_training_sequences')
        if len(rows)>=180:
            raw=x.reshape(-1,4);median=np.median(raw,axis=0)
            iqr=np.quantile(raw,.75,axis=0)-np.quantile(raw,.25,axis=0)
            scale=np.where(iqr>1e-6,iqr,1.)
            x=(x-median)/scale
            if self.kind=='permuted':x=x[:,PERMUTATION,:]
            reward=coverage_embedding(rows)[:,0:64] if width_model=='W1' else coverage_embedding(rows)[:,64:128]
            meta.update(temporal_channel_median=median.tolist(),temporal_channel_scale=scale.tolist())
            fit.update(median=median,scale=scale)
            try:
                result=minimize(loss_gradient,initial_parameters(reward),args=(x,reward),jac=True,
                    method='L-BFGS-B',options=dict(maxiter=200,ftol=1e-9,gtol=1e-6,maxls=20))
                if np.isfinite(result.x).all():value,gradient=loss_gradient(result.x,x,reward)
                else:value,gradient=float('nan'),np.array([float('nan')])
                finite=bool(np.isfinite(result.x).all() and np.isfinite(value) and np.isfinite(gradient).all())
                meta.update(temporal_optimizer_success=bool(result.success),temporal_optimizer_status=int(result.status),
                    temporal_optimizer_iterations=int(result.nit),temporal_optimizer_function_evaluations=int(result.nfev),
                    temporal_optimizer_message=str(result.message),temporal_optimizer_objective=float(value) if np.isfinite(value) else None,
                    temporal_parameters_finite=finite,temporal_nonconverged_parameters_usable=finite and not bool(result.success))
                fit.update(theta=np.asarray(result.x) if finite else None,reason=None if finite else 'nonfinite_optimizer_parameters')
            except (ValueError,FloatingPointError,RuntimeError) as error:
                meta['temporal_optimizer_error_type']=type(error).__name__
                fit['reason']='optimizer_exception'
        self.fits[width_model]=fit
        return fit

    def scores(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        if width_model not in ('W1','W2'):raise ValueError('Frozen caps only')
        # Prepare the exact baseline on EVERY valid publication before any CNN
        # fit or completeness fallback. Its closed labels cannot enter the CNN.
        reference=super().forecast(history,current,width_model)
        for fit in self.fits.values():
            if fit['meta']['temporal_fit_cutoff']>current['cutoff']:raise ValueError('Backward query')
        fit=self.prepare(history,current,width_model);q=sequence(current)
        complete=bool(np.isfinite(q).all());reason=fit['reason']
        if not complete:reason='incomplete_current_sequence'
        meta={**fit['meta'],'temporal_query_complete':complete,
            'temporal_fallback':reason is not None,'temporal_fallback_reason':reason}
        if reason is not None:return None,meta,reference
        x=((q-fit['median'])/fit['scale'])[None,:,:]
        if self.kind=='permuted':x=x[:,PERMUTATION,:]
        scores=expit(logits(fit['theta'],x)[0])
        if not np.isfinite(scores).all():
            return None,{**meta,'temporal_fallback':True,'temporal_fallback_reason':'nonfinite_query_scores'},reference
        return scores,meta,reference

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        if self.kind=='baseline':
            result=super().forecast(history,current,width_model)
            return {**result,'metadata':{**result['metadata'],'temporal_method':'baseline','temporal_fallback':False}}
        scores,meta,reference=self.scores(history,current,width_model)
        if scores is None:
            return {**reference,'metadata':{**reference['metadata'],**meta,'fallback':True}}
        action=int(np.argmax(scores));hz,lz,cap=action_zones(current,width_model,action)
        return dict(hod_zone=hz,lod_zone=lz,width_cap=cap,state_probabilities=None,predictive_rectangle_mass=None,
            metadata={**meta,'fallback':False,'training_samples':meta['temporal_complete_training_sequences'],
                'training_latest_end':meta['temporal_fit_latest_end'],'model_fit_cutoff':meta['temporal_fit_cutoff'],
                'calibration_samples':0,'temporal_selected_action':action,'temporal_selected_score':float(scores[action]),
                'temporal_scores':scores.tolist(),'mass_is_calibrated':False})
