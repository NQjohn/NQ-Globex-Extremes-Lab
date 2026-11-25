import numpy as np
import pandas as pd
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.robust_split_v30 import RobustSplitDistribution,RobustSplitRectangle
from src.models.extension_distributions import target_pairs
from src.models.smooth_rectangle_v12 import SmoothRectangle


def test_control_exact_scott_and_all_original_labels_preserved():
    h,q=sample_rows();a=SmoothRectangle(['x'],'scott');b=RobustSplitRectangle(['x'],'squared_error')
    for wm in ['W1','W2']:
        p=a.forecast(h,q,wm);pp=b.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[key],pp[key])
    h[-1]['hod']+=10000
    y,w,p,m=RobustSplitDistribution(['x'],'absolute_error').samples(h,q)
    assert np.array_equal(y,target_pairs(h)) and len(y)==len(h)
    assert m['original_paired_support_rows']==len(h) and np.isfinite(y).all()


def test_direct_sampler_poison_caps_mass_and_fences():
    h,q=sample_rows();m=RobustSplitDistribution(['x'],'absolute_error')
    y,w,p,meta=m.samples(h,q)
    yy,ww,pp,_=m.samples(h,{**q,'hod':-1e20,'lod':1e20,'true_extension_state':99})
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    assert w.sum()==pytest.approx(1) and p.sum()==pytest.approx(1)
    assert meta['training_latest_end']<=meta['model_fit_cutoff']<=q['cutoff']
    a=RobustSplitRectangle(['x'],'absolute_error')
    for wm in ['W1','W2']:
        z=a.forecast(h,q,wm)
        for lo,hi in [z['hod_zone'],z['lod_zone']]:assert hi-lo<=z['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=z['predictive_rectangle_mass']<=1+1e-12
    with pytest.raises(ValueError,match='Future'):m.samples([{**h[0],'end':q['cutoff']+pd.Timedelta(days=1)}]*60,q)
    with pytest.raises(ValueError,match='reserve'):m.samples(h,{**q,'session':'2025-01-01'})
    with pytest.raises(ValueError,match='Backward'):m.samples(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)})


def test_warmup_unchanged_between_criteria():
    h,q=sample_rows();a=RobustSplitDistribution(['x'],'absolute_error').samples(h[-100:],q)
    b=RobustSplitDistribution(['x'],'squared_error').samples(h[-100:],q)
    for i in range(3):assert np.array_equal(a[i],b[i])
    assert a[3]['fallback'] and b[3]['fallback']
