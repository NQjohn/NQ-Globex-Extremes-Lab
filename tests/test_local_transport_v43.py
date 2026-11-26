import copy
import numpy as np
import pandas as pd
import pytest
from src.models.local_transport_v43 import (loo_ridge_slope,transport_positive_support,
    LocalTransportDistribution,LocalTransportRectangle,physical_geometry)
from src.models.extension_distributions import MonthlyDistribution,states,target_pairs
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def fixture():
    h,q=copy.deepcopy(sample_rows())
    for i,r in enumerate(h):
        if i%4 not in (1,3):r['hod']=r['observed'][0]
        if i%4 not in (2,3):r['lod']=r['observed'][1]
    q['features']=copy.deepcopy(q['features'])
    return h,q


def test_loo_centered_ridge_matches_independent_intercept_solve_and_own_response_omitted():
    rng=np.random.default_rng(43);x=rng.normal(size=(50,3));z=rng.normal(size=(50,2));w=rng.uniform(.8,1.2,size=50)
    excluded=7;b,neff,eligible=loo_ridge_slope(x,z,w,excluded)
    keep=np.arange(50)!=excluded;v=w[keep]/w[keep].sum();d=np.column_stack([np.ones(49),x[keep]])
    expected=np.linalg.solve(neff*(d.T@(v[:,None]*d))+np.diag([0,10,10,10]),neff*d.T@(v[:,None]*z[keep]))
    assert eligible and neff==pytest.approx(1/np.sum(v*v))
    assert np.allclose(b,expected[1:],rtol=0,atol=1e-12)
    changed=z.copy();changed[excluded]+=100
    bb,nn,ok=loo_ridge_slope(x,changed,w,excluded)
    assert ok and nn==neff and np.allclose(b,bb,rtol=0,atol=1e-12)


def test_effective_other_size_not_raw_count_controls_sparse_identity():
    rng=np.random.default_rng(9);x=rng.normal(size=(60,3));z=rng.normal(size=(60,1));w=np.ones(60);w[0]=1000
    b,neff,eligible=loo_ridge_slope(x,z,w,1)
    assert len(x)-1>20 and neff<20 and not eligible and np.array_equal(b,np.zeros((3,1)))
    b,neff,eligible=loo_ridge_slope(x[:20],z[:20],np.ones(20),0)
    assert neff==pytest.approx(19) and not eligible
    # Equivalent formulas can straddle20 by a few ulps. The model's declared
    # rank-deletion ordering, not a new tolerance, determines admissibility.
    u=np.ones(21)/21;remaining=1-u[0];square=np.sum(u*u)-u[0]*u[0]
    frozen_neff=remaining*remaining/square
    _,neff,eligible=loo_ridge_slope(x[:21],z[:21],np.ones(21),0)
    direct=np.ones(20)/20
    assert neff==frozen_neff and eligible==(frozen_neff>=20)
    assert abs(neff-1/np.sum(direct*direct))<1e-12


def test_positive_transport_retains_states_zero_weights_pair_ids_and_inputs():
    rng=np.random.default_rng(12);x=rng.normal(size=(120,3));y=np.zeros((120,2))
    s=np.repeat(np.arange(4),30)
    for i,state in enumerate(s):
        if state&1:y[i,0]=np.exp(.4*x[i,0]+.1*rng.normal())
        if state&2:y[i,1]=np.exp(-.3*x[i,1]+.1*rng.normal())
    w=np.ones(120)/120;w[-1]=0;w/=w.sum();before_y=y.copy();before_w=w.copy()
    adjusted,info=transport_positive_support(y,w,x,np.array([.5,-.5,.2]))
    assert np.array_equal(states(adjusted),states(y)) and np.array_equal(adjusted[s==0],y[s==0])
    assert np.array_equal(adjusted[w==0],y[w==0]) and np.array_equal(y,before_y) and np.array_equal(w,before_w)
    assert info['adjusted_rows']>0
    positive=y>1e-9
    assert info['max_abs_log_shift']==np.max(np.abs(np.log(adjusted[positive])-np.log(y[positive])))
    assert info['max_abs_displacement_atr']==np.max(np.abs(adjusted-y))
    assert info['query_outside_support_range']==bool(np.any((np.array([.5,-.5,.2])<x.min(axis=0))|(np.array([.5,-.5,.2])>x.max(axis=0))))
    assert np.array_equal(np.bincount(states(adjusted),weights=w,minlength=4),np.bincount(states(y),weights=w,minlength=4))


