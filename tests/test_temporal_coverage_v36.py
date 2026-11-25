import copy
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest
from scipy.special import expit
import src.models.temporal_coverage_v36 as module
from src.models.temporal_coverage_v36 import (loss_gradient,initial_parameters,logits,
    TemporalCoverageRectangle,PARAMETERS,PERMUTATION)
from src.models.sequence_analogue_v32 import sequence,CHANNELS
from src.models.coverage_policy_v35 import action_zones
from src.models.distribution_forest_v15 import coverage_embedding
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def fixture():
    h,q=copy.deepcopy(sample_rows());rng=np.random.default_rng(64)
    for r in h:
        for i in range(6):
            for c in CHANNELS:r['features'][f'prefix_h{i}_{c}']=float(rng.normal())
    q['features']=copy.deepcopy(h[-1]['features'])
    return h,q


def finite_limit_result(fun,theta,args,jac,method,options):
    assert jac is True and method=='L-BFGS-B'
    assert options==dict(maxiter=200,ftol=1e-9,gtol=1e-6,maxls=20)
    return SimpleNamespace(x=theta,success=False,status=1,nit=200,nfev=201,message='iteration limit fixture')


def test_all722_analytic_gradients_match_finite_difference_including_penalty():
    rng=np.random.default_rng(7);x=rng.normal(size=(3,6,4));r=rng.integers(0,2,size=(3,64))
    theta=initial_parameters(r);value,g=loss_gradient(theta,x,r)
    numerical=np.empty(PARAMETERS);eps=1e-6
    for i in range(PARAMETERS):
        a=theta.copy();b=theta.copy();a[i]+=eps;b[i]-=eps
        numerical[i]=(loss_gradient(a,x,r)[0]-loss_gradient(b,x,r)[0])/(2*eps)
    assert np.allclose(g,numerical,rtol=2e-5,atol=2e-7)
    assert theta.shape==(722,) and np.isfinite(value)
    assert np.array_equal(theta,initial_parameters(r))
    assert np.array_equal(theta[16:18],np.zeros(2))


@pytest.mark.parametrize('kind',['chronological','permuted'])
def test_direct_scores_poison_scaling_cache_iteration_limit_and_caps(monkeypatch,kind):
    monkeypatch.setattr(module,'minimize',finite_limit_result)
    h,q=fixture();original=copy.deepcopy(h);model=TemporalCoverageRectangle(['x'],kind)
    scores,meta,reference=model.scores(h,q,'W1')
    poison={**q,'hod':-1e20,'lod':1e20,'future_hod':1e25,'future_lod':-1e25,'training_valid':False,'true_extension_state':99}
    other,_,_=model.scores(h,poison,'W1')
    assert np.array_equal(scores,other) and h==original
    assert meta['temporal_nonconverged_parameters_usable'] and not meta['temporal_optimizer_success']
    assert meta['temporal_optimizer_iterations']==200 and not meta['temporal_fallback']
    raw=np.array([sequence(r) for r in h]).reshape(-1,4)
    fit=model.fits['W1']
    assert np.array_equal(fit['median'],np.median(raw,axis=0))
    x=((sequence(q)-fit['median'])/fit['scale'])[None,:,:]
    if kind=='permuted':x=x[:,PERMUTATION,:]
    assert np.array_equal(scores,expit(logits(fit['theta'],x)[0]))
    old=model.fits['W1']
    later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    model.scores(h[1:],later,'W1');assert model.fits['W1'] is old
    for wm in ['W1','W2']:
        z=model.forecast(h,later,wm);a=z['metadata']['temporal_selected_action']
        hz,lz,cap=action_zones(later,wm,a)
        assert z['hod_zone']==hz and z['lod_zone']==lz
        assert z['predictive_rectangle_mass'] is None and z['state_probabilities'] is None
        for lo,hi in [hz,lz]:assert hi-lo<=cap and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):model.scores([{**r,'end':later['cutoff']+pd.Timedelta(days=1)} for r in h],later,'W1')
    with pytest.raises(ValueError,match='Backward'):model.scores(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')
    with pytest.raises(ValueError,match='reserve'):model.scores(h,{**q,'session':'2025-01-01'},'W1')


def test_permutation_preserves_values_targets_scale_and_initialization(monkeypatch):
    monkeypatch.setattr(module,'minimize',finite_limit_result)
    h,q=fixture();a=TemporalCoverageRectangle(['x'],'chronological');b=TemporalCoverageRectangle(['x'],'permuted')
    a.scores(h,q,'W1');b.scores(h,q,'W1')
    for k in ['median','scale','theta']:assert np.array_equal(a.fits['W1'][k],b.fits['W1'][k])
    assert np.array_equal(np.sort(sequence(q),axis=0),np.sort(sequence(q)[PERMUTATION],axis=0))
    reward=coverage_embedding(h)[:,:64]
    assert np.array_equal(a.fits['W1']['theta'],initial_parameters(reward))


def test_finite_abnormal_status_is_usable_without_convergence_claim(monkeypatch):
    def abnormal(*args,**kwargs):
        result=finite_limit_result(*args,**kwargs)
        result.status=2;result.message='ABNORMAL line-search fixture';result.nit=3
        return result
    monkeypatch.setattr(module,'minimize',abnormal)
    h,q=fixture();scores,meta,_=TemporalCoverageRectangle(['x'],'chronological').scores(h,q,'W1')
    assert scores is not None and not meta['temporal_fallback']
    assert meta['temporal_optimizer_status']==2 and meta['temporal_parameters_finite']
    assert not meta['temporal_optimizer_success'] and meta['temporal_nonconverged_parameters_usable']


@pytest.mark.parametrize('reason',['incomplete','short','error','nonfinite'])
def test_fallback_exact_scott_and_baseline_prepared_on_incomplete_query(monkeypatch,reason):
    h,q=fixture();model=TemporalCoverageRectangle(['x'],'chronological');old=SmoothRectangle(['x'],'scott')
    monkeypatch.setattr(module,'minimize',finite_limit_result)
    if reason=='incomplete':q['features']['prefix_h0_range']=None
    if reason=='short':h=h[:100]
    if reason=='error':
        def fail(*args,**kwargs):raise FloatingPointError('fixture')
        monkeypatch.setattr(module,'minimize',fail)
    if reason=='nonfinite':
        def fail(*args,**kwargs):return SimpleNamespace(x=np.full(722,np.nan),success=False,status=2,nit=1,nfev=2,message='fixture')
        monkeypatch.setattr(module,'minimize',fail)
    z=model.forecast(h,q,'W1');ref=old.forecast(h,q,'W1')
    assert z['metadata']['temporal_fallback'] and model.model.month==old.model.month
    for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(z[k],ref[k])


def test_baseline_exact_and_incomplete_history_not_imputed_into_sequence(monkeypatch):
    monkeypatch.setattr(module,'minimize',finite_limit_result)
    h,q=fixture();h[0]['features']['prefix_h2_rv']=None
    new=TemporalCoverageRectangle(['x'],'baseline');old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=new.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[k],b[k])
    cnn=TemporalCoverageRectangle(['x'],'chronological');_,meta,_=cnn.scores(h,q,'W1')
    assert meta['temporal_complete_training_sequences']==len(h)-1
