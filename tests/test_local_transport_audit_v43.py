import numpy as np
import pytest
from scripts.audit_local_transport_v43 import explicit_loo_ridge,manual_transport,manual_states,manual_scaler
from src.models.local_transport_v43 import loo_ridge_slope,transport_positive_support


def test_explicit_intercept_ridge_matches_centered_solver_without_excluded_label():
    rng=np.random.default_rng(312);x=rng.normal(size=(45,3));w=rng.uniform(.5,1.5,45)
    z=x@np.array([[.3,-.2],[.1,.4],[-.1,.2]])+rng.normal(0,.1,(45,2))
    own,neff,eligible,direct=explicit_loo_ridge(x,z,w,7)
    frozen,other,ok=loo_ridge_slope(x,z,w,7)
    assert eligible and ok and neff==other and abs(neff-direct)<1e-10
    assert np.allclose(own,frozen,rtol=0,atol=1e-12)
    poisoned=z.copy();poisoned[7]=1e20
    assert np.array_equal(explicit_loo_ridge(x,poisoned,w,7)[0],own)


def test_frozen_neff_eligibility_formula_does_not_replace_one_ulp_boundary():
    x=np.arange(63.,dtype=float).reshape(21,3);z=np.linspace(0,1,21);w=np.ones(21)
    _,rank,eligible,direct=explicit_loo_ridge(x,z,w,0)
    _,expected,ok=loo_ridge_slope(x,z,w,0)
    assert rank==expected and eligible==ok and rank>=20
    assert direct<20 and abs(rank-direct)<1e-10


def fixture():
    rng=np.random.default_rng(909);x=rng.normal(size=(166,3));y=np.zeros((166,2))
    y[:40,0]=np.exp(.4*x[:40,0]+.1*x[:40,1])
    y[40:80,1]=np.exp(.3*x[40:80,0]-.2*x[40:80,2])
    y[80:120]=np.exp(x[80:120,:2]@np.array([[.2,.1],[-.1,.3]]))
    w=np.full(166,1/166);w[[2,43,81]]=0;w/=w.sum()
    return y,w,x,np.array([.3,.7,-.4])


def test_full_transport_matches_with_states_zero_weights_and_pairs_preserved():
    y,w,x,q=fixture();manual,diagnostic=manual_transport(y,w,x,q)
    frozen,actual=transport_positive_support(y,w,x,q)
    assert np.allclose(manual,frozen,rtol=0,atol=1e-11)
    assert np.array_equal(manual_states(manual),manual_states(y))
    assert manual[w==0].tobytes()==y[w==0].tobytes()
    assert manual[manual_states(y)==0].tobytes()==y[manual_states(y)==0].tobytes()
    assert diagnostic['explicit_other_row_exclusions']==117
    assert diagnostic['explicit_ridge_solves']==117
    assert diagnostic['max_direct_neff_absolute_error']<1e-10
    assert actual['adjusted_rows']>0


def test_sparse_points_remain_bitwise_identity():
    rng=np.random.default_rng(82);x=rng.normal(size=(18,3));y=np.exp(x[:,:2]);w=np.full(18,1/18)
    result,diagnostic=manual_transport(y,w,x,np.ones(3))
    assert result.tobytes()==y.tobytes()
    assert diagnostic['explicit_ridge_solves']==0
    assert diagnostic['state_diagnostics']['3']['sparse_rows']==18


def test_numeric_failure_rolls_back_the_whole_state():
    rng=np.random.default_rng(83);x=rng.normal(size=(40,3));y=np.exp(np.column_stack([x[:,0],x[:,0]]))
    w=np.full(40,1/40);result,diagnostic=manual_transport(y,w,x,np.array([1e6,0.,0.]))
    frozen,actual=transport_positive_support(y,w,x,np.array([1e6,0.,0.]))
    assert result.tobytes()==frozen.tobytes()==y.tobytes()
    assert diagnostic['state_diagnostics']['3']['identity_fallback_reason']
    assert actual['state_diagnostics']['3']['identity_fallback_reason']
    assert diagnostic['max_abs_log_shift']==diagnostic['max_abs_displacement_atr']==0.


@pytest.mark.parametrize('desired_shift,publication',[(400.,None),(300.,dict(observed=[100.,-100.],atr=1e200))])
def test_finite_exp_with_unsafe_square_or_projection_still_rolls_back(desired_shift,publication):
    rng=np.random.default_rng(84);x=rng.normal(size=(40,3));y=np.exp(np.column_stack([x[:,0],x[:,0]]))
    w=np.full(40,1/40)
    slope,_,ok,_=explicit_loo_ridge(x,np.log(y),w,0);assert ok and slope[0,0]>0
    q=x[0]+np.array([desired_shift/slope[0,0],0.,0.])
    result,diagnostic=manual_transport(y,w,x,q,publication)
    frozen,actual=transport_positive_support(y,w,x,q,publication=publication)
    assert result.tobytes()==frozen.tobytes()==y.tobytes()
    assert diagnostic['state_diagnostics']['3']['attempted_rows']==1
    assert actual['state_diagnostics']['3']['identity_fallback_reason']


def test_manual_geometry_scaler_uses_true_median_iqr_and_strict_small_spread_rule():
    rows=[dict(observed=[103.+i,98.],anchor=100.,atr=10.+i) for i in range(5)]
    x,median,scale=manual_scaler(rows)
    raw=np.array([[(r['observed'][0]-100)/r['atr'],2/r['atr'],np.log(r['atr']/100)] for r in rows])
    assert np.allclose(median,np.median(raw,axis=0),rtol=0,atol=1e-15)
    assert np.allclose(scale,np.quantile(raw,.75,axis=0)-np.quantile(raw,.25,axis=0),rtol=0,atol=1e-15)
    assert np.allclose(x,(raw-median)/scale)
