import copy
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest
import src.models.state_calibration_v40 as module
from src.models.state_calibration_v40 import (loss_gradient,calibrated_probabilities,reweight_states,
    StateCalibrationDistribution,StateCalibrationRectangle,ArchivedForecast)
from src.models.extension_distributions import MonthlyDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def archive_fixture(n=100):
    h,q=copy.deepcopy(sample_rows());rng=np.random.default_rng(40);rows=[]
    for i,r in enumerate(h):
        if i%4 not in (1,3):r['hod']=r['observed'][0]
        if i%4 not in (2,3):r['lod']=r['observed'][1]
    for i,r in enumerate(h[:n]):
        rows.append(dict(session=r['session'],mode='midnight',contract='synthetic',cutoff=r['cutoff'],end=r['end'],
            label_available_at=r['end'],forecast_available_at=r['cutoff'],feature_source_latest=r['cutoff']-pd.Timedelta(minutes=5),
            forecast_available=True,state_probabilities=rng.dirichlet(np.ones(4)).tolist(),realized_state=i%4,
            state_certifiable=True,training_latest_end=r['cutoff']-pd.Timedelta(days=1),
            model_fit_cutoff=r['cutoff']-pd.Timedelta(hours=1),reason=None,source='synthetic_prior_forecast_fixture'))
    return h,q,rows


@pytest.mark.parametrize('kind,dimensions',[('bias',3),('matrix',15)])
def test_calibration_gradient_all_coordinates(kind,dimensions):
    rng=np.random.default_rng(1);p=rng.dirichlet(np.ones(4),size=9);truth=rng.integers(0,4,size=9)
    theta=rng.normal(0,.2,size=dimensions);value,g=loss_gradient(theta,p,truth,kind);num=np.empty(dimensions)
    for j in range(dimensions):
        a=theta.copy();b=theta.copy();a[j]+=1e-6;b[j]-=1e-6
        num[j]=(loss_gradient(a,p,truth,kind)[0]-loss_gradient(b,p,truth,kind)[0])/(2e-6)
    assert np.isfinite(value) and np.allclose(g,num,rtol=2e-5,atol=1e-8)
    assert np.allclose(calibrated_probabilities(p,np.zeros(dimensions),kind),p,rtol=0,atol=1e-14)


def test_zero_support_projection_and_within_state_ratios_without_mutation():
    y=np.array([[0,0],[0,0],[1,0],[2,0],[0,2]],float);w=np.array([.1,.2,.3,.4,0.]);old=w.copy();points=y.copy()
    requested=np.array([.2,.3,.1,.4]);updated,p,q,support,removed=reweight_states(y,w,requested)
    assert np.array_equal(w,old) and np.array_equal(y,points)
    assert np.array_equal(support,[True,True,False,False]) and removed==pytest.approx(.5)
    assert np.allclose(q,[.4,.6,0,0]) and updated.sum()==pytest.approx(1)
    assert updated[0]/updated[1]==pytest.approx(w[0]/w[1])
    assert updated[2]/updated[3]==pytest.approx(w[2]/w[3]) and updated[4]==0
    identity,*_=reweight_states(y,w,calibrated_probabilities(p,np.zeros(15),'matrix')[0])
    assert np.allclose(identity,w,rtol=0,atol=1e-14)
    with pytest.raises(FloatingPointError):reweight_states(y,w,[0,0,.5,.5])