def test_whole_state_identity_on_nonfinite_transport_without_clipping():
    rng=np.random.default_rng(17);x=rng.normal(size=(40,3));y=np.column_stack([np.exp(.4*x[:,0]),np.zeros(40)]);w=np.ones(40)/40
    adjusted,diagnostics=transport_positive_support(y,w,x,np.array([1e6,0,0]))
    assert np.array_equal(adjusted,y)
    assert diagnostics['state_diagnostics']['1']['identity_fallback_reason'] is not None
    assert diagnostics['state_diagnostics']['1']['adjusted_rows']==0
    assert diagnostics['max_abs_log_shift']==diagnostics['max_abs_displacement_atr']==0


def test_finite_exp_but_unsafe_square_or_projection_reverts_whole_state():
    rng=np.random.default_rng(17);x=rng.normal(size=(40,3));y=np.column_stack([np.exp(.4*x[:,0]),np.zeros(40)]);w=np.ones(40)/40
    slope,_,eligible=loo_ridge_slope(x,np.log(y[:,:1]),w,0);assert eligible
    direction=slope[:,0]/np.dot(slope[:,0],slope[:,0])
    query=x[0]+460*direction
    finite_value=np.exp(np.log(y[0,0])+(query-x[0])@slope[:,0])
    assert np.isfinite(finite_value) and finite_value>1e190
    adjusted,diagnostics=transport_positive_support(y,w,x,query)
    assert np.array_equal(adjusted,y) and diagnostics['max_abs_log_shift']==0
    query=x[0]+100*direction
    adjusted,diagnostics=transport_positive_support(y,w,x,query,publication={'observed':[10020.,9980.],'atr':1e300})
    assert np.array_equal(adjusted,y) and diagnostics['max_abs_displacement_atr']==0


def test_original_month_support_alignment_scaling_and_direct_query_poison():
    h,q=fixture();original=copy.deepcopy(h);model=LocalTransportDistribution(['x'],'loo')
    y,w,p,meta=model.samples(h,q);support=model.support_rows;raw=physical_geometry(support)
    assert np.array_equal(model.base.y,target_pairs(support))
    assert np.array_equal(model.median,np.median(raw,axis=0))
    iqr=np.quantile(raw,.75,axis=0)-np.quantile(raw,.25,axis=0)
    assert np.array_equal(model.scale,np.where(iqr<1e-6,1,iqr))
    poison={**q,'hod':-1e30,'lod':1e30,'future_hod':1e40,'future_lod':-1e40,'true_extension_state':99,'training_valid':False}
    yy,ww,pp,_=model.samples(h,poison)
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp) and h==original
    later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    model.samples(h[1:],later)
    assert model.support_rows is support and model.support_sessions==[r['session'] for r in h]
    assert meta['local_transport_original_neff']==pytest.approx(1/np.sum(w*w))


@pytest.mark.parametrize('kind',['baseline','zero'])
def test_baseline_and_zero_are_bitwise_original_scott(kind):
    h,q=fixture();new=LocalTransportRectangle(['x'],kind);old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=new.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[key],b[key])
    if kind=='zero':assert np.array_equal(new.model.base.y,new.y)


def test_loo_scope_atoms_weights_caps_and_small_history_passthrough():
    h,q=fixture();model=LocalTransportRectangle(['x'],'loo')
    predictions=[model.forecast(h,q,wm) for wm in ['W1','W2']]
    assert np.array_equal(predictions[0]['state_probabilities'],predictions[1]['state_probabilities'])
    for p in predictions:
        assert 0<=p['predictive_rectangle_mass']<=1+1e-12
        for lo,hi in [p['hod_zone'],p['lod_zone']]:assert hi-lo<=p['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):model.forecast([{**r,'end':q['cutoff']+pd.Timedelta(days=1)} for r in h],q,'W1')
    with pytest.raises(ValueError,match='Backward'):model.forecast(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')
    with pytest.raises(ValueError,match='reserve'):model.forecast(h,{**q,'session':'2025-01-01'},'W1')
    small=LocalTransportDistribution(['x'],'loo');base=MonthlyDistribution(['x'],'leaf_forest',manage_threads=False)
    y,w,p,m=small.samples(h[:100],q);yy,ww,pp,_=base.samples(h[:100],q)
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    assert m['local_transport_below180_fallback']
