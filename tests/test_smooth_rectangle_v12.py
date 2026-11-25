import numpy as np
import pytest
import pandas as pd
from scipy.integrate import quad
from scipy.stats import truncnorm
from src.models.smooth_rectangle_v12 import interval_mass,SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def test_mass_matches_integration_and_atoms():
    centers=np.array([0,.01,1,4]); starts=np.array([0,.25,1]); b=.3; span=.7
    mass=interval_mass(starts,span,centers,b)
    assert np.array_equal(mass[:,0],[1,0,0])
    for i,s in enumerate(starts):
        for j,c in enumerate(centers[1:],1):
            expected=quad(lambda z:truncnorm.pdf(z,-c/b,np.inf,loc=c,scale=b),s,s+span)[0]
            assert mass[i,j]==pytest.approx(expected,abs=1e-12)
    assert np.allclose(interval_mass([0],100,centers,b),1)


@pytest.mark.parametrize('rule',['scott','half_scott'])
def test_forecast_poison_and_cap(rule):
    history,q=sample_rows(); model=SmoothRectangle(['x'],rule)
    for wm,cap in [('W1',50),('W2',50*q['anchor']/27000)]:
        p=model.forecast(history,q,wm)
        pp=model.forecast(history,{**q,'hod':-1e9,'lod':1e9},wm)
        assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
        assert 0<=p['predictive_rectangle_mass']<=1+1e-12
        for lo,hi in [p['hod_zone'],p['lod_zone']]:
            assert hi-lo<=cap and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):
        model.forecast([{**history[0],'end':q['cutoff']+pd.Timedelta(days=1)}],q,'W1')
