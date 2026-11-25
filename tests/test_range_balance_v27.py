import numpy as np
import pandas as pd
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.range_balance_v27 import coordinates,RangeBalanceDistribution,RangeBalanceRectangle
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.models.extension_distributions import target_pairs


def test_coordinates_reconstruct_pairs_including_atoms():
    y=np.array([[0,0],[0,1],[2,0],[3,2],[.001,.002]])
    z=coordinates(y,'range_balance');total=np.expm1(z[:,0]);balance=z[:,1]
    recovered=np.column_stack([total*(1+balance)/2,total*(1-balance)/2])
    assert np.allclose(recovered,y,atol=1e-14) and np.all(np.abs(balance)<=1)
    assert np.array_equal(z[0],[0,0])
    with pytest.raises(ValueError):coordinates([[-1,0]],'range_balance')


def test_sides_exact_scott_control():
    h,q=sample_rows();a=SmoothRectangle(['x'],'scott');b=RangeBalanceRectangle(['x'],'sides')
    for wm in ['W1','W2']:
        p=a.forecast(h,q,wm);pp=b.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],pp[k])


def test_support_preserved_causality_caps_and_guards():
    h,q=sample_rows();d=RangeBalanceDistribution(['x'],'range_balance')
    y,w,prob,meta=d.samples(h,q)
    assert np.array_equal(y,target_pairs(h)) and w.sum()==pytest.approx(1) and prob.sum()==pytest.approx(1)
    assert meta['training_latest_end']<=meta['model_fit_cutoff']<=q['cutoff']
    model=RangeBalanceRectangle(['x'],'range_balance')
    for wm in ['W1','W2']:
        p=model.forecast(h,q,wm);pp=model.forecast(h,{**q,'hod':-1e12,'lod':1e12,'true_extension_state':99},wm)
        assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
        for lo,hi in [p['hod_zone'],p['lod_zone']]:assert hi-lo<=p['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=p['predictive_rectangle_mass']<=1+1e-12
    with pytest.raises(ValueError,match='Future'):d.samples([{**h[0],'end':q['cutoff']+pd.Timedelta(days=1)}]*60,q)
    with pytest.raises(ValueError,match='reserve'):d.samples(h,{**q,'session':'2025-01-01'})
    with pytest.raises(ValueError,match='Backward'):d.samples(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)})


def test_warmup_identical_for_both_coordinates():
    h,q=sample_rows();h=h[-100:]
    a=RangeBalanceDistribution(['x'],'sides').samples(h,q)
    b=RangeBalanceDistribution(['x'],'range_balance').samples(h,q)
    for i in range(3):assert np.array_equal(a[i],b[i])
    assert a[3]['fallback'] and b[3]['fallback']
