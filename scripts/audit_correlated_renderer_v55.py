"""Independent v55 audit. Pure synthetic functions; CLI gated before data I/O."""
import argparse
import dataclasses
from datetime import date, datetime
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import pickle
import platform
import re
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.special import ndtr
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.numerics.correlated_selection_v55 import CapInput, independent_full_grid

FP = 1e-8
CAPS = ('W1', 'W2')


class AuditFailure(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise AuditFailure(message)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def safe(value):
    if dataclasses.is_dataclass(value): return safe(dataclasses.asdict(value))
    if isinstance(value, dict): return {str(k):safe(v) for k,v in value.items()}
    if isinstance(value, (tuple,list)): return [safe(v) for v in value]
    if isinstance(value, np.ndarray): return safe(value.tolist())
    if isinstance(value, np.generic): return safe(value.item())
    if isinstance(value, (date,datetime)): return value.isoformat()
    return value


def same(a, b):
    return safe(a) == safe(b)


def states(y):
    return np.asarray([int(a>1e-9)+2*int(b>1e-9) for a,b in y])


def rebuild_rho(y, weights):
    y, weights = np.asarray(y,float), np.asarray(weights,float)
    require(y.shape == (len(weights),2) and np.all(np.isfinite(y)) and np.all(np.isfinite(weights))
            and np.all(weights>=0) and abs(weights.sum()-1)<=1e-14, 'Invalid source payload')
    take = (states(y)==3)&(weights>0)
    if take.sum()<2: return 0.
    with np.errstate(over='raise',invalid='raise',divide='raise'):
        a,b = y[take].T
        if np.all(a==a[0]) or np.all(b==b[0]):return 0.
        q=weights[take]/weights[take].sum()
        da,db = a-np.dot(q,a), b-np.dot(q,b)
        va,vb=np.dot(q,da*da),np.dot(q,db*db)
        if va==0 or vb==0: return 0.
        value=np.dot(q,da*db)/math.sqrt(va)/math.sqrt(vb)
    require(np.isfinite(value),'Unresolved independent Pearson arithmetic')
    return float(min(.95,max(-.95,value)))


def interval_products(starts, span, centers, band):
    starts=np.asarray(starts)[:,None];centers=np.asarray(centers)[None,:]
    band=max(float(band),1e-8)
    continuous=(ndtr((starts+span-centers)/band)-ndtr((starts-centers)/band))/np.maximum(ndtr(centers/band),1e-15)
    atoms=(starts<=1e-9)&(starts+span>=0)
    return np.clip(np.where(centers<=1e-9,atoms,continuous),0,1)


def _rebuild_geometry(y, weights, current, cap):
    """No production legacy_spec/weighted_rho/interval_mass calls."""
    y,weights=np.asarray(y,float),np.asarray(weights,float)
    require(cap in CAPS,'Unknown cap')
    atr=float(current['atr']);h,l=current['observed']
    cap_width=50. if cap=='W1' else 50.*current['anchor']/27000.
    span=np.floor(cap_width*4)/4;delta=span/atr
    neff=1/np.sum(weights*weights)
    center=np.sum(y*weights[:,None],axis=0)
    std=np.sqrt(np.sum(weights[:,None]*(y-center)**2,axis=0))
    bands=np.maximum(std*neff**(-1/6),.25/atr)
    axes=[]
    for axis in range(2):
        order=np.argsort(y[:,axis],kind='stable');cdf=np.cumsum(weights[order]);cdf[-1]=1
        quantiles=np.interp(np.linspace(0,.95,24),cdf,y[order,axis])
        axes.append(np.unique(np.concatenate(([0.],np.maximum(quantiles-delta*.5,0),np.maximum(quantiles-delta,0)))))
    h0=np.unique(np.maximum(np.round((h+axes[0]*atr)*4)/4,h))
    l1=np.unique(np.minimum(np.round((l-axes[1]*atr)*4)/4,l))
    xs,ys=(h0-h)/atr,(l-l1)/atr
    hm=interval_products(xs,delta,y[:,0],bands[0]);lm=interval_products(ys,delta,y[:,1],bands[1])
    take=states(y)==3
    other=(hm[:,~take]*weights[None,~take])@lm[:,~take].T
    return {'spec':CapInput(xs,ys,delta,y[take],np.maximum(bands,1e-8),weights[take],other),
            'hod_starts':h0,'lod_ends':l1,'span_points':float(span),'width_cap':float(cap_width),
            'scott_bands':bands,'legacy_scores':(hm*weights[None,:])@lm.T,'effective_support':float(neff)}


def check_standardization(spec):
    with np.errstate(over='raise',divide='raise',invalid='raise'):
        for starts,mu,band in zip((spec.x_starts,spec.y_starts),spec.means.T,spec.scales):
            arrays=(starts+spec.span,(starts[:,None]-mu)/band,
                    (starts[:,None]+spec.span-mu)/band,-mu/band)
            if any(np.any(~np.isfinite(item)) for item in arrays):
                raise FloatingPointError('Independent finite standardization failed')


def rebuild_geometry(y,weights,current,cap):
    with np.errstate(over='raise',divide='raise',invalid='raise'):
        geometry=_rebuild_geometry(y,weights,current,cap)
        for field in ('hod_starts','lod_ends','scott_bands','legacy_scores'):
            if np.any(~np.isfinite(geometry[field])):raise FloatingPointError('Independent geometry nonfinite')
        check_standardization(geometry['spec'])
    return geometry


def reproduce_finite_failure(y,w,current):
    """A reason string alone cannot justify taking the intact baseline."""
    try:
        rho=rebuild_rho(y,w)
        for cap in CAPS:rebuild_geometry(y,w,current,cap)
    except (FloatingPointError,OverflowError) as exc:
        return type(exc).__name__+': '+str(exc)
    return None


def check_current(current):
    cutoff=pd.Timestamp(current['cutoff'])
    require(not pd.isna(cutoff) and cutoff.tzinfo is not None,'Aware current cutoff required')
    local=cutoff.tz_convert('America/New_York')
    require(not any((local.hour,local.minute,local.second,local.microsecond,local.nanosecond))
            and local.date().isoformat()==current['session'] and local.year<2025,'Exact pre2025 NY midnight/session required')
    latest=current.get('feature_source_latest')
    if latest is not None:
        latest=pd.Timestamp(latest)
        require(not pd.isna(latest) and latest.tzinfo is not None and latest<=cutoff,'Invalid/future feature lineage')


def independent_errors(spec, rho, order):
    """Re-derive Parseval/event error arrays; no production bound calls."""
    q=math.exp(-72)/(12*math.sqrt(2*math.pi));m=.25+math.asin(rho)/(2*math.pi)
    def axis(lower,upper):
        lower,upper=np.broadcast_arrays(np.asarray(lower,float),np.asarray(upper,float))
        changed=np.isfinite(lower)&(abs(lower)>12)
        changed2=np.isfinite(upper)&(abs(upper)>12)
        charge=(changed.astype(int)+changed2.astype(int))*q
        charge=np.where(lower==upper,0,charge)
        lo=np.where(lower < -12,-np.inf,np.where(lower>12,np.inf,lower))
        hi=np.where(upper < -12,-np.inf,np.where(upper>12,np.inf,upper))
        p=np.where(lo>=0,ndtr(-lo)-ndtr(-hi),ndtr(hi)-ndtr(lo))
        return np.sqrt(p)*np.sqrt(ndtr(lo)+ndtr(-hi)),charge
    mu,bands,w=spec.means,spec.scales,spec.weights
    vx,tx=axis((spec.x_starts[:,None]-mu[:,0])/bands[0],(spec.x_starts[:,None]+spec.span-mu[:,0])/bands[0])
    vy,ty=axis((spec.y_starts[:,None]-mu[:,1])/bands[1],(spec.y_starts[:,None]+spec.span-mu[:,1])/bands[1])
    dx,dtx=axis(-mu[:,0]/bands[0],np.inf);dy,dty=axis(-mu[:,1]/bands[1],np.inf)
    power=abs(rho)**(order+1);de=power*dx*dy;dt=dtx+dty
    require(np.all(dt+de<m),'Independent error normalizer unresolved')
    series=(vx*(power*w/(m-dt-de)))@vy.T+np.sum(w*de/(m-dt-de))
    tail=np.sum(tx*(w/(m-dt)),axis=1)[:,None]+np.sum(ty*(w/(m-dt)),axis=1)[None,:]+np.sum(w*dt/(m-dt))
    return series,tail


def expected_order(rho,mass):
    require(np.isfinite(rho) and abs(rho)<=.95 and np.isfinite(mass) and 0<=mass<=1+1e-14,'Adaptive domain differs')
    if rho==0 or mass==0:return 0
    q=math.exp(-72)/(12*math.sqrt(2*math.pi));m=.25+math.asin(rho)/(2*math.pi)
    remaining=1e-10-mass*6*q/(m-2*q)
    require(remaining>0,'Fixed analytic tolerance unresolved')
    target=remaining*(m-2*q)/(mass/2+remaining/4)
    degree=max(0,math.ceil(math.log(target)/math.log(abs(rho)))-1)
    while abs(rho)**(degree+1)>target:degree+=1
    require(degree<=1024,'Fixed adaptive degree unsupported')
    return degree


def contender_test(scores,errors):
    scores,errors=np.asarray(scores,float),np.asarray(errors,float)
    require(scores.shape==errors.shape and np.all(np.isfinite(scores)) and np.all(np.isfinite(errors))
            and np.all(errors>=0),'Invalid independent contender arrays')
    with np.errstate(over='raise',invalid='raise'):
        lower=scores-errors-FP;upper=scores+errors+FP
    require(np.all(np.isfinite(lower))&np.all(np.isfinite(upper)),'Contender interval overflow')
    flat=int(np.argmax(lower));rivals=upper.ravel().copy();rivals[flat]=-np.inf
    resolved=bool(scores.size==1 or lower.ravel()[flat]>np.max(rivals))
    index=tuple(int(x) for x in np.unravel_index(flat,scores.shape)) if resolved else None
    candidates=[tuple(int(x) for x in index) for index in np.argwhere(upper>=lower.max())]
    return {'resolved':resolved,'index':index,'lower':lower,'upper':upper,'quad_candidates':candidates}


def original_event_integral(xinterval,yinterval,rho):
    lo,hi=max(float(xinterval[0]),-14.),min(float(xinterval[1]),14.)
    omitted=2*float(ndtr(-14.));value=0.;estimated=0.
    if lo>=hi:return value,estimated,omitted
    scale=math.sqrt(1-rho*rho)
    def integrand(z):
        a,b=(yinterval[0]-rho*z)/scale,(yinterval[1]-rho*z)/scale
        probability=ndtr(-a)-ndtr(-b) if a>=0 else ndtr(b)-ndtr(a)
        return math.exp(-z*z/2)/math.sqrt(2*math.pi)*probability
    breaks=sorted(set([lo,hi]+([0.] if lo<0<hi else [])))
    for a,b in zip(breaks[:-1],breaks[1:]):
        result=quad(integrand,a,b,epsabs=2e-13,epsrel=2e-12,limit=300,full_output=1)
        require(len(result)==3,'QUADPACK unresolved integration')
        require(np.isfinite(result[0]) and np.isfinite(result[1]) and result[1]>=0,'Invalid quadrature output')
        value+=result[0];estimated+=result[1]
    return value,estimated,omitted


def oracle_cells(spec,rho,cells,denominator_cache=None):
    denominator_cache={} if denominator_cache is None else denominator_cache
    output=[]
    for i,j in cells:
        value=float(spec.other_state_scores[i,j]);error=0.;quad_error=0.;omitted_error=0.
        for mu,w in zip(spec.means,spec.weights):
            if w==0:continue
            key=tuple(mu)+tuple(spec.scales)+(rho,)
            if key not in denominator_cache:
                denominator_cache[key]=original_event_integral((-mu[0]/spec.scales[0],np.inf),(-mu[1]/spec.scales[1],np.inf),rho)
            den,de,dt=denominator_cache[key]
            require(den>de+dt,'Oracle denominator unresolved')
            ni=((spec.x_starts[i]-mu[0])/spec.scales[0],(spec.x_starts[i]+spec.span-mu[0])/spec.scales[0])
            nj=((spec.y_starts[j]-mu[1])/spec.scales[1],(spec.y_starts[j]+spec.span-mu[1])/spec.scales[1])
            num,ne,nt=original_event_integral(ni,nj,rho)
            margin=den-de-dt
            value+=w*num/den
            quad_error+=w*(ne+de)/margin;omitted_error+=w*(nt+dt)/margin
        error=quad_error+omitted_error
        require(np.isfinite(value) and np.isfinite(error) and error<=FP,'Oracle uncertainty unresolved')
        output.append({'index':(i,j),'value':value,'estimated_quad_error':quad_error,
                       'omitted_tail_error':omitted_error,'total_oracle_error':error})
    return output


def check_forecast(prediction,geometry,index,score):
    i,j=index;span=geometry['span_points'];h0=geometry['hod_starts'];l1=geometry['lod_ends']
    require(same(prediction['hod_zone'],(float(h0[i]),float(h0[i]+span))),'H zone differs')
    require(same(prediction['lod_zone'],(float(l1[j]-span),float(l1[j]))),'L zone differs')
    require(prediction['width_cap']==geometry['width_cap'],'Width cap differs')
    require(prediction['predictive_rectangle_mass']==score,'Saved selected mass differs')
    require(span<=geometry['width_cap'] and all(v*4==round(v*4) for v in (*prediction['hod_zone'],*prediction['lod_zone'])),'Tick/cap violation')


def query_identity(history,current,columns):
    selected={k:current[k] for k in ('session','cutoff','mode','anchor','atr','observed')}
    selected['feature_source_latest']=current.get('feature_source_latest')
    selected['features']={col:current['features'].get(col) for col in columns}
    return sha(pickle.dumps((history,selected),protocol=5))


def audit_publication(y,w,current,sidecar,baseline_pair,new_pair,*,control=False,expected_source_identity=None):
    check_current(current)
    sidecar=safe(sidecar);y=np.asarray(y,float);w=np.asarray(w,float)
    require(sidecar['session']==current['session'] and pd.Timestamp(sidecar['cutoff'])==current['cutoff'],'Sidecar query identity differs')
    if expected_source_identity is not None:require(sidecar['source_identity_sha256']==expected_source_identity,'Query/history source identity differs')
    for field in ('training_latest_end','model_fit_cutoff'):
        value=sidecar['original_lineage'].get(field)
        if value is not None:
            stamp=pd.Timestamp(value)
            require(not pd.isna(stamp) and stamp.tzinfo is not None and stamp<=current['cutoff'],'Sidecar future/invalid lineage')
    require(sidecar['original_lineage'].get('training_latest_end') is not None,'Missing donor lineage')
    if sidecar['original_lineage'].get('model_fit_cutoff') is not None:
        require(pd.Timestamp(sidecar['original_lineage']['training_latest_end'])<=pd.Timestamp(sidecar['original_lineage']['model_fit_cutoff']),'Fit lineage precedes donor closure')
    require(np.array_equal(y,np.asarray(sidecar['ordered_donors'])) and np.array_equal(w,np.asarray(sidecar['ordered_weights'])),'Fresh source/support differs')
    require(np.allclose(np.bincount(states(y),weights=w,minlength=4),sidecar['state_probabilities'],rtol=0,atol=1e-14),'State masses differ')
    state3=states(y)==3
    require(sidecar['support_count']==len(w)
            and sidecar['state3_positive_weight_donors']==int(np.count_nonzero(state3&(w>0)))
            and sidecar['state3_mass']==float(w[state3].sum()),'Support/state3 summary differs')
    recorded=sidecar['rho'];decision=sidecar['decision']
    require(recorded is None or (np.isfinite(recorded) and -.95<=recorded<=.95),'Recorded rho outside frozen domain')
    numerical_failure=isinstance(decision,str) and decision.startswith('recoverable_numerical_failure')
    try:rho=0. if control else rebuild_rho(y,w)
    except FloatingPointError:
        require(numerical_failure,'Independent Pearson failed without recorded failure');rho=None
    if numerical_failure:
        require(sidecar.get('numerical_error'),'Missing finite failure reason')
        require(reproduce_finite_failure(y,w,current) is not None,'Recorded finite failure not independently reproducible')
    else:
        require(recorded is not None and abs(rho-recorded)<=1e-14,'Independent Pearson differs')
    if control:require(recorded==0.,'Control must use exact recorded zero rho')
    if control or recorded==0 or numerical_failure:
        if not numerical_failure:require(decision=='rho_zero_original022_identity','Exact zero-route decision differs')
        require(all(same(new_pair[c],baseline_pair[c]) for c in CAPS),'Identity/failure forecast not intact baseline')
        return {'rho':recorded,'identity':True,'caps':{},'readiness':False}
    # Use observed shared rho after independent statistical agreement. This
    # validates precisely the production law, without treating last-bit Pearson
    # summation differences as a different candidate statistical experiment.
    rho=float(recorded);require(isinstance(decision,dict),'Missing nonzero decision')
    require(len(decision['caps'])==2 and set(sidecar['caps'])==set(CAPS),'Exactly two cap diagnostics required')
    diagnostics={};cache={};must_fallback=False
    for cap,recorded_decision in zip(CAPS,decision['caps']):
        require(recorded_decision['cap']==cap,'Cap ordering differs')
        geometry=rebuild_geometry(y,w,current,cap);spec=geometry['spec'];saved=sidecar['caps'][cap]
        for field in ('hod_starts','lod_ends','span_points','width_cap','scott_bands'):
            require(same(geometry[field],saved[field]),'Independent geometry differs: '+field)
        require(same(spec,saved['spec']),'Independent state3/other-state specification differs')
        support_hash=sha(pickle.dumps((spec.means,spec.scales,spec.weights),protocol=5))
        candidate_hash=sha(pickle.dumps((spec.x_starts,spec.y_starts,spec.span),protocol=5))
        require(support_hash==saved['support_sha256'] and candidate_hash==saved['candidate_sha256'],'Support/candidate hash differs')
        if recorded_decision['numerical_error'] is not None:
            require(saved['numerical_error']==recorded_decision['numerical_error'],'Numerical reason mismatch')
            # If independent finite endpoint geometry succeeds, accepting a
            # bare producer error would conceal an unverified fallback. Abort
            # this candidate globally rather than manufacture an audit pass.
            raise AuditFailure('Cap numerical failure not independently reproduced by finite geometry checks')
        order=recorded_decision['order'];scores=np.asarray(saved['scores'],float)
        require(type(order) is int and order==expected_order(rho,float(spec.weights.sum()))
                and saved['order']==order,'Fixed adaptive degree differs')
        se,te=independent_errors(spec,rho,order);errors=se+te
        require(np.max(errors)<=1e-10,'Fixed analytic tolerance exceeded')
        require(np.allclose(se,saved['series_errors'],rtol=3e-14,atol=1e-40) and np.allclose(te,saved['tail_errors'],rtol=3e-14,atol=1e-45),'Error accounting differs')
        production_errors=np.asarray(saved['series_errors'],float)+np.asarray(saved['tail_errors'],float)
        require(sha(production_errors.tobytes())==saved['analytic_error_sha256'],'Analytic error hash differs')
        require(saved['max_series_bound']==recorded_decision['max_series_bound']==float(np.asarray(saved['series_errors']).max())
                and saved['max_tail_bound']==recorded_decision['max_tail_bound']==float(np.asarray(saved['tail_errors']).max()),'Bound summary differs')
        independent=independent_full_grid(spec,rho,order)
        require(np.all(np.abs(independent-scores)<=2*errors+FP),'Independent complete grid differs')
        require(sha(scores.tobytes())==saved['score_sha256'],'Grid hash differs')
        production=contender_test(scores,errors);reference=contender_test(independent,errors)
        winner=recorded_decision['winner'];require(production['resolved']==winner['resolved'] and same(production['index'],winner['index']),'Saved contender decision differs')
        require(reference['resolved']==production['resolved'] and reference['index']==production['index'],'Independent winner/unresolved differs')
        must_fallback |= not production['resolved']
        cells=production['quad_candidates']
        if production['index'] is not None and production['index'] not in cells:cells.append(production['index'])
        oracle=oracle_cells(spec,rho,cells,cache)
        lo,hi=production['lower'].copy(),production['upper'].copy()
        for entry in oracle:
            index=entry['index'];oe=entry['total_oracle_error'];value=entry['value']
            require(abs(value-scores[index])<=errors[index]+FP+oe,'Original-event oracle incompatible')
            lo[index]=max(lo[index],value-oe-FP);hi[index]=min(hi[index],value+oe+FP)
            require(lo[index]<=hi[index],'Oracle/production intervals disjoint')
        if production['resolved']:
            index=production['index'];rivals=hi.copy();rivals[index]=-np.inf
            require(lo[index]>rivals.max(),'Oracle winner unresolved')
        diagnostics[cap]={'shape':scores.shape,'order':order,'grid_sha256':sha(scores.tobytes()),
                          'support_sha256':support_hash,'candidate_sha256':candidate_hash,
                          'analytic_error_sha256':saved['analytic_error_sha256'],
                          'independent_analytic_error_sha256':sha(errors.tobytes()),
                          'independent_grid_sha256':sha(independent.tobytes()),'max_grid_difference':float(np.max(abs(independent-scores))),
                          'contender_count':len(cells),'winner':production['index'],'oracle':oracle}
    require(bool(decision['use_original022_for_both'])==must_fallback and bool(decision['correlated_publication_requested'])!=must_fallback,'Atomic both-cap decision differs')
    if must_fallback:
        require(all(same(new_pair[c],baseline_pair[c]) for c in CAPS),'Fallback not intact original pair')
    else:
        for cap in CAPS:
            geometry=rebuild_geometry(y,w,current,cap);index=diagnostics[cap]['winner']
            check_forecast(new_pair[cap],geometry,index,float(np.asarray(sidecar['caps'][cap]['scores'])[index]))
            require(same(new_pair[cap]['state_probabilities'],baseline_pair[cap]['state_probabilities']),'Published state probabilities differ')
            actual_meta=dict(new_pair[cap]['metadata']);nested=actual_meta.pop('correlated_renderer_v55',None)
            require(same(actual_meta,baseline_pair[cap]['metadata']),'Published legacy metadata differs')
            detail=decision['caps'][CAPS.index(cap)]
            require(nested is not None and nested.get('rho')==rho and nested.get('decision')=='both_caps_resolved'
                    and nested.get('order')==detail['order'] and nested.get('max_series_bound')==detail['max_series_bound']
                    and nested.get('max_tail_bound')==detail['max_tail_bound'] and nested.get('mass_is_calibrated') is False,'Published correlation diagnostics differ')
    return {'rho':rho,'identity':False,'fallback':must_fallback,'caps':diagnostics,'readiness':False}


def expected_artifacts():
    paths={'input':'data/processed/market_math_examples_v8.json',
           'groups':'configs/market_math_feature_groups_v8.json',
           'parent_manifest':'data/manifests/market_math_features_v8.json',
           'reference_manifest':'data/manifests/EXP-20261125-022.json'}
    for cap in CAPS:
        paths['original_'+cap]=f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{cap}_journal.json'
        for method in ('original022_identity','correlated_pearson'):
            paths[method+'_'+cap]=f'data/processed/EXP-20261126-062_midnight_{method}__deviations_{cap}_journal.json'
    for method in ('original022_identity','correlated_pearson'):
        paths[method+'_sidecar']=f'data/processed/EXP-20261126-062_{method}_numerical_audit.jsonl'
    return paths


def preflight(freeze,binding_path):
    """Metadata/hashes only until this completes. Never called by imports/tests."""
    require(isinstance(freeze,str) and re.fullmatch('[0-9a-f]{40}',freeze),'Full final freeze SHA required')
    config_path='configs/midnight_correlated_renderer_v55.json'
    frozen=subprocess.check_output(['git','show',freeze+':'+config_path],cwd=ROOT)
    require((ROOT/config_path).read_bytes()==frozen,'Config freeze bytes differ')
    cfg=json.loads(frozen)
    require(cfg['implementation_only'] is False,'Implementation-only cannot audit market data')
    require(cfg['python_version']==platform.python_version(),'Python version differs from freeze')
    packages=cfg['package_versions']
    require(set(packages)=={'numpy','scipy','scikit-learn','pandas','threadpoolctl'},'Exact numerical dependency bindings required')
    require(all(importlib.metadata.version(name)==version for name,version in packages.items()),'Numerical dependency version differs')
    require(cfg['experiment_id']=='EXP-20261126-062' and cfg['holdout_start']=='2025-01-01'
            and cfg['evaluation_start']=='2019-01-01' and cfg['evaluation_end']=='2024-12-31'
            and cfg['width_models']==list(CAPS) and cfg['train_window']==504 and cfg['min_train']==60,'Study bounds differ')
    required={'scripts/audit_correlated_renderer_v55.py','tests/test_audit_correlated_renderer_v55.py',
              'src/models/correlated_renderer_v55.py','src/numerics/correlated_selection_v55.py',
              'src/numerics/correlated_kernel_v55r1.py','src/numerics/correlated_kernel_v55.py',
              'src/models/smooth_rectangle_v12.py','src/models/extension_distributions.py',
              'scripts/run_correlated_renderer_v55.py','experiments/run_extensions_v7.py','src/cli.py',
              'results/CORRELATED_RENDERER_V55_CONSTANT_AXIS_INCIDENT.json',
              'docs/CORRELATED_RENDERER_V55_AUDIT_PROTOCOL.md','docs/CORRELATED_RENDERER_V55_STATISTICAL_PROTOCOL.md'}
    require(required<=set(cfg['frozen_source_sha256']),'Required audit/source freeze bindings absent')
    for path,digest in cfg['frozen_source_sha256'].items():
        target=(ROOT/path).resolve();require(target.is_relative_to(ROOT.resolve()),'Source escapes workspace')
        raw=target.read_bytes();require(sha(raw)==digest,'Source SHA differs: '+path)
        require(raw==subprocess.check_output(['git','show',freeze+':'+path],cwd=ROOT),'Source freeze differs: '+path)
    binding=json.loads(Path(binding_path).read_bytes())
    require(binding['freeze_commit']==freeze and binding['config_sha256']==sha(frozen),'Audit binding/config differs')
    paths=expected_artifacts();require(set(binding['artifact_sha256'])==set(paths.values()),'Exact artifact hash set required')
    for path,digest in binding['artifact_sha256'].items():require(sha((ROOT/path).read_bytes())==digest,'Artifact hash differs: '+path)
    require(binding['artifact_sha256'][paths['input']]==cfg['feature_input_sha256']
            and binding['artifact_sha256'][paths['groups']]==cfg['feature_groups_working_sha256']
            and binding['artifact_sha256'][paths['parent_manifest']]==cfg['feature_manifest_sha256'],'Parent bindings differ')
    require(cfg['reference_manifest']==paths['reference_manifest']
            and binding['artifact_sha256'][paths['reference_manifest']]==cfg['reference_manifest_sha256'],'Original022 manifest pin differs')
    for cap in CAPS:
        require(binding['artifact_sha256'][paths['original_'+cap]]==cfg['reference_journal_sha256'][paths['original_'+cap]],'Pre-frozen original022 journal pin differs')
    return cfg,paths,binding


def load_sidecar(path):
    records={}
    for line in path.read_text(encoding='utf-8').splitlines():
        item=json.loads(line);audit=item['audit']
        encoded=json.dumps(audit,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
        require(sha(encoded)==item['audit_sha256'],'Sidecar canonical hash differs')
        key=(audit['session'],pd.Timestamp(audit['cutoff']))
        require(key not in records,'Duplicate sidecar publication')
        records[key]=audit
    return records


def independent_targets(rows):
    """Closed historical labels only; never apply this to the current row."""
    output=[]
    for row in rows:
        h,l=row['observed']
        require(row['hod']>=h-1e-9 and row['lod']<=l+1e-9,'Historical target/prefix incompatible')
        output.append(((row['hod']-h)/row['atr'],(l-row['lod'])/row['atr']))
    return np.asarray(output,float)


def journal_prediction(row,reference):
    """Compare forecast fields, not outcome-augmented journal/model names."""
    result={k:row.get(k) for k in ('hod_zone','lod_zone','width_cap','predictive_rectangle_mass','state_probabilities')}
    result['metadata']={k:row.get(k) for k in reference['metadata']}
    if 'correlated_renderer_v55' in row:result['metadata']['correlated_renderer_v55']=row['correlated_renderer_v55']
    return result


def write_once(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as stream:
        json.dump(safe(value),stream,indent=2,allow_nan=False);stream.write('\n')


def _main(argv=None):
    cli=argparse.ArgumentParser();cli.add_argument('--final-freeze',required=True);cli.add_argument('--bindings',required=True)
    args=cli.parse_args(argv)
    cfg,paths,binding=preflight(args.final_freeze,args.bindings)
    private=ROOT/'data/processed/EXP-20261126-062_independent_numerical_audit.json'
    public=ROOT/'results/CORRELATED_RENDERER_V55_INDEPENDENT_AUDIT.json'
    require(not private.exists() and not public.exists(),'Preserve prior audit outputs')
    # No cache decoding or fit can occur above this line.
    from src.models.extension_distributions import MonthlyDistribution
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    data=json.loads((ROOT/paths['input']).read_bytes())
    for row in data:
        require(row['session']<'2025-01-01','Reserve row forbidden')
        for field in ('cutoff','end','feature_source_latest'):
            if row.get(field) is not None:row[field]=pd.Timestamp(row[field])
        require(row.get('feature_source_latest') is None or row['feature_source_latest']<=row['cutoff'],'Future feature lineage')
    examples=[r for r in data if r['mode']=='midnight']
    require(len(examples)==2065 and len(data)==4130,'Original v8 population differs')
    require(all(examples[i]['cutoff']<examples[i+1]['cutoff'] for i in range(len(examples)-1)),'Nonchronological examples')
    for row in examples:check_current(row)
    for row in examples:
        end=pd.Timestamp(row['end']);require(not pd.isna(end) and end.tzinfo is not None,'Invalid historical end metadata')
    groups=json.loads((ROOT/paths['groups']).read_bytes())
    columns=[col for group in cfg['feature_sets']['deviations'] for col in groups[group]]
    source=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)
    journals={role:json.loads((ROOT/path).read_bytes()) for role,path in paths.items() if role.startswith('original_') or role.endswith('_W1') or role.endswith('_W2')}
    require(all(len(rows)==1551 for rows in journals.values()),'Raw ALL1551 journal row count differs')
    journals={role:{r['session']:r for r in rows} for role,rows in journals.items()}
    evaluation_dates={r['session'] for r in examples if r['session']>='2019-01-01'}
    require(len(evaluation_dates)==1551 and all(set(rows)==evaluation_dates for rows in journals.values()),'ALL1551 exact journal population differs')
    sidecars={method:load_sidecar(ROOT/paths[method+'_sidecar']) for method in ('original022_identity','correlated_pearson')}
    diagnostics=[];errors=[];seen=set();fit_history=None
    for index,row in enumerate(examples):
        if row['session']<'2019-01-01':continue
        history=[r for r in examples[:index] if r['training_valid'] and r['end']<=row['cutoff']][-504:]
        key=(row['session'],row['cutoff']);ready=row['valid'] and len(history)>=60
        try:
            if not ready:
                require(all(records[row['session']]['hod_zone'] is None and records[row['session']]['lod_zone'] is None for records in journals.values()),'Missingness differs')
                require(all(key not in records for records in sidecars.values()),'Unexpected missing-query sidecar')
                diagnostics.append({'session':row['session'],'missing':True});continue
            seen.add(key)
            # Explicit allowlist removes current outcomes/quality labels.
            query={k:row[k] for k in ('session','cutoff','mode','anchor','atr','observed','features')}
            query['feature_source_latest']=row.get('feature_source_latest')
            old_month=source.month
            payload=source.samples(history,query);y,w,prob,meta=payload
            if len(history)>=180 and old_month!=source.month:fit_history=list(history)
            if len(history)>=180:
                require(np.array_equal(y,independent_targets(fit_history)),'Independent closed target construction differs')
            else:
                pool={tuple(v) for v in independent_targets(history)}
                require(all(tuple(v) in pool for v in y),'Neighbor donor target outside closed history')
            class Snapshot:
                def samples(self,*unused):return y.copy(),w.copy(),prob.copy(),dict(meta)
            baseline=SmoothRectangle(columns,'scott');baseline.model=Snapshot()
            pair={cap:baseline.forecast(history,query,cap) for cap in CAPS}
            for cap in CAPS:
                require(same(journal_prediction(journals['original_'+cap][row['session']],pair[cap]),pair[cap]),'Preserved EXP022 baseline parity differs')
            checks={}
            for method in sidecars:
                require(same(sidecars[method][key]['original_lineage'],meta),'Fresh source fit lineage differs')
                actual={cap:journal_prediction(journals[method+'_'+cap][row['session']],pair[cap]) for cap in CAPS}
                checks[method]=audit_publication(y,w,query,sidecars[method][key],pair,actual,control=method=='original022_identity',
                    expected_source_identity=query_identity(history,query,columns))
            diagnostics.append({'session':row['session'],'checks':checks})
        except Exception as exc:
            errors.append({'session':row['session'],'error':type(exc).__name__+': '+str(exc)})
    try:require(all(set(records)==seen for records in sidecars.values()),'Sidecar publication set differs')
    except AuditFailure as exc:errors.append({'error':str(exc)})
    write_once(private,{'schema':'CORRELATED_RENDERER_V55_PRIVATE_INDEPENDENT_AUDIT','freeze_commit':args.final_freeze,
                        'bindings':binding,'diagnostics':diagnostics,'errors':errors})
    summary={'schema':'CORRELATED_RENDERER_V55_INDEPENDENT_AUDIT','freeze_commit':args.final_freeze,
             'all_eligible_sessions':1551,'attempted':len(diagnostics)+len([e for e in errors if 'session' in e]),
             'audit_passed':not errors,'failures':errors,'private_audit_sha256':sha(private.read_bytes()),
             'formal_floating_point_certificate':False,'source_prices_2025_plus_read':0,'predictive_metrics_computed':0}
    write_once(public,summary)
    print(json.dumps({'audit_passed':summary['audit_passed'],'failures':len(errors),'sessions':summary['attempted']}))
    if errors:raise SystemExit(1)


def main(argv=None):
    with threadpool_limits(limits=1):
        return _main(argv)


if __name__=='__main__':main()
