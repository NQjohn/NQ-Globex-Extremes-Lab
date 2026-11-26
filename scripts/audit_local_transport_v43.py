"""Independent LOO/ridge reconstruction and original-Scott rendering for051.

Forest fitting/replay and frozen transport execution are shared. Physical
covariates, scalers, explicit OTHER-row ridge designs and CDF arithmetic are
reconstructed separately; this is not an external statistical validation.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.audit_kernel_mixture_v41 import manual_bandwidth,manual_candidates,manual_scores

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261126-051'
FIELDS=['high_barrier_atr','low_barrier_atr','log_atr_anchor']


def read(filename):return json.loads((ROOT/filename).read_text(encoding='utf-8'))


def sha(filename):return hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()


def manual_states(y):
    value=np.asarray(y)
    return (value[:,0]>1e-9).astype(int)+2*(value[:,1]>1e-9).astype(int)


def manual_geometry(rows):
    known=np.array([r['observed'] for r in rows],dtype=float)
    anchors=np.array([r['anchor'] for r in rows],dtype=float)
    atr=np.array([r['atr'] for r in rows],dtype=float)
    assert np.isfinite(np.r_[known.ravel(),anchors,atr]).all() and (atr>0).all() and (anchors>0).all()
    assert ((known[:,1]<=anchors)&(anchors<=known[:,0])).all()
    return np.column_stack([(known[:,0]-anchors)/atr,(anchors-known[:,1])/atr,np.log(atr/anchors)])


def manual_scaler(rows):
    raw=manual_geometry(rows)
    median=np.quantile(raw,.5,axis=0)
    spread=np.quantile(raw,.75,axis=0)-np.quantile(raw,.25,axis=0)
    scale=np.where(spread<1e-6,1.,spread)
    return (raw-median)/scale,median,scale


def explicit_loo_ridge(x,z,weights,excluded):
    """Separate 4x4 normal equations with an unpenalized explicit intercept.

    OTHER rows are physically removed, so the excluded target cannot enter
    the design. Eligibility uses the frozen rank-deletion floating formula;
    direct renormalization is a separate diagnostic, not a changed guard.
    """
    x=np.asarray(x,dtype=float);z=np.asarray(z,dtype=float);weights=np.asarray(weights,dtype=float)
    if z.ndim==1:z=z[:,None]
    if x.shape!=(len(weights),3) or z.shape[0]!=len(weights):raise ValueError('Invalid explicit LOO design')
    if not all(np.isfinite(a).all() for a in [x,z,weights]) or (weights<0).any() or weights.sum()<=0:
        raise FloatingPointError('Invalid explicit LOO values')
    u=weights/weights.sum();remaining=1-u[excluded]
    square=float(np.sum(u*u)-u[excluded]*u[excluded])
    keep=np.arange(len(weights))!=excluded
    other=weights[keep]
    direct=0.
    if len(other) and other.sum()>0:
        v=other/other.sum();direct=float(1/np.sum(v*v))
    else:v=np.array([])
    neff=float(remaining*remaining/square) if remaining>0 and square>0 else 0.
    if neff<20:return np.zeros((3,z.shape[1])),neff,False,direct
    design=np.column_stack([np.ones(keep.sum()),x[keep]])
    weighted=neff*v
    normal=design.T@(weighted[:,None]*design)+np.diag([0.,10.,10.,10.])
    rhs=design.T@(weighted[:,None]*z[keep])
    coefficients=np.linalg.solve(normal,rhs)
    slope=coefficients[1:]
    if not np.isfinite(slope).all():raise FloatingPointError('Nonfinite explicit ridge slope')
    return slope,neff,True,direct


def manual_transport(y,weights,x,x_query,publication=None):
    original=np.asarray(y,dtype=float);w=np.asarray(weights,dtype=float)
    x=np.asarray(x,dtype=float);query=np.asarray(x_query,dtype=float)
    assert original.shape==(len(w),2) and x.shape==(len(w),3) and query.shape==(3,)
    assert all(np.isfinite(a).all() for a in [original,w,x,query])
    transformed=original.copy();state=manual_states(original);diagnostics={}
    boundary=0;max_neff_error=0.;solves=0;exclusions=0
    for s in [1,2,3]:
        ids=np.flatnonzero((state==s)&(w>0));axes=[j for j in [0,1] if s&(1<<j)]
        detail=dict(positive_weight_rows=len(ids),active_axes=axes,eligible_rows=0,sparse_rows=0,
            adjusted_rows=0,min_other_neff=None,max_other_neff=None,identity_fallback_reason=None,
            attempted_rows=0,counter_scope='attempted_rows_before_state_fallback')
        diagnostics[str(s)]=detail
        if not len(ids):continue
        local_x=x[ids];local_z=np.log(original[np.ix_(ids,axes)]);local_w=w[ids];neffs=[]
        try:
            for i,global_i in enumerate(ids):
                detail['attempted_rows']+=1
                slope,neff,eligible,direct=explicit_loo_ridge(local_x,local_z,local_w,i)
                exclusions+=1;neffs.append(neff)
                max_neff_error=max(max_neff_error,abs(neff-direct))
                assert abs(neff-direct)<1e-8,'Rank/direct neff mismatch exceeds floating tolerance'
                boundary+=int((neff>=20)!=(direct>=20))
                if not eligible:detail['sparse_rows']+=1;continue
                solves+=1;detail['eligible_rows']+=1
                shift=(query-local_x[i])@slope
                if not np.isfinite(shift).all():raise FloatingPointError('Nonfinite explicit transport shift')
                if np.all(shift==0):continue
                with np.errstate(over='raise',invalid='raise',under='ignore'):value=np.exp(local_z[i]+shift)
                if not np.isfinite(value).all() or (value<=1e-9).any():
                    raise FloatingPointError('Explicit transport changes numerical state')
                with np.errstate(over='raise',invalid='raise'):
                    if not np.isfinite(value*value).all():raise FloatingPointError('Explicit Scott variance overflow')
                    if publication is not None:
                        base=np.asarray(publication['observed'],dtype=float)[axes]
                        sign=np.asarray([1.,-1.])[axes]
                        projected=base+sign*value*publication['atr']
                        if not np.isfinite(projected).all():raise FloatingPointError('Explicit publication projection overflow')
                transformed[global_i,axes]=value
            if not np.array_equal(manual_states(transformed[ids]),state[ids]):
                raise FloatingPointError('Explicit transport changes numerical state')
        except (FloatingPointError,np.linalg.LinAlgError) as error:
            transformed[ids]=original[ids];detail['identity_fallback_reason']=type(error).__name__
        detail['min_other_neff']=min(neffs) if neffs else None
        detail['max_other_neff']=max(neffs) if neffs else None
        detail['adjusted_rows']=int(np.any(transformed[ids]!=original[ids],axis=1).sum())
    assert np.array_equal(manual_states(transformed),state)
    assert transformed[w==0].tobytes()==original[w==0].tobytes()
    assert transformed[state==0].tobytes()==original[state==0].tobytes()
    positive=original>1e-9
    shifts=np.log(transformed[positive])-np.log(original[positive])
    return transformed,dict(state_diagnostics=diagnostics,
        adjusted_rows=int(np.any(transformed!=original,axis=1).sum()),
        max_abs_log_shift=float(np.max(np.abs(shifts))) if shifts.size else 0.,
        max_abs_displacement_atr=float(np.max(np.abs(transformed-original))) if original.size else 0.,
        query_outside_support_range=bool(np.any((query<x.min(axis=0))|(query>x.max(axis=0)))),
        direct_neff_boundary_straddles=boundary,max_direct_neff_absolute_error=max_neff_error,
        explicit_other_row_exclusions=exclusions,explicit_ridge_solves=solves)


def compare_diagnostics(actual,expected):
    for state,reference in expected.items():
        candidate=actual[state]
        for key in ['positive_weight_rows','active_axes','eligible_rows','sparse_rows']:
            assert candidate[key]==reference[key],(state,key,candidate[key],reference[key])
        if 'attempted_rows' in candidate:
            assert candidate['attempted_rows']==reference['attempted_rows']
            assert candidate['counter_scope']=='attempted_rows_before_state_fallback'
        # Different LAPACK formulations can differ by rounding; a state-wide
        # numerical fallback must still agree, without rewriting model outputs.
        assert bool(candidate['identity_fallback_reason'])==bool(reference['identity_fallback_reason'])
        for key in ['min_other_neff','max_other_neff']:
            if reference[key] is None:assert candidate[key] is None
            else:assert abs(candidate[key]-reference[key])<1e-8


def independent_neighbor_rows(history,current,columns,min_train):
    from src.models.indicator_research import matrix,median_values,impute
    raw=matrix(history,columns);median=median_values(raw);x=impute(raw,median)
    query=impute(matrix([current],columns),median)[0]
    spread=np.maximum(np.quantile(x,.75,axis=0)-np.quantile(x,.25,axis=0),1e-6)
    spread[x.shape[1]//2:]=1.
    ids=np.argsort(np.sum(((x-query)/spread)**2,axis=1),kind='stable')[:max(min_train,int(np.ceil(len(history)/4)))]
    return [history[i] for i in ids]


def main():
    from experiments.run_extensions_v7 import publication_query
    from src.models.extension_distributions import MonthlyDistribution,target_pairs
    from src.models.local_transport_v43 import LocalTransportDistribution
    cfg=read('configs/midnight_local_transport_v43.json');run=read(f'results/{EXP}.json')
    assert cfg==run['config'] and cfg['holdout_start']=='2025-01-01'
    assert cfg['min_train']==60 and cfg['train_window']==504 and cfg['width_models']==['W1','W2']
    model_file='src/models/local_transport_v43.py'
    assert sha(model_file)==cfg['local_transport_model_sha256']
    assert cfg['reference_experiment']=='EXP-20261125-022'
    assert sha('results/EXP-20261125-022.json')==cfg['reference_experiment_sha256']
    reference_manifest='data/manifests/EXP-20261125-022.json'
    assert sha(reference_manifest)==cfg['reference_manifest_sha256']
    for journal in read(reference_manifest)['journals']:assert sha(journal['file'])==journal['sha256']
    manifest=read(f'data/manifests/{EXP}.json')
    assert sha('configs/midnight_local_transport_v43.json')==manifest['config_sha256']
    assert sha(cfg['feature_input'])==manifest['feature_input_sha256']
    for journal in manifest['journals']:assert sha(journal['file'])==journal['sha256']
    data=[]
    for raw in read(cfg['feature_input']):
        assert raw['session']<'2025-01-01'
        if raw['mode']!='midnight':continue
        r=dict(raw)
        for key in ['cutoff','end','feature_source_latest']:
            if r.get(key) is not None:r[key]=pd.Timestamp(r[key])
        assert r.get('feature_source_latest') is None or r['feature_source_latest']<=r['cutoff']
        data.append(r)
    sessions=[r['session'] for r in data if r['session']>=cfg['evaluation_start']]
    assert len(sessions)==1551
    groups=read(cfg['feature_groups_file']);columns=[c for g in cfg['feature_sets']['deviations'] for c in groups[g]]
    rows={};references={}
    for kind in ['baseline','zero','loo']:
        for wm in ['W1','W2']:
            journal=read(f'data/processed/{EXP}_midnight_local_{kind}__deviations_{wm}_journal.json')
            assert [r['session'] for r in journal]==sessions
            rows[kind,wm]={r['session']:r for r in journal}
    for wm in ['W1','W2']:
        refs=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
        assert [r['session'] for r in refs]==sessions;references[wm]=refs
        for kind in ['baseline','zero']:
            for old in refs:
                new=rows[kind,wm][old['session']]
                for field in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    assert old.get(field)==new.get(field),(kind,wm,old['session'],field)
    original=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)
    zero=LocalTransportDistribution(columns,'zero')
    # Dependency injection reuses the exact source forest, with no alternate fit.
    zero.base=original
    active=LocalTransportDistribution(columns,'loo')
    support=None;month=None;fits=0;forecasts=0;queries=0;sparse_queries=0
    max_support_error=0.;max_mass_error=0.;boundary=0;max_neff_error=0.;solves=0;exclusions=0
    state_fallbacks={str(s):0 for s in [1,2,3]}
    for i,current in enumerate(data):
        if current['session']<cfg['evaluation_start']:continue
        history=[r for r in data[:i] if r['end']<=current['cutoff'] and r['training_valid']][-504:]
        ready=bool(current['valid'] and len(history)>=60)
        for kind in ['zero','loo']:
            for wm in ['W1','W2']:assert (rows[kind,wm][current['session']]['hod_zone'] is not None)==ready
        if not ready:continue
        query=publication_query(current)
        zy,zw,zp,zm=zero.samples(history,query)
        y,w,p,meta=original.samples(history,query)
        adjusted,aw,ap,am=active.samples(history,query)
        assert zy.tobytes()==y.tobytes() and zw.tobytes()==w.tobytes() and zp.tobytes()==p.tobytes()
        assert aw.tobytes()==w.tobytes() and ap.tobytes()==p.tobytes()
        assert np.array_equal(manual_states(adjusted),manual_states(y))
        assert adjusted[w==0].tobytes()==y[w==0].tobytes()
        assert float(1/np.sum(aw*aw))==float(1/np.sum(w*w))
        if len(history)<180:
            support=independent_neighbor_rows(history,query,columns,60);sparse_queries+=1
            assert adjusted.tobytes()==y.tobytes()
        else:
            if month!=current['session'][:7]:
                support=list(history);month=current['session'][:7];fits+=1
                x,median,scale=manual_scaler(support)
            assert zero.support_sessions==active.support_sessions==[r['session'] for r in support]
            assert np.array_equal(target_pairs(support),y)
            assert np.allclose(zero.x,x,rtol=0,atol=1e-12) and np.allclose(active.x,x,rtol=0,atol=1e-12)
            assert np.allclose(active.median,median,rtol=0,atol=1e-12) and np.allclose(active.scale,scale,rtol=0,atol=1e-12)
            q=(manual_geometry([query])[0]-median)/scale
            rebuilt,diagnostic=manual_transport(y,w,x,q,query)
            error=float(np.max(np.abs(rebuilt-adjusted)));max_support_error=max(max_support_error,error)
            assert np.allclose(rebuilt,adjusted,rtol=1e-10,atol=1e-10),(current['session'],'explicit ridge transport parity',error)
            compare_diagnostics(am['local_transport_state_diagnostics'],diagnostic['state_diagnostics'])
            for field in ['max_abs_log_shift','max_abs_displacement_atr']:
                assert np.isclose(am['local_transport_'+field],diagnostic[field],rtol=1e-10,atol=1e-10)
            assert am['local_transport_query_outside_support_range']==diagnostic['query_outside_support_range']
            boundary+=diagnostic['direct_neff_boundary_straddles'];max_neff_error=max(max_neff_error,diagnostic['max_direct_neff_absolute_error'])
            solves+=diagnostic['explicit_ridge_solves'];exclusions+=diagnostic['explicit_other_row_exclusions']
            for s in state_fallbacks:state_fallbacks[s]+=int(diagnostic['state_diagnostics'][s]['identity_fallback_reason'] is not None)
            digest=hashlib.sha256(json.dumps([r['session'] for r in support],separators=(',',':')).encode()).hexdigest()
            for kind,metadata in [('zero',zm),('loo',am)]:
                for wm in ['W1','W2']:
                    stored=rows[kind,wm][current['session']]
                    assert stored['local_transport_support_count']==len(support)
                    assert stored['local_transport_support_sessions_sha256']==digest
                    assert np.array_equal(stored['local_transport_covariate_median'],metadata['local_transport_covariate_median'])
                    assert np.array_equal(stored['local_transport_covariate_scale'],metadata['local_transport_covariate_scale'])
                    assert np.allclose(stored['local_transport_covariate_median'],median,rtol=0,atol=1e-12)
                    assert np.allclose(stored['local_transport_covariate_scale'],scale,rtol=0,atol=1e-12)
                    assert pd.Timestamp(stored['local_transport_fit_cutoff'])==meta['model_fit_cutoff']<=query['cutoff']
                    assert pd.Timestamp(stored['local_transport_latest_end'])==meta['training_latest_end']<=query['cutoff']
                    assert stored['local_transport_original_neff']==float(1/np.sum(w*w))
                    assert stored['local_transport_covariates']==FIELDS
                    assert stored['local_transport_state_probabilities_unchanged'] is True
                    assert stored['local_transport_state_diagnostics']==metadata['local_transport_state_diagnostics']
                    assert stored['local_transport_adjusted_rows']==metadata['local_transport_adjusted_rows']
                    for field in ['max_abs_log_shift','max_abs_displacement_atr','query_outside_support_range']:
                        assert stored['local_transport_'+field]==metadata['local_transport_'+field]
        assert all(r['end']<=query['cutoff'] for r in support)
        for kind,points in [('zero',y),('loo',adjusted)]:
            for wm in ['W1','W2']:
                stored=rows[kind,wm][current['session']]
                assert stored['local_transport_kind']==kind
                assert stored['local_transport_below180_fallback']==(len(history)<180)
                assert np.array_equal(stored['state_probabilities'],p)
                bands=manual_bandwidth(points,w,query['atr'])
                assert np.allclose(bands,stored['kernel_bandwidth_atr'],rtol=0,atol=1e-12)
                assert stored['effective_support']==float(1/np.sum(w*w))
                high,low=manual_candidates(points,w,query,wm);scores=manual_scores(points,w,bands,query,wm,high,low)
                hi,lo=np.unravel_index(np.argmax(scores),scores.shape)
                span=np.floor(stored['width_cap']*4)/4
                assert stored['hod_zone']==[float(high[hi]),float(high[hi]+span)]
                assert stored['lod_zone']==[float(low[lo]-span),float(low[lo])]
                error=abs(float(scores[hi,lo])-stored['predictive_rectangle_mass'])
                max_mass_error=max(max_mass_error,error);assert error<1e-12
                forecasts+=1
        queries+=1
        if queries%300==0:print('independent local transport queries',queries,flush=True)
    assert queries==1545 and forecasts==6180
    result=dict(experiment_id=EXP,source022_controls_verified=4,zero_original_bitwise_queries=queries,
        custom_forecasts_recomputed=forecasts,active_forecasts_recomputed=forecasts//2,
        monthly_support_fits_verified=fits,below180_fallback_queries=sparse_queries,
        explicit_other_row_exclusions_verified=exclusions,explicit_4x4_ridge_solves_verified=solves,
        whole_state_numeric_fallback_queries=state_fallbacks,max_support_absolute_error=max_support_error,
        max_rectangle_mass_error=max_mass_error,direct_neff_boundary_straddles=boundary,
        max_direct_neff_absolute_error=max_neff_error,holdout_price_rows_read=0,final_test_opened=False,
        source_input_sha256=sha(cfg['feature_input']),local_model_sha256=sha(model_file),
        reference_manifest_sha256=sha(reference_manifest),reference_result_sha256=sha('results/EXP-20261125-022.json'),
        completed_experiment_sha256=sha(f'results/{EXP}.json'),
        disclosure='Source forest and frozen adapter replay shared; zero shares original sampler by injection; support/scaler/LOO explicit-intercept ridge independently reconstructed; Scott grids/CDF arithmetic independently checked on frozen transported support')
    output=ROOT/f'results/{EXP}_LOCAL_VERIFICATION.json'
    payload=(json.dumps(result,indent=2)+'\n').encode()
    if output.exists():assert output.read_bytes()==payload,'Immutable local audit differs'
    else:output.write_bytes(payload)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
