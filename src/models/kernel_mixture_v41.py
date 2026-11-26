"""Exact two-source Scott KDE mixtures; each source keeps its own bandwidth."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.special import log_ndtr,logsumexp
from src.models.extension_distributions import MonthlyDistribution
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle,interval_mass
from src.prediction.zones import width

ROOT=Path(__file__).resolve().parents[2]
SOURCES=('022_deviations','027_native_compact')
ARCHIVE='data/processed/kernel_likelihood_archive_v41.json'
LOG_ZERO_SURROGATE=float(np.log(1e-12))


def kernel_bandwidth(y,w,atr):
    """Exact original Scott rule in the common current-publication ATR units."""
    y=np.asarray(y,dtype=float);w=np.asarray(w,dtype=float)
    neff=1/np.sum(w*w);center=np.sum(y*w[:,None],axis=0)
    std=np.sqrt(np.sum(w[:,None]*(y-center)**2,axis=0))
    return np.maximum(std*neff**(-1/6),.25/atr)


def mixed_log_density(y,w,bandwidth,realized_extensions):
    """Density relative to (delta0+Lebesgue+) squared, never floored.

    Zero source-state mass returns -inf. Positive coordinates use truncated
    Gaussian PDFs; zero coordinates select exact source atoms, not their PDF.
    """
    y=np.asarray(y,dtype=float);w=np.asarray(w,dtype=float);b=np.asarray(bandwidth,dtype=float)
    target=np.asarray(realized_extensions,dtype=float)
    if y.ndim!=2 or y.shape[1]!=2 or w.shape!=(len(y),) or b.shape!=(2,) or target.shape!=(2,):
        raise ValueError('Invalid paired kernel design')
    if not all(np.isfinite(a).all() for a in [y,w,b,target]) or (y<0).any() or (w<0).any() or (b<=0).any() or (target<0).any():
        raise ValueError('Finite nonnegative extensions and positive bandwidth required')
    if abs(w.sum()-1)>1e-9:raise ValueError('Normalized source weights required')
    # interval_mass applies this numerical floor independently to each source.
    b=np.maximum(b,1e-8)
    active=(w>0)&np.all((y<=1e-9)==(target[None,:]<=1e-9),axis=1)
    if not active.any():return float('-inf')
    terms=np.log(w[active]);centers=y[active]
    for j in range(2):
        if target[j]>1e-9:
            terms+=(-.5*((target[j]-centers[:,j])/b[j])**2-.5*np.log(2*np.pi)
                -np.log(b[j])-log_ndtr(centers[:,j]/b[j]))
    value=float(logsumexp(terms))
    if not np.isfinite(value):raise FloatingPointError('Numerical density failure is not structural zero')
    return value


def source_candidate_grid(y,w,current,width_model):
    cap=width(width_model,current['anchor']);span=np.floor(cap*4)/4;delta=span/current['atr'];starts=[]
    for j in range(2):
        order=np.argsort(y[:,j],kind='stable');values=y[order,j]
        cdf=np.cumsum(w[order]);cdf[-1]=1
        qs=np.interp(np.linspace(0,.95,24),cdf,values)
        starts.append(np.unique(np.r_[0,np.maximum(qs-delta*.5,0),np.maximum(qs-delta,0)]))
    h,l=current['observed'];atr=current['atr']
    h0=np.unique(np.maximum(np.round((h+starts[0]*atr)*4)/4,h))
    l1=np.unique(np.minimum(np.round((l-starts[1]*atr)*4)/4,l))
    return h0,l1,span,cap


def source_mass_grid(y,w,bandwidth,current,h0,l1,span):
    h,l=current['observed'];atr=current['atr'];delta=span/atr
    hm=interval_mass((h0-h)/atr,delta,y[:,0],bandwidth[0])
    lm=interval_mass((l-l1)/atr,delta,y[:,1],bandwidth[1])
    return (hm*w[None,:])@lm.T


def mixture_log_values(alpha,logs):
    values=np.asarray(logs,dtype=float)
    if values.ndim!=2 or values.shape[1]!=2 or not len(values) or np.isnan(values).any() or np.isposinf(values).any():
        raise ValueError('Two finite-or-minus-infinity source log densities required')
    if not 0<=alpha<=1:raise ValueError('Convex mixture weight required')
    if alpha==0:return values[:,1].copy()
    if alpha==1:return values[:,0].copy()
    return np.logaddexp(np.log(alpha)+values[:,0],np.log1p(-alpha)+values[:,1])


def stacking_objective(alpha,logs):
    values=np.asarray(logs,dtype=float);mixed=mixture_log_values(float(alpha),values)
    both_zero=np.isneginf(values).all(axis=1)
    # Common constant only for optimization; predictive density stays zero.
    mixed=np.where(both_zero,LOG_ZERO_SURROGATE,mixed)
    return float((-mixed.sum()+5*(alpha-.5)**2)/len(values))


def stacking_derivative(alpha,logs):
    values=np.asarray(logs,dtype=float);mixed=mixture_log_values(float(alpha),values)
    informative=~np.isneginf(values).all(axis=1)
    with np.errstate(over='ignore',invalid='ignore'):
        # At a forbidden zero-density endpoint, derivative has the inward sign.
        if alpha==0 and np.isneginf(values[informative,1]).any():return float('-inf')
        if alpha==1 and np.isneginf(values[informative,0]).any():return float('inf')
        ratio=np.exp(values[informative,0]-mixed[informative])-np.exp(values[informative,1]-mixed[informative])
    return float((-ratio.sum()+10*(alpha-.5))/len(values))


class LikelihoodArchive:
    def __init__(self,archive_path=None,archive_rows=None):
        if archive_rows is None:
            filename=Path(archive_path or ARCHIVE)
            if not filename.is_absolute():filename=ROOT/filename
            raw=filename.read_bytes();archive_rows=json.loads(raw);name=str(filename)
        else:raw=json.dumps(archive_rows,sort_keys=True,default=str).encode();name='injected_archive_rows'
        self.sha256=hashlib.sha256(raw).hexdigest();self.manifest=[dict(file=name,sha256=self.sha256)]
        self.rows=[];seen=set()
        for r in archive_rows:
            if r['mode']!='midnight' or r['session']>='2025-01-01':raise ValueError('Final reserve or wrong likelihood archive mode')
            if r['session'] in seen:raise ValueError('Duplicate source publication')
            seen.add(r['session']);end=pd.Timestamp(r['end']);cut=pd.Timestamp(r['cutoff']);label=pd.Timestamp(r['label_available_at'])
            if end.tzinfo is None or cut.tzinfo is None or label.tzinfo is None or end<=cut or label<end:
                raise ValueError('Invalid likelihood archive chronology')
            self.rows.append((dict(r),end,label))
        self.rows.sort(key=lambda item:(item[0]['session'],item[0]['cutoff']))

    def closed_pairs(self,cutoff):
        result=[]
        for r,end,label in self.rows:
            if end>cutoff or label>cutoff:continue
            if not r['target_certifiable']:continue
            sources=r['sources']
            if not all(sources[k]['forecast_available'] for k in SOURCES):continue
            publication=pd.Timestamp(r['cutoff'])
            if pd.Timestamp(r['forecast_available_at'])>publication:raise ValueError('Unavailable source forecasts')
            if r.get('feature_source_latest') is not None and pd.Timestamp(r['feature_source_latest'])>publication:
                raise ValueError('Future source features')
            logs=[]
            for key in SOURCES:
                source=sources[key]
                for field in ['training_latest_end','model_fit_cutoff','feature_source_latest']:
                    if source.get(field) is not None and pd.Timestamp(source[field])>publication:raise ValueError('Future source fit')
                value=source['log_density_at_truth']
                if source['log_density_is_zero']:
                    if value is not None:raise ValueError('Structural-zero archive representation')
                    logs.append(float('-inf'))
                else:
                    if value is None or not np.isfinite(value):raise ValueError('Finite closed source log density required')
                    logs.append(float(value))
            result.append((r,end,logs))
        return result[-252:]


class KernelMixtureRectangle:
    def __init__(self,columns,kind,component_columns,archive_path=None,archive_rows=None):
        if kind not in ('reference','native','fixed','learned'):raise ValueError('Unknown frozen kernel mixture')
        if set(component_columns)!=set(SOURCES):raise ValueError('Two exact source contexts required')
        self.kind=kind;self.last_cut=None;self.key=None;self.alpha_cache=None
        self.controls={}
        if kind in ('reference','native'):
            source=SOURCES[0 if kind=='reference' else 1]
            self.controls[source]=SmoothRectangle(component_columns[source],'scott')
        else:self.models={key:MonthlyDistribution(component_columns[key],'leaf_forest',manage_threads=False) for key in SOURCES}
        if kind=='learned':
            self.archive=LikelihoodArchive(archive_path,archive_rows)
            self.kernel_source_manifest=self.archive.manifest;self.kernel_archive_sha256=self.archive.sha256

    def fit_alpha(self,current):
        if self.kind=='fixed':return .5,dict(kernel_alpha_fit_samples=0,kernel_alpha_fit_cutoff=None,kernel_alpha_latest_end=None)
        if self.alpha_cache is not None and self.alpha_cache['month']==current['session'][:7]:return self.alpha_cache['alpha'],self.alpha_cache['meta']
        past=self.archive.closed_pairs(current['cutoff']);n=len(past)
        meta=dict(kernel_alpha_fit_samples=n,kernel_alpha_fit_cutoff=current['cutoff'],
            kernel_alpha_latest_end=max((end for r,end,logs in past),default=None),
            kernel_alpha_sessions_sha256=hashlib.sha256(json.dumps([r['session'] for r,end,logs in past],separators=(',',':')).encode()).hexdigest(),
            kernel_archive_sha256=self.archive.sha256,kernel_alpha_optimizer_success=False,
            kernel_alpha_optimizer_status=None,kernel_alpha_optimizer_iterations=0,kernel_alpha_optimizer_function_evaluations=0,
            kernel_alpha_fallback_reason='insufficient_closed_pairs',kernel_alpha_log_zero_surrogate=LOG_ZERO_SURROGATE)
        alpha=.5
        if n>=60:
            logs=np.array([logs for r,end,logs in past]);both=np.isneginf(logs).all(axis=1)
            meta.update(kernel_alpha_both_zero_rows=int(both.sum()),kernel_alpha_informative_rows=int((~both).sum()))
            if both.all():meta['kernel_alpha_fallback_reason']='all_likelihoods_structurally_zero'
            else:
                try:
                    result=minimize_scalar(stacking_objective,args=(logs,),bounds=(0.,1.),method='bounded',
                        options=dict(maxiter=2000,xatol=1e-10))
                    candidates=[.5,0.,1.]
                    if np.isfinite(result.x) and 0<=result.x<=1:candidates.append(float(result.x))
                    alpha=min(candidates,key=lambda a:(stacking_objective(a,logs),abs(a-.5),a))
                    value=stacking_objective(alpha,logs)
                    if not np.isfinite(value):raise FloatingPointError('Nonfinite mixture fit')
                    derivative=float(stacking_derivative(alpha,logs))
                    meta.update(kernel_alpha_optimizer_success=bool(result.success),kernel_alpha_optimizer_status=int(result.status),
                        kernel_alpha_optimizer_iterations=int(result.nit),kernel_alpha_optimizer_function_evaluations=int(result.nfev),
                        kernel_alpha_optimizer_message=str(result.message),kernel_alpha_objective=float(value),
                        kernel_alpha_derivative=derivative if np.isfinite(derivative) else None,
                        kernel_alpha_derivative_finite=bool(np.isfinite(derivative)),
                        kernel_alpha_derivative_sign=int(np.sign(derivative)),kernel_alpha_fallback_reason=None,
                        kernel_alpha_nonconverged_parameters_usable=not bool(result.success),
                        kernel_alpha_true_training_log_score_finite=not bool(both.any()))
                except (ValueError,FloatingPointError,RuntimeError) as error:
                    alpha=.5;meta.update(kernel_alpha_fallback_reason='optimizer_exception_or_nonfinite',kernel_alpha_optimizer_error_type=type(error).__name__)
        self.alpha_cache=dict(month=current['session'][:7],alpha=float(alpha),meta=meta)
        return float(alpha),meta

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for row in [*history,current]:
            if row.get('native_texture_assumed_available_at') is not None and pd.Timestamp(row['native_texture_assumed_available_at'])>row['cutoff']:
                raise ValueError('Future native source features')
        if self.last_cut is not None and self.last_cut>current['cutoff']:raise ValueError('Backward query')
        self.last_cut=current['cutoff']
        if self.kind in ('reference','native'):
            source=next(iter(self.controls));result=self.controls[source].forecast(history,current,width_model)
            return {**result,'metadata':{**result['metadata'],'kernel_mixture_kind':self.kind,
                'kernel_mixture_alpha':1. if self.kind=='reference' else 0.,'kernel_mixture_expert_source':source}}
        key=(current['session'],current['cutoff'])
        if self.key!=key:
            self.components={}
            for source,model in self.models.items():
                y,w,p,meta=model.samples(history,current)
                bandwidth=kernel_bandwidth(y,w,current['atr'])
                self.components[source]=dict(y=y,w=w,p=p,meta=meta,bandwidth=bandwidth)
            self.key=key
        alpha,fit_meta=self.fit_alpha(current);a,b=[self.components[k] for k in SOURCES]
        grids=[source_candidate_grid(c['y'],c['w'],current,width_model) for c in [a,b]]
        h0=np.union1d(grids[0][0],grids[1][0]);l1=np.union1d(grids[0][1],grids[1][1]);span,cap=grids[0][2:]
        assert grids[1][2]==span and grids[1][3]==cap
        scores=[source_mass_grid(c['y'],c['w'],c['bandwidth'],current,h0,l1,span) for c in [a,b]]
        combined=alpha*scores[0]+(1-alpha)*scores[1]
        i,j=np.unravel_index(np.argmax(combined),combined.shape)
        fits=[c['meta']['model_fit_cutoff'] for c in [a,b] if c['meta'].get('model_fit_cutoff') is not None]
        metadata=dict(training_samples=max(c['meta']['training_samples'] for c in [a,b]),calibration_samples=fit_meta['kernel_alpha_fit_samples'],
            training_latest_end=max(c['meta']['training_latest_end'] for c in [a,b]),model_fit_cutoff=max(fits) if fits else None,
            fallback=False,kernel_mixture_kind=self.kind,kernel_mixture_alpha=alpha,**fit_meta,
            kernel_mixture_component_bandwidths={k:c['bandwidth'].tolist() for k,c in self.components.items()},
            kernel_mixture_component_neff={k:float(1/np.sum(c['w']**2)) for k,c in self.components.items()},
            kernel_mixture_component_state_probabilities={k:np.asarray(c['p']).tolist() for k,c in self.components.items()},
            kernel_mixture_component_payload_sha256={k:hashlib.sha256(c['y'].tobytes()+c['w'].tobytes()+c['bandwidth'].tobytes()).hexdigest() for k,c in self.components.items()},
            kernel_mixture_union_candidate_counts=dict(high=len(h0),low=len(l1)),
            kernel_mixture_uses_source_specific_bandwidths=True,native_texture_assumed_delay_seconds=60,
            native_texture_receipts_certified=False,mass_is_calibrated=False)
        return dict(hod_zone=(float(h0[i]),float(h0[i]+span)),lod_zone=(float(l1[j]-span),float(l1[j])),width_cap=cap,
            state_probabilities=alpha*a['p']+(1-alpha)*b['p'],predictive_rectangle_mass=float(combined[i,j]),metadata=metadata)
