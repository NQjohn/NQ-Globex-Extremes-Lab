import copy
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest
import src.models.physical_context_v38 as module
from src.models.physical_context_v38 import (PhysicalContextRectangle,geometry,masked_skip,
    logits,loss_gradient,initial_context_parameters)
from src.models.temporal_coverage_v36 import logits as old_logits,loss_gradient as old_loss,initial_parameters
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.models.distribution_forest_v15 import coverage_embedding
from src.models.coverage_policy_v35 import action_zones
from tests.test_temporal_coverage_v36 import fixture


def finite_optimizer(fun,theta,args,jac,method,options):
    assert jac is True and method=='L-BFGS-B'
    assert options==dict(maxiter=2000,ftol=1e-9,gtol=1e-6,maxls=20)
    return SimpleNamespace(x=theta,success=False,status=1,nit=2000,nfev=2100,message='limit fixture')


def test_914_gradient_all_coordinates_with_skip_and_ridge():
    rng=np.random.default_rng(14);x=rng.normal(size=(3,6,4));s=rng.normal(size=(3,3))
    r=rng.integers(0,2,size=(3,64));theta=initial_context_parameters(r)+rng.normal(0,.01,914)
    value,g=loss_gradient(theta,x,s,r);numerical=np.empty(914);eps=1e-6
    for i in range(914):
        a=theta.copy();b=theta.copy();a[i]+=eps;b[i]-=eps
        numerical[i]=(loss_gradient(a,x,s,r)[0]-loss_gradient(b,x,s,r)[0])/(2*eps)
    assert np.isfinite(value) and np.allclose(g,numerical,rtol=2e-5,atol=2e-7)


def test_zero_skip_initialization_preserves_722_core_and_blank_invariance():
    rng=np.random.default_rng(8);x=rng.normal(size=(4,6,4));r=rng.integers(0,2,size=(4,64))
    old=initial_parameters(r);new=initial_context_parameters(r)
    assert np.array_equal(new[:658],old[:658]) and np.array_equal(new[850:],old[658:])
    assert np.array_equal(new[658:850],np.zeros(192))
    z=np.zeros((4,3));a,ga=loss_gradient(new,x,z,r);b,gb=old_loss(old,x,r)
    assert abs(a-b)<1e-12 and np.allclose(logits(new,x,z),old_logits(old,x),atol=1e-12,rtol=0)
    assert np.allclose(np.r_[ga[:658],ga[850:]],gb,atol=1e-12,rtol=0)
    new[658:850]=rng.normal(size=192)
    s1=rng.normal(size=(4,3));s2=rng.normal(size=(4,3))
    med=np.array([.2,.5,.3]);scale=np.array([.1,2.,1.])
    assert np.array_equal(logits(new,x,masked_skip(s1,med,scale,'blank')),logits(new,x,masked_skip(s2,med,scale,'blank')))
    assert not np.allclose(logits(new,x,masked_skip(s1,med,scale,'physical')),logits(new,x,masked_skip(s2,med,scale,'physical')))


def test_known_physical_formulas_and_reward_menu_use_own_tick_cap():
    h,q=fixture()
    for r in h[:3]:
        for wi,wm in enumerate(['W1','W2']):
            cap=50 if wm=='W1' else 50*r['anchor']/27000
            expected=[np.floor(cap*4)/4/r['atr'],(r['observed'][0]-r['anchor'])/r['atr'],(r['anchor']-r['observed'][1])/r['atr']]
            assert np.array_equal(geometry(r,wm),expected)
            reward=coverage_embedding([r])[0,wi*64:(wi+1)*64]
            for a in range(64):
                hz,lz,_=action_zones(r,wm,a)
                assert reward[a]==(hz[0]<=r['hod']<=hz[1] and lz[0]<=r['lod']<=lz[1])
    with pytest.raises(ValueError):geometry({**q,'observed':[q['anchor']-1,q['anchor']-2]},'W1')


@pytest.mark.parametrize('kind',['blank','physical'])
def test_direct_label_poison_month_cache_causal_scopes_and_caps(monkeypatch,kind):
    monkeypatch.setattr(module,'minimize',finite_optimizer)
    h,q=fixture();original=copy.deepcopy(h);model=PhysicalContextRectangle(['x'],kind)
    a,meta,_=model.scores(h,q,'W1')
    poison={**q,'hod':-1e30,'lod':1e30,'future_hod':1e40,'future_lod':-1e40,'true_extension_state':99,'training_valid':False}
    b,_,_=model.scores(h,poison,'W1');assert np.array_equal(a,b) and h==original
    assert meta['temporal_parameter_count']==914 and meta['temporal_optimizer_budget']==2000
    assert meta['temporal_nonconverged_parameters_usable'] and not meta['temporal_fallback']
    later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    old=model.fits['W1'];model.scores(h[1:],later,'W1');assert model.fits['W1'] is old
    for wm in ['W1','W2']:
        p=model.forecast(h,later,wm)
        assert p['predictive_rectangle_mass'] is None and p['state_probabilities'] is None
        for lo,hi in [p['hod_zone'],p['lod_zone']]:assert hi-lo<=p['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):model.scores([{**r,'end':later['cutoff']+pd.Timedelta(days=1)} for r in h],later,'W1')
    with pytest.raises(ValueError,match='Backward'):model.scores(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')
    with pytest.raises(ValueError,match='reserve'):model.scores(h,{**q,'session':'2025-01-01'},'W1')


def test_true_skip_scalers_and_initialization_identical_between_matched_modes(monkeypatch):
    monkeypatch.setattr(module,'minimize',finite_optimizer)
    h,q=fixture();a=PhysicalContextRectangle(['x'],'blank');b=PhysicalContextRectangle(['x'],'physical')
    _,ma,_=a.scores(h,q,'W1');_,mb,_=b.scores(h,q,'W1')
    values=np.array([geometry(r,'W1') for r in h]);median=np.median(values,axis=0)
    iqr=np.quantile(values,.75,axis=0)-np.quantile(values,.25,axis=0);scale=np.where(iqr>1e-6,iqr,1.)
    for k in ['median','scale','skip_median','skip_scale','theta']:assert np.array_equal(a.fits['W1'][k],b.fits['W1'][k])
    assert np.array_equal(a.fits['W1']['skip_median'],median) and np.array_equal(a.fits['W1']['skip_scale'],scale)
    assert ma['physical_context_query_skip']==[0,0,0]
    assert np.array_equal(mb['physical_context_query_skip'],(geometry(q,'W1')-median)/scale)


@pytest.mark.parametrize('reason',['short','incomplete','nonfinite'])
def test_fallback_exact_022_with_baseline_prepared(monkeypatch,reason):
    h,q=fixture();monkeypatch.setattr(module,'minimize',finite_optimizer)
    if reason=='short':h=h[:100]
    if reason=='incomplete':q['features']['prefix_h0_rv']=None
    if reason=='nonfinite':
        def fail(*args,**kwargs):return SimpleNamespace(x=np.full(914,np.nan),success=False,status=2,nit=1,nfev=1,message='fixture')
        monkeypatch.setattr(module,'minimize',fail)
    model=PhysicalContextRectangle(['x'],'physical');old=SmoothRectangle(['x'],'scott')
    p=model.forecast(h,q,'W1');ref=old.forecast(h,q,'W1')
    assert p['metadata']['temporal_fallback'] and model.model.month==old.model.month
    for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],ref[k])


def test_baseline_exact_original_scott():
    h,q=fixture();new=PhysicalContextRectangle(['x'],'baseline');old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        p=new.forecast(h,q,wm);ref=old.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],ref[k])
