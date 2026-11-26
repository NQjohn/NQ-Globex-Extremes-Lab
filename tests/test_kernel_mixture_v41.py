import copy
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest
from scipy.special import ndtr
from scipy.integrate import quad
import src.models.kernel_mixture_v41 as module
from src.models.kernel_mixture_v41 import (kernel_bandwidth,mixed_log_density,source_candidate_grid,
    source_mass_grid,stacking_objective,stacking_derivative,mixture_log_values,KernelMixtureRectangle,SOURCES)
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def fixture(n=90):
    h,q=copy.deepcopy(sample_rows())
    for i,r in enumerate(h):r['features']['z']=float(np.sin(i))
    q['features']=copy.deepcopy(h[-1]['features'])
    archive=[]
    for i,r in enumerate(h[:n]):
        sources={}
        for j,key in enumerate(SOURCES):
            sources[key]=dict(forecast_available=True,log_density_at_truth=float(-.2-.01*(i%7)-.3*j),
                log_density_is_zero=False,model_fit_cutoff=r['cutoff']-pd.Timedelta(hours=1),
                training_latest_end=r['cutoff']-pd.Timedelta(days=1))
        archive.append(dict(session=r['session'],mode='midnight',cutoff=r['cutoff'],end=r['end'],
            label_available_at=r['end'],forecast_available_at=r['cutoff'],feature_source_latest=r['cutoff']-pd.Timedelta(minutes=5),
            target_certifiable=True,sources=sources))
    return h,q,archive,{SOURCES[0]:['x'],SOURCES[1]:['z']}


def test_mixed_measure_all_four_strata_pdf_and_mass_normalization():
    y=np.array([[0,0],[.8,0],[0,1.2],[.8,1.2]]);w=np.array([.1,.2,.3,.4]);b=np.array([.4,.6])
    def density(value):return np.exp(mixed_log_density(y,w,b,value))
    def trunc(x,c,s):return np.exp(-.5*((x-c)/s)**2)/(np.sqrt(2*np.pi)*s*ndtr(c/s))
    assert density([0,0])==pytest.approx(.1)
    assert density([.7,0])==pytest.approx(.2*trunc(.7,.8,.4))
    assert density([0,1.1])==pytest.approx(.3*trunc(1.1,1.2,.6))
    assert density([.7,1.1])==pytest.approx(.4*trunc(.7,.8,.4)*trunc(1.1,1.2,.6))
    # Independent quadrature of both continuous marginals gives the joint mass.
    mh=quad(lambda x:trunc(x,.8,.4),0,np.inf)[0];ml=quad(lambda x:trunc(x,1.2,.6),0,np.inf)[0]
    assert .1+.2*mh+.3*ml+.4*mh*ml==pytest.approx(1,abs=1e-9)


def test_atom_threshold_small_bandwidth_floor_and_extreme_finite_log_not_clipped():
    assert mixed_log_density(np.array([[1e-9,0.]]),[1.],[.1,.1],[1e-9,0.])==0
    assert np.isneginf(mixed_log_density(np.array([[0.,0.]]),[1.],[.1,.1],[2e-9,0.]))
    a=mixed_log_density(np.array([[1.,0.]]),[1.],[1e-12,.1],[1.,0.])
    b=mixed_log_density(np.array([[1.,0.]]),[1.],[1e-8,.1],[1.,0.])
    assert a==b
    value=mixed_log_density(np.array([[1.,0.]]),[1.],[.1,.1],[100.,0.])
    assert np.isfinite(value) and value < -1000


def test_source_grid_bandwidth_and_cdf_reproduce_original_scott():
    h,q,_,_=fixture();model=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        forecast=model.forecast(h,q,wm);y,w=model.y,model.w
        b=kernel_bandwidth(y,w,q['atr']);assert np.array_equal(b,forecast['metadata']['kernel_bandwidth_atr'])
        h0,l1,span,cap=source_candidate_grid(y,w,q,wm);mass=source_mass_grid(y,w,b,q,h0,l1,span)
        i,j=np.unravel_index(np.argmax(mass),mass.shape)
        assert forecast['hod_zone']==(h0[i],h0[i]+span) and forecast['lod_zone']==(l1[j]-span,l1[j])
        assert forecast['predictive_rectangle_mass']==mass[i,j]


def test_mixture_retains_two_bandwidths_instead_of_one_average():
    y=np.array([[.2,.3],[1.,1.3]]);w=np.array([.4,.6]);b1=np.array([.1,.2]);b2=np.array([.8,.9])
    _,q,_,_=fixture();h0=np.array([q['observed'][0]+20]);l1=np.array([q['observed'][1]-20])
    a=source_mass_grid(y,w,b1,q,h0,l1,25);b=source_mass_grid(y,w,b2,q,h0,l1,25)
    averaged=source_mass_grid(y,w,(b1+b2)/2,q,h0,l1,25)
    assert not np.allclose(.5*a+.5*b,averaged)


