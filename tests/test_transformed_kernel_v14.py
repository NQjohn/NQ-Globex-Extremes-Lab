import numpy as np
import pytest
import pandas as pd
from scipy.integrate import quad
from scipy.stats import norm
from scipy.special import ndtr
from src.models.transformed_kernel_v14 import transformed_mass,transform,TransformedKernel
from tests.test_honest_density_v11 import sample_rows


@pytest.mark.parametrize('kind',['log','sqrt'])
def test_density_integral_and_atoms(kind):
    centers=np.array([0,.02,.5,2]); starts=np.array([0,.1,1]); b=.25; span=.5
    m=transformed_mass(starts,span,centers,b,kind)
    assert np.array_equal(m[:,0],[1,0,0])
    for i,s in enumerate(starts):
        for j,c in enumerate(centers[1:],1):
            z=float(transform(c,kind))
            def density(v):
                derivative=1/(1+v) if kind=='log' else 1/(2*np.sqrt(v))
                return norm.pdf((transform(v,kind)-z)/b)/b/ndtr(z/b)*derivative
            expected=quad(density,s,s+span,epsabs=1e-10)[0]
            assert m[i,j]==pytest.approx(expected,abs=1e-8)
    assert np.allclose(transformed_mass([0],1e6,centers,b,kind),1)


@pytest.mark.parametrize('kind',['log','sqrt'])
def test_causal_forecast_and_caps(kind):
    history,q=sample_rows(); model=TransformedKernel(['x'],kind)
    for wm,cap in [('W1',50),('W2',50*q['anchor']/27000)]:
        p=model.forecast(history,q,wm)
        poison=model.forecast(history,{**q,'hod':-1e20,'lod':1e20},wm)
        assert p['hod_zone']==poison['hod_zone'] and p['lod_zone']==poison['lod_zone']
        assert 0<=p['predictive_rectangle_mass']<=1+1e-12
        for lo,hi in [p['hod_zone'],p['lod_zone']]:
            assert hi-lo<=cap and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):
        model.forecast([{**history[0],'end':q['cutoff']+pd.Timedelta(days=1)}],q,'W1')
    with pytest.raises(ValueError,match='Backward'):
        model.forecast(history,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')
