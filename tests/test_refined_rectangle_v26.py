import numpy as np
import pandas as pd
import pytest
from src.models.refined_rectangle_v26 import mass_gradient,refine,RefinedRectangle
from src.models.smooth_rectangle_v12 import SmoothRectangle,interval_mass
from tests.test_honest_density_v11 import sample_rows


def test_mass_gradient_matches_cdf_and_finite_differences():
    y=np.array([[0.,1.],[.5,0.],[1.5,2.] ]);w=np.array([.2,.3,.5]);b=np.array([.3,.4]);x=np.array([.4,.7]);span=.5
    mass,g=mass_gradient(x,y,w,b,span)
    expected=(interval_mass([x[0]],span,y[:,0],b[0])*w)@interval_mass([x[1]],span,y[:,1],b[1]).T
    assert mass==pytest.approx(float(expected[0,0]))
    for j in range(2):
        d=np.zeros(2);d[j]=1e-6
        assert g[j]==pytest.approx((mass_gradient(x+d,y,w,b,span)[0]-mass_gradient(x-d,y,w,b,span)[0])/2e-6,abs=1e-8)


def test_refinement_against_tick_oracle_and_atoms():
    y=np.array([[.72,1.17],[.8,1.1],[.9,1.2]]);w=np.ones(3)/3;b=np.array([.12,.15]);span=.4;tick=.05
    x,m,_=refine(y,w,b,span,tick,[0,0])
    grid=np.arange(0,1.51,tick)
    exact=((interval_mass(grid,span,y[:,0],b[0])*w)@interval_mass(grid,span,y[:,1],b[1]).T).max()
    assert m==pytest.approx(exact,abs=1e-12)
    x,m,_=refine(np.zeros((3,2)),w,b,span,tick,[0,0])
    assert np.array_equal(x,[0,0]) and m==1


def test_control_parity_causal_and_mass_monotonicity():
    h,q=sample_rows();control=RefinedRectangle(['x'],'control');base=SmoothRectangle(['x'],'scott');model=RefinedRectangle(['x'],'refined')
    for wm in ['W1','W2']:
        old=base.forecast(h,q,wm);c=control.forecast(h,q,wm);p=model.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(old[key],c[key])
        pp=model.forecast(h,{**q,'hod':-1e12,'lod':1e12,'true_extension_state':99},wm)
        assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
        assert 1>=p['predictive_rectangle_mass']>=old['predictive_rectangle_mass']
        assert np.array_equal(p['state_probabilities'],old['state_probabilities'])
        for lo,hi in [p['hod_zone'],p['lod_zone']]:assert hi-lo<=p['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):
        model.forecast([{**h[0],'end':q['cutoff']+pd.Timedelta(days=1)}],q,'W1')
    with pytest.raises(ValueError,match='Final reserve'):model.forecast(h,{**q,'session':'2025-01-01'},'W1')