@pytest.mark.parametrize('kind',['bias','matrix'])
def test_direct_query_and_fresh_future_archive_poison_cache_scope_and_caps(kind):
    h,q,archive=archive_fixture();original=copy.deepcopy(h)
    future=dict(archive[0],session=q['session'],cutoff=q['cutoff'],end=q['cutoff']+pd.Timedelta(hours=17),
        label_available_at=q['cutoff']+pd.Timedelta(hours=17),forecast_available_at=q['cutoff'],
        state_probabilities=[.1,.2,.3,.4],realized_state=3)
    poisoned_future={**future,'state_probabilities':[float('nan')]*4,'realized_state':999,'state_certifiable':True}
    a=StateCalibrationDistribution(['x'],kind,archive_rows=archive+[future])
    b=StateCalibrationDistribution(['x'],kind,archive_rows=archive+[poisoned_future])
    y,w,p,m=a.samples(h,q);yy,ww,pp,mm=b.samples(h,q)
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    assert np.array_equal(a.cache['beta'],b.cache['beta'])
    poison={**q,'hod':-1e30,'lod':1e30,'future_hod':1e40,'future_lod':-1e40,'true_extension_state':99,'training_valid':False}
    py,pw,prob,_=a.samples(h,poison)
    assert np.array_equal(y,py) and np.array_equal(w,pw) and np.array_equal(p,prob) and h==original
    assert m['state_calibration_samples']==100 and m['state_calibration_latest_end']<=q['cutoff']
    assert len(m['state_calibration_beta'])==(3 if kind=='bias' else 15)
    cache=a.cache;later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    a.samples(h,later);assert a.cache is cache
    with pytest.raises(ValueError,match='Future'):a.samples([{**r,'end':later['cutoff']+pd.Timedelta(days=1)} for r in h],later)
    with pytest.raises(ValueError,match='Backward'):a.samples(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)})
    with pytest.raises(ValueError,match='reserve'):a.samples(h,{**q,'session':'2025-01-01'})
    model=StateCalibrationRectangle(['x'],kind,archive_rows=archive)
    predictions=[model.forecast(h,q,wm) for wm in ['W1','W2']]
    assert np.array_equal(predictions[0]['state_probabilities'],predictions[1]['state_probabilities'])
    for z in predictions:
        for lo,hi in [z['hod_zone'],z['lod_zone']]:assert hi-lo<=z['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=z['predictive_rectangle_mass']<=1+1e-12


def test_archive_state_access_and_closed_source_fences():
    h,q,archive=archive_fixture()
    record=ArchivedForecast({'realized_state':2,'state_certifiable':True},q['cutoff']+pd.Timedelta(hours=17),q['cutoff']+pd.Timedelta(hours=17))
    with pytest.raises(ValueError,match='Unclosed'):record.closed_state(q['cutoff'])
    archive[0]['model_fit_cutoff']=archive[0]['cutoff']+pd.Timedelta(minutes=1)
    model=StateCalibrationDistribution(['x'],'bias',archive_rows=archive)
    with pytest.raises(ValueError,match='Future archive'):model.samples(h,q)


@pytest.mark.parametrize('reason',['cold','nonfinite','exception'])
def test_calibration_fallback_exact_baseline(monkeypatch,reason):
    h,q,archive=archive_fixture()
    if reason=='cold':archive=archive[:20]
    if reason=='nonfinite':
        def fail(*args,**kwargs):return SimpleNamespace(x=np.full(3,np.nan),success=False,status=2,nit=1,nfev=1,message='fixture')
        monkeypatch.setattr(module,'minimize',fail)
    if reason=='exception':
        def fail(*args,**kwargs):raise FloatingPointError('fixture')
        monkeypatch.setattr(module,'minimize',fail)
    model=StateCalibrationRectangle(['x'],'bias',archive_rows=archive);old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=model.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[k],b[k])
        assert a['metadata']['state_calibration_fallback']


def test_baseline_does_not_need_archive_and_original_pairs_are_preserved():
    h,q,archive=archive_fixture();new=StateCalibrationRectangle(['x'],'baseline',archive_path='nonexistent_before_phase_A.json')
    old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=new.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[k],b[k])
    model=StateCalibrationDistribution(['x'],'matrix',archive_rows=archive);base=MonthlyDistribution(['x'],'leaf_forest',manage_threads=False)
    y,w,p,m=model.samples(h,q);by,bw,bp,bm=base.samples(h,q)
    assert np.array_equal(y,by) and model.base.meta==base.meta


def test_optimizer_options_and_finite_nonconvergence_are_explicit(monkeypatch):
    def limited(fun,theta,args,jac,method,options):
        assert jac and method=='L-BFGS-B' and options==dict(maxiter=2000,ftol=1e-12,gtol=1e-8,maxls=20)
        return SimpleNamespace(x=theta,success=False,status=1,nit=2000,nfev=2100,message='limit fixture')
    monkeypatch.setattr(module,'minimize',limited)
    h,q,archive=archive_fixture();model=StateCalibrationDistribution(['x'],'matrix',archive_rows=archive)
    _,_,_,meta=model.samples(h,q)
    assert not meta['state_calibration_fallback'] and meta['state_calibration_nonconverged_parameters_usable']
    assert not meta['state_calibration_optimizer_success']
