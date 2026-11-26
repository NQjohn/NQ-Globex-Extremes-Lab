"""Closed archived-forecast state calibration, preserving original paired support."""
from dataclasses import dataclass
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import logsumexp
from src.models.extension_distributions import MonthlyDistribution,states
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

ROOT=Path(__file__).resolve().parents[2];EPSILON=1e-12
ARCHIVE='data/processed/state_probability_archive_v40.json'


def stamp(value):
    result=pd.Timestamp(value)
    if result.tzinfo is None:raise ValueError('Aware archive timestamps required')
    return result


def log_design(probabilities,kind):
    p=np.atleast_2d(np.asarray(probabilities,dtype=float))
    if p.shape[1]!=4 or not np.isfinite(p).all() or (p<0).any() or not np.allclose(p.sum(axis=1),1,rtol=0,atol=1e-9):
        raise ValueError('Four normalized state probabilities required')
    lp=np.log(np.maximum(p,EPSILON))
    if kind=='bias':x=np.ones((len(p),1))
    elif kind=='matrix':x=np.column_stack([np.ones(len(p)),lp])
    else:raise ValueError('Unknown frozen state calibration')
    return lp,x


def calibrated_probabilities(probabilities,theta,kind):
    lp,x=log_design(probabilities,kind);beta=np.asarray(theta).reshape(x.shape[1],3)
    z=lp.copy();z[:,:3]+=x@beta
    return np.exp(z-logsumexp(z,axis=1,keepdims=True))


def loss_gradient(theta,probabilities,truth,kind):
    lp,x=log_design(probabilities,kind);beta=np.asarray(theta).reshape(x.shape[1],3)
    truth=np.asarray(truth,dtype=int);n=len(lp)
    if truth.shape!=(n,) or (truth<0).any() or (truth>3).any():raise ValueError('Four closed realized states required')
    z=lp.copy();z[:,:3]+=x@beta;logq=z-logsumexp(z,axis=1,keepdims=True)
    loss=(-logq[np.arange(n),truth].sum()+5*np.sum(beta*beta))/n
    error=np.exp(logq);error[np.arange(n),truth]-=1
    gradient=(x.T@error[:,:3]+10*beta)/n
    return float(loss),gradient.ravel()


def reweight_states(y,weights,requested):
    state=states(y);w=np.asarray(weights,dtype=float)
    p=np.bincount(state,weights=w,minlength=4);supported=p>0
    q=np.asarray(requested,dtype=float)
    if q.shape!=(4,) or not np.isfinite(q).all() or (q<0).any():raise FloatingPointError('Invalid calibrated mass')
    removed=float(q[~supported].sum());projected=np.where(supported,q,0.)
    if projected.sum()<=0:raise FloatingPointError('No supported calibrated mass')
    projected/=projected.sum()
    conditional=np.divide(w,p[state],out=np.zeros_like(w),where=p[state]>0)
    updated=conditional*projected[state]
    updated/=updated.sum()
    return updated,p,projected,supported,removed


@dataclass(frozen=True)
class ArchivedForecast:
    raw:dict
    end:pd.Timestamp
    label_available_at:pd.Timestamp

    def closed_state(self,cutoff):
        if self.end>cutoff or self.label_available_at>cutoff:raise ValueError('Unclosed archive state')
        # Outcome/certification are opaque until both closure checks pass.
        if not self.raw.get('state_certifiable'):return None
        truth=self.raw.get('realized_state')
        if truth is None:return None
        if truth not in (0,1,2,3):raise ValueError('Invalid closed archive state')
        return int(truth)


