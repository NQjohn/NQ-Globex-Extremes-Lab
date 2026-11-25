import numpy as np
import pandas as pd
import pytest
from src.models.density_pool_v21 import pool_weights,PRIOR_SHARE,DensityPoolRectangle,DensityPool
from src.models.extension_distributions import target_pairs
from types import SimpleNamespace
from tests.test_honest_density_v11 import sample_rows


def test_mass_pool_formulas_and_degenerate_members():
    a=np.array([[.9,.1,0],[.1,.1,.8]])
    b=(1-PRIOR_SHARE)*a+PRIOR_SHARE/3
    assert np.allclose(pool_weights(a,'linear'),b.mean(axis=0))
    expected=np.sqrt(b[0]*b[1]);expected/=expected.sum()
    assert np.allclose(pool_weights(a,'logarithmic'),expected)
    assert np.allclose(pool_weights(a,'reference'),b[0])
    for rule in ['linear','logarithmic','reference']:
        w=pool_weights(a,rule)
        assert (w>0).all() and w.sum()==pytest.approx(1)
    with pytest.raises(ValueError):pool_weights([[0,0]],'linear')
    with pytest.raises(ValueError):pool_weights([[np.nan,1]],'linear')


@pytest.mark.parametrize('rule',['linear','logarithmic','reference'])
def test_current_truth_poison_fences_and_width(rule):
    history,q=sample_rows()
    model=DensityPoolRectangle(['x'],[['x'],['x','missing'],['missing']],rule)
    for wm,cap in [('W1',50),('W2',50*q['anchor']/27000)]:
        p=model.forecast(history,q,wm)
        other=model.forecast(history,{**q,'hod':-1e20,'lod':1e20,'training_valid':False},wm)
        assert p['hod_zone']==other['hod_zone'] and p['lod_zone']==other['lod_zone']
        assert 0<=p['predictive_rectangle_mass']<=1+1e-12
        assert sum(p['state_probabilities'])==pytest.approx(1)
        for lo,hi in [p['hod_zone'],p['lod_zone']]:
            assert hi-lo<=cap and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):
        model.forecast([{**history[0],'end':q['cutoff']+pd.Timedelta(days=1)}],q,'W1')
    fresh=DensityPoolRectangle(['x'],[['x'],['x'],['x']],rule)
    with pytest.raises(ValueError,match='reserve'):
        fresh.forecast(history,{**q,'session':'2025-01-01'},'W1')
    with pytest.raises(ValueError,match='Backward'):
        model.forecast(history,{**q,'session':'2018-12-30','cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')


def test_support_misalignment_rejected_and_fallback_valid():
    history,q=sample_rows();model=DensityPool([['x'],['x'],['x']],'linear')
    y=target_pairs(history);bad=y.copy();bad[0,0]+=1
    meta=dict(model_fit_cutoff=q['cutoff'],training_latest_end=max(p['end'] for p in history),training_samples=len(history))
    def member(points):return SimpleNamespace(samples=lambda *args:(points,np.ones(len(points))/len(points),None,meta))
    model.models=[member(y),member(bad),member(y)]
    with pytest.raises(ValueError,match='align'):model.samples(history,q)
    fresh=DensityPool([['x'],['x'],['x']],'logarithmic')
    y,w,p,m=fresh.samples(history[:120],q)
    assert m['fallback'] and m['pool_members']==1 and w.sum()==pytest.approx(1)
