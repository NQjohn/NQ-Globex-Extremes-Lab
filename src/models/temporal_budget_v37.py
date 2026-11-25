"""Frozen2000-iteration numerical follow-up; v36 remains unchanged."""
import hashlib,json
import numpy as np
from scipy.optimize import minimize
from src.models.temporal_coverage_v36 import (TemporalCoverageRectangle,PARAMETERS,PERMUTATION,
    sequence,coverage_embedding,JointDensityDistribution,loss_gradient,initial_parameters)

REFERENCE='EXP-20261125-044'
V36_SHA256='1bbd28b80d967e2cadc65bc81cc5a83af2d431e09e872c7b2a41b92070ddd92b'


class TemporalBudgetRectangle(TemporalCoverageRectangle):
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
                    method='L-BFGS-B',options=dict(maxiter=2000,ftol=1e-9,gtol=1e-6,maxls=20))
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
        meta.update(temporal_optimizer_budget=2000,temporal_budget_reference_experiment=REFERENCE,
            temporal_budget_source_v36_sha256=V36_SHA256)
        self.fits[width_model]=fit
        return fit