class StateCalibrationDistribution:
    def __init__(self,columns,kind,archive_path=None,archive_rows=None):
        if kind not in ('bias','matrix'):raise ValueError('Unknown frozen state calibration')
        self.kind=kind;self.base=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)
        self.cache=None;self.last_cut=None
        if archive_rows is None:
            filename=Path(archive_path or ARCHIVE)
            if not filename.is_absolute():filename=ROOT/filename
            raw=filename.read_bytes();archive_rows=json.loads(raw)
            name=str(filename.relative_to(ROOT)).replace('\\','/') if filename.is_relative_to(ROOT) else str(filename)
        else:
            raw=json.dumps(archive_rows,sort_keys=True,default=str).encode();name='injected_archive_rows'
        self.archive_sha256=hashlib.sha256(raw).hexdigest()
        self.state_source_manifest=[dict(file=name,sha256=self.archive_sha256)]
        self.records=[];seen=set()
        for row in archive_rows:
            if row['mode']!='midnight' or row['session']>='2025-01-01':raise ValueError('Final reserve or wrong archive mode')
            if row['session'] in seen:raise ValueError('Duplicate archive publication')
            seen.add(row['session']);cut=stamp(row['cutoff']);end=stamp(row['end'])
            available=stamp(row['label_available_at'])
            if end<=cut or available<end:raise ValueError('Invalid archive chronology')
            self.records.append(ArchivedForecast(dict(row),end,available))
        self.records.sort(key=lambda r:(r.raw['session'],r.raw['cutoff']))

    def closed_candidates(self,cutoff):
        result=[]
        for record in self.records:
            if record.end>cutoff or record.label_available_at>cutoff:continue
            row=record.raw
            if not row.get('forecast_available'):continue
            publication=stamp(row['cutoff'])
            if stamp(row['forecast_available_at'])>publication:raise ValueError('Unavailable source forecast')
            for key in ['feature_source_latest','training_latest_end','model_fit_cutoff']:
                if row.get(key) is not None and stamp(row[key])>publication:raise ValueError('Future archive source lineage')
            truth=record.closed_state(cutoff)
            if truth is None:continue
            p=np.asarray(row['state_probabilities'],dtype=float);log_design(p,self.kind)
            result.append((record,p,truth))
        return result[-252:]

    def fit_calibrator(self,current):
        month=current['session'][:7]
        if self.cache is not None and self.cache['month']==month:return self.cache
        past=self.closed_candidates(current['cutoff']);n=len(past);dimensions=1 if self.kind=='bias' else 5
        meta=dict(state_calibration_kind=self.kind,state_calibration_parameter_count=dimensions*3,
            state_calibration_samples=n,state_calibration_fit_cutoff=current['cutoff'],
            state_calibration_latest_end=max((r.end for r,p,y in past),default=None),
            state_calibration_sessions_sha256=hashlib.sha256(json.dumps([r.raw['session'] for r,p,y in past],separators=(',',':')).encode()).hexdigest(),
            state_archive_sha256=self.archive_sha256,state_calibration_log_epsilon=EPSILON,
            state_calibration_optimizer_success=False,state_calibration_optimizer_status=None,
            state_calibration_optimizer_iterations=0,state_calibration_optimizer_function_evaluations=0,
            state_calibration_parameters_finite=False,state_calibration_nonconverged_parameters_usable=False,
            state_calibration_forecast_receipts_certified=False)
        fit=dict(month=month,beta=None,meta=meta,reason='insufficient_closed_forecasts')
        if n>=60:
            p=np.array([p for r,p,y in past]);truth=np.array([y for r,p,y in past])
            meta['state_calibration_training_zero_true_probability']=int(np.sum(p[np.arange(n),truth]<=0))
            try:
                result=minimize(loss_gradient,np.zeros(dimensions*3),args=(p,truth,self.kind),jac=True,
                    method='L-BFGS-B',options=dict(maxiter=2000,ftol=1e-12,gtol=1e-8,maxls=20))
                if np.isfinite(result.x).all():value,gradient=loss_gradient(result.x,p,truth,self.kind)
                else:value,gradient=float('nan'),np.array([float('nan')])
                finite=bool(np.isfinite(result.x).all() and np.isfinite(value) and np.isfinite(gradient).all())
                meta.update(state_calibration_optimizer_success=bool(result.success),state_calibration_optimizer_status=int(result.status),
                    state_calibration_optimizer_iterations=int(result.nit),state_calibration_optimizer_function_evaluations=int(result.nfev),
                    state_calibration_optimizer_message=str(result.message),state_calibration_optimizer_objective=float(value) if np.isfinite(value) else None,
                    state_calibration_gradient_inf_norm=float(np.max(np.abs(gradient))) if finite else None,
                    state_calibration_parameters_finite=finite,state_calibration_nonconverged_parameters_usable=finite and not bool(result.success))
                fit.update(beta=np.asarray(result.x) if finite else None,reason=None if finite else 'nonfinite_calibration_parameters')
            except (ValueError,FloatingPointError,RuntimeError) as error:
                meta['state_calibration_optimizer_error_type']=type(error).__name__;fit['reason']='calibration_optimizer_exception'
        self.cache=fit
        return fit

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        if self.last_cut is not None and self.last_cut>current['cutoff']:raise ValueError('Backward query')
        self.last_cut=current['cutoff']
        y,w,p,base_meta=self.base.samples(history,current,min_train)
        fit=self.fit_calibrator(current);reason=fit['reason'];requested=np.asarray(p).copy()
        if reason is None:requested=calibrated_probabilities(p,fit['beta'],self.kind)[0]
        try:
            updated,raw,projected,supported,removed=reweight_states(y,w,requested)
        except FloatingPointError:
            reason='no_supported_calibrated_mass';updated=np.asarray(w).copy();raw=np.asarray(p).copy()
            projected=raw.copy();supported=raw>0;removed=float(requested[~supported].sum())
        if reason is not None:
            # Cold/error fallback is the original mass exactly, not log-clipped.
            updated=np.asarray(w).copy();projected=np.asarray(p).copy()
        probabilities=np.bincount(states(y),weights=updated,minlength=4)
        meta={**base_meta,**fit['meta'],'calibration_samples':fit['meta']['state_calibration_samples'],
            'state_calibration_fallback':reason is not None,'state_calibration_fallback_reason':reason,
            'state_calibration_beta':fit['beta'].tolist() if fit['beta'] is not None else None,
            'state_calibration_base_probabilities':np.asarray(p).tolist(),
            'state_calibration_unprojected_probabilities':requested.tolist(),
            'state_calibration_projected_probabilities':projected.tolist(),
            'state_calibration_supported_states':supported.tolist(),'state_calibration_removed_mass':removed,
            'state_calibration_mass_is_guaranteed_calibrated':False}
        return y,updated,probabilities,meta


class StateCalibrationRectangle(SmoothRectangle):
    def __init__(self,columns,kind,archive_path=None,archive_rows=None):
        if kind not in ('baseline','bias','matrix'):raise ValueError('Unknown frozen state calibration')
        super().__init__(columns,'scott');self.kind=kind
        if kind!='baseline':
            self.model=StateCalibrationDistribution(columns,kind,archive_path,archive_rows)
            self.state_source_manifest=self.model.state_source_manifest
            self.state_archive_sha256=self.model.archive_sha256

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        result=super().forecast(history,current,width_model)
        return {**result,'metadata':{**result['metadata'],'state_calibration_kind':self.kind}}
