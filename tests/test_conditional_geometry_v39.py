from types import SimpleNamespace
import copy
import numpy as np
import pandas as pd
import pytest
import src.models.conditional_geometry_v39 as module
from src.models.conditional_geometry_v39 import (ConditionalGeometryRectangle,initial_conditional_parameters,
    logits,loss_gradient)
from src.models.temporal_coverage_v36 import initial_parameters,logits as old_logits,loss_gradient as old_loss
from src.models.physical_context_v38 import logits as additive_logits
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_temporal_coverage_v36 import fixture


def finite_optimizer(fun,theta,args,jac,method,options):
    assert jac and method=='L-BFGS-B' and options==dict(maxiter=2000,ftol=1e-9,gtol=1e-6,maxls=20)
    _,gradient=fun(theta,*args)
    return SimpleNamespace(x=theta-.001*gradient,success=False,status=1,nit=2000,nfev=2100,message='limit fixture')


def test_all728_gradients_include_conditional_weights_and_ridge():
    rng=np.random.default_rng(39);x=rng.normal(size=(3,6,4));s=rng.normal(size=(3,3));r=rng.integers(0,2,size=(3,64))
    theta=initial_conditional_parameters(r)+rng.normal(0,.01,728)
    value,g=loss_gradient(theta,x,s,r);num=np.empty(728);eps=1e-6
    for i in range(728):
        a=theta.copy();b=theta.copy();a[i]+=eps;b[i]-=eps
        num[i]=(loss_gradient(a,x,s,r)[0]-loss_gradient(b,x,s,r)[0])/(2*eps)
    assert np.isfinite(value) and np.allclose(g,num,rtol=2e-5,atol=2e-7)


def test_zero_G_preserves_722_indices_and_blank_G_gradient_zero():
    rng=np.random.default_rng(9);x=rng.normal(size=(4,6,4));r=rng.integers(0,2,size=(4,64));s=rng.normal(size=(4,3))
    old=initial_parameters(r);new=initial_conditional_parameters(r)
    assert np.array_equal(new[:722],old) and np.array_equal(new[722:],np.zeros(6))
    assert np.allclose(logits(new,x,s),old_logits(old,x),atol=1e-12,rtol=0)
    value,g=loss_gradient(new,x,np.zeros((4,3)),r);original,og=old_loss(old,x,r)
    assert abs(value-original)<1e-12 and np.allclose(g[:722],og,atol=1e-12,rtol=0)
    assert np.array_equal(g[722:],np.zeros(6))


def test_conditional_bias_has_logit_cross_derivative_absent_additive_head():
    theta=np.zeros(728);theta[0]=1;theta[16]=.3;theta[18]=1;theta[722]=1
    additive=np.zeros(914);additive[0]=1;additive[16]=.3;additive[18]=1;additive[658]=.7
    def cross(parameters,forward):
        eps=1e-3;values={}
        for a in [-1,1]:
            for b in [-1,1]:
                x=np.zeros((1,6,4));x[0,0,0]=a*eps
                skip=np.array([[.2+b*eps,0,0]])
                values[a,b]=forward(parameters,x,skip)[0,0]
        return (values[1,1]-values[1,-1]-values[-1,1]+values[-1,-1])/(4*eps**2)
    assert abs(cross(theta,logits))>.05
    assert abs(cross(additive,additive_logits))<1e-6


@pytest.mark.parametrize('kind',['blank','physical'])
def test_direct_poison_cache_scope_and_cap_metadata(monkeypatch,kind):
    monkeypatch.setattr(module,'minimize',finite_optimizer)
    h,q=fixture();original=copy.deepcopy(h);model=ConditionalGeometryRectangle(['x'],kind)
    a,meta,_=model.scores(h,q,'W1')
    poison={**q,'hod':-1e30,'lod':1e30,'future_hod':1e40,'future_lod':-1e40,'true_extension_state':99,'training_valid':False}
    b,_,_=model.scores(h,poison,'W1');assert np.array_equal(a,b) and h==original
    assert meta['temporal_parameter_count']==728 and meta['temporal_optimizer_budget']==2000
    skip=np.array(meta['physical_context_query_skip'])
    assert np.array_equal(meta['conditional_shift'],skip@model.fits['W1']['theta'][722:].reshape(3,2))
    if kind=='blank':assert meta['conditional_shift']==[0,0] and np.array_equal(model.fits['W1']['theta'][722:],np.zeros(6))
    later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    fitted=model.fits['W1'];model.scores(h[1:],later,'W1');assert model.fits['W1'] is fitted
    for wm in ['W1','W2']:
        p=model.forecast(h,later,wm)
        assert p['predictive_rectangle_mass'] is None and p['state_probabilities'] is None
        for lo,hi in [p['hod_zone'],p['lod_zone']]:assert hi-lo<=p['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):model.scores([{**r,'end':later['cutoff']+pd.Timedelta(days=1)} for r in h],later,'W1')
    with pytest.raises(ValueError,match='Backward'):model.scores(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')
    with pytest.raises(ValueError,match='reserve'):model.scores(h,{**q,'session':'2025-01-01'},'W1')


def test_matched_real_scalers_support_and_initialization(monkeypatch):
    captured=[]
    def capture(*args,**kwargs):
        captured.append(args[1].copy());return finite_optimizer(*args,**kwargs)
    monkeypatch.setattr(module,'minimize',capture)
    h,q=fixture();a=ConditionalGeometryRectangle(['x'],'blank');b=ConditionalGeometryRectangle(['x'],'physical')
    _,ma,_=a.scores(h,q,'W1');_,mb,_=b.scores(h,q,'W1')
    for k in ['median','scale','skip_median','skip_scale']:assert np.array_equal(a.fits['W1'][k],b.fits['W1'][k])
    assert np.array_equal(captured[0],captured[1])
    assert ma['temporal_training_sessions_sha256']==mb['temporal_training_sessions_sha256']


@pytest.mark.parametrize('reason',['short','incomplete','nonfinite'])
def test_exact_fallback_and_baseline_cadence(monkeypatch,reason):
    monkeypatch.setattr(module,'minimize',finite_optimizer);h,q=fixture()
    if reason=='short':h=h[:100]
    if reason=='incomplete':q['features']['prefix_h2_range']=None
    if reason=='nonfinite':
        def fail(*args,**kwargs):return SimpleNamespace(x=np.full(728,np.nan),success=False,status=2,nit=1,nfev=1,message='fixture')
        monkeypatch.setattr(module,'minimize',fail)
    model=ConditionalGeometryRectangle(['x'],'physical');old=SmoothRectangle(['x'],'scott')
    p=model.forecast(h,q,'W1');ref=old.forecast(h,q,'W1')
    assert p['metadata']['temporal_fallback'] and model.model.month==old.model.month
    for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],ref[k])


def test_baseline_exact_original_scott():
    h,q=fixture();new=ConditionalGeometryRectangle(['x'],'baseline');old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        p=new.forecast(h,q,wm);ref=old.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],ref[k])