def test_convex_objective_gradient_endpoints_and_double_zero_constant():
    logs=np.array([[0.,-.7],[-2.,0.],[float('-inf'),-.3],[float('-inf'),float('-inf')]])
    a=.37;eps=1e-6
    numerical=(stacking_objective(a+eps,logs)-stacking_objective(a-eps,logs))/(2*eps)
    assert numerical==pytest.approx(stacking_derivative(a,logs),abs=1e-8)
    assert (stacking_derivative(a+eps,logs)-stacking_derivative(a-eps,logs))/(2*eps)>0
    assert np.isposinf(stacking_derivative(1,logs))
    assert np.isneginf(stacking_derivative(0,np.array([[0.,float('-inf')]])))
    zero=np.full((3,2),float('-inf'))
    assert stacking_objective(.5,zero)==pytest.approx(-np.log(1e-12))
    assert stacking_derivative(.5,zero)==0 and np.isneginf(mixture_log_values(.5,zero)).all()
    assert stacking_objective(.5,np.full((2,2),-1000.))==pytest.approx(1000)


@pytest.mark.parametrize('winner',[0.,1.])
def test_finite_boundary_optimum_evaluated_explicitly(winner):
    h,q,a,columns=fixture()
    for r in a:
        r['sources'][SOURCES[int(winner==0)]]['log_density_at_truth']=0.
        r['sources'][SOURCES[int(winner==1)]]['log_density_at_truth']=-1000.
    model=KernelMixtureRectangle([],'learned',columns,archive_rows=a)
    alpha,meta=model.fit_alpha(q)
    assert alpha==winner and meta['kernel_alpha_fallback_reason'] is None


def test_forecast_direct_current_and_fresh_future_poison_fences_cache_caps():
    h,q,a,columns=fixture();future=copy.deepcopy(a[0]);future.update(session=q['session'],cutoff=q['cutoff'],
        end=q['cutoff']+pd.Timedelta(hours=17),label_available_at=q['cutoff']+pd.Timedelta(hours=17))
    poison=copy.deepcopy(future);poison['target_certifiable']=True
    for source in poison['sources'].values():source.update(log_density_at_truth=float('nan'),log_density_is_zero=False)
    m=KernelMixtureRectangle([],'learned',columns,archive_rows=a+[future])
    other=KernelMixtureRectangle([],'learned',columns,archive_rows=a+[poison])
    p=m.forecast(h,q,'W1');pp=other.forecast(h,q,'W1')
    assert p['metadata']['kernel_mixture_alpha']==pp['metadata']['kernel_mixture_alpha']
    assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
    poisoned={**q,'hod':-1e30,'lod':1e30,'future_hod':1e40,'future_lod':-1e40,'true_extension_state':99,'training_valid':False}
    pq=m.forecast(h,poisoned,'W1');assert p['hod_zone']==pq['hod_zone'] and p['lod_zone']==pq['lod_zone']
    cache=m.alpha_cache;later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    m.forecast(h,later,'W1');assert m.alpha_cache is cache
    for wm in ['W1','W2']:
        output=m.forecast(h,later,wm)
        for lo,hi in [output['hod_zone'],output['lod_zone']]:assert hi-lo<=output['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=output['predictive_rectangle_mass']<=1+1e-12
        assert np.sum(output['state_probabilities'])==pytest.approx(1)
    with pytest.raises(ValueError,match='Future'):m.forecast([{**r,'end':later['cutoff']+pd.Timedelta(days=1)} for r in h],later,'W1')
    with pytest.raises(ValueError,match='Backward'):m.forecast(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')
    with pytest.raises(ValueError,match='native'):m.forecast(h,{**later,'native_texture_assumed_available_at':later['cutoff']+pd.Timedelta(seconds=1)},'W1')


@pytest.mark.parametrize('kind,source',[('reference',SOURCES[0]),('native',SOURCES[1])])
def test_exact_source_controls_without_archive(kind,source):
    h,q,_,columns=fixture();new=KernelMixtureRectangle([],kind,columns,archive_path='missing_before_phase_A.json')
    old=SmoothRectangle(columns[source],'scott')
    for wm in ['W1','W2']:
        a=new.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[key],b[key])


@pytest.mark.parametrize('case',['short','all_zero','optimizer_error'])
def test_prior_fallback_matches_fixed_half_without_creating_density_support(monkeypatch,case):
    h,q,a,columns=fixture()
    if case=='short':a=a[:20]
    if case=='all_zero':
        for row in a:
            for source in row['sources'].values():source.update(log_density_at_truth=None,log_density_is_zero=True)
    if case=='optimizer_error':
        def fail(*args,**kwargs):raise FloatingPointError('fixture')
        monkeypatch.setattr(module,'minimize_scalar',fail)
    learned=KernelMixtureRectangle([],'learned',columns,archive_rows=a);fixed=KernelMixtureRectangle([],'fixed',columns)
    for wm in ['W1','W2']:
        x=learned.forecast(h,q,wm);y=fixed.forecast(h,q,wm)
        assert x['metadata']['kernel_mixture_alpha']==.5
        for key in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(x[key],y[key])


def test_frozen_bounded_optimizer_options(monkeypatch):
    def fake(fun,args,bounds,method,options):
        assert fun is stacking_objective and bounds==(0.,1.) and method=='bounded'
        assert options==dict(maxiter=2000,xatol=1e-10)
        return SimpleNamespace(x=.4,success=False,status=1,nit=2000,nfev=2001,message='fixture')
    monkeypatch.setattr(module,'minimize_scalar',fake)
    h,q,a,columns=fixture();model=KernelMixtureRectangle([],'learned',columns,archive_rows=a)
    alpha,meta=model.fit_alpha(q)
    assert 0<=alpha<=1 and meta['kernel_alpha_nonconverged_parameters_usable']
