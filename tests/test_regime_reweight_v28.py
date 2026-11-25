import copy
import numpy as np
import pandas as pd
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.regime_reweight_v28 import importance_factors,RegimeReweightDistribution,RegimeReweightRectangle
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.models.extension_distributions import target_pairs


def test_recency_half_life_and_ratio_no_target_access():
    h,q=sample_rows();f=importance_factors(h,['x'],'recency')
    assert f[-1]==1 and f[-64]==.5 and np.all(np.diff(f)>0)
    poisoned=copy.deepcopy(h)
    for r in poisoned:r.update(hod=-1e20,lod=1e20,true_extension_state=99)
    for kind in ['recency','ratio']:
        assert np.array_equal(importance_factors(h,['x'],kind),importance_factors(poisoned,['x'],kind))
    constant=copy.deepcopy(h)
    for r in constant:r['features']['x']=1.
    assert np.allclose(importance_factors(constant,['x'],'ratio'),1,atol=1e-6)


def test_control_exact_scott_and_fallback():
    h,q=sample_rows();a=SmoothRectangle(['x'],'scott');b=RegimeReweightRectangle(['x'],'control')
    for wm in ['W1','W2']:
        p=a.forecast(h,q,wm);pp=b.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],pp[k])
    outputs=[RegimeReweightDistribution(['x'],k).samples(h[-100:],q) for k in ['control','recency','ratio']]
    for out in outputs:
        assert not out[3]['regime_weights_applied']
        for i in range(3):assert np.array_equal(out[i],outputs[0][i])


@pytest.mark.parametrize('kind',['recency','ratio'])
def test_original_support_causality_width_and_fit_fences(kind):
    h,q=sample_rows();d=RegimeReweightDistribution(['x'],kind)
    y,w,prob,m=d.samples(h,q)
    assert np.array_equal(y,target_pairs(h)) and w.sum()==pytest.approx(1) and prob.sum()==pytest.approx(1)
    assert m['reweight_training_latest_end']<=m['reweight_fit_cutoff']<=q['cutoff']
    assert 1<=m['regime_effective_support']<=len(y)
    if kind=='ratio':assert .25<=m['regime_factor_min']<=m['regime_factor_max']<=4
    a=RegimeReweightRectangle(['x'],kind)
    for wm in ['W1','W2']:
        p=a.forecast(h,q,wm);pp=a.forecast(h,{**q,'hod':-1e12,'lod':1e12,'true_extension_state':99},wm)
        assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
        for lo,hi in [p['hod_zone'],p['lod_zone']]:assert hi-lo<=p['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=p['predictive_rectangle_mass']<=1+1e-12
    with pytest.raises(ValueError,match='Future'):d.samples([{**h[0],'end':q['cutoff']+pd.Timedelta(days=1)}]*60,q)
    with pytest.raises(ValueError,match='reserve'):d.samples(h,{**q,'session':'2025-01-01'})
    with pytest.raises(ValueError,match='Backward'):d.samples(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)})
