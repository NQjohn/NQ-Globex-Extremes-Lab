import copy
import numpy as np
import pandas as pd
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.history_policy_v31 import HistoryPolicyRectangle
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.models.extension_distributions import target_pairs,states


def fixture():
    base,q=sample_rows();h=[]
    for i in range(650):
        r=copy.deepcopy(base[i%len(base)]);t=pd.Timestamp('2017-01-01',tz='UTC')+pd.Timedelta(days=i)
        r.update(session=str(t.date()),end=t,cutoff=t-pd.Timedelta(hours=17));h.append(r)
    return h,q


def test_rolling_exact_forecast_and_climatology():
    h,q=fixture();a=HistoryPolicyRectangle(['x'],'rolling');b=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        p=a.forecast(h,q,wm);pp=b.forecast(h[-504:],q,wm)
        for k in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],pp[k])
        expected=(np.bincount(states(target_pairs(h[-504:])),minlength=4)+1)/508
        assert np.array_equal(p['metadata']['state_climatology'],expected)
        assert p['metadata']['training_samples']==504 and p['metadata']['history_available_rows']==650


def test_expanding_support_and_direct_current_poison():
    h,q=fixture();a=HistoryPolicyRectangle(['x'],'expanding');b=SmoothRectangle(['x'],'scott')
    p=a.forecast(h,q,'W1');pp=b.forecast(h,q,'W1')
    assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
    assert p['metadata']['training_samples']==650 and p['metadata']['history_selected_rows']==650
    y,w,prob,m=a.model.samples(h,{**q,'hod':-1e12,'lod':1e12,'true_extension_state':99})
    assert np.array_equal(y,target_pairs(h)) and np.array_equal(prob,p['state_probabilities'])
    assert m['training_latest_end']<=m['model_fit_cutoff']<=q['cutoff']
    for wm in ['W1','W2']:
        z=a.forecast(h,q,wm)
        for lo,hi in [z['hod_zone'],z['lod_zone']]:assert hi-lo<=z['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)


def test_future_in_discarded_prefix_still_rejected():
    h,q=fixture();a=HistoryPolicyRectangle(['x'],'rolling')
    bad=[{**h[0],'end':q['cutoff']+pd.Timedelta(days=1)},*h]
    with pytest.raises(ValueError,match='Future'):a.forecast(bad,q,'W1')
    with pytest.raises(ValueError,match='Unordered'):a.forecast(list(reversed(h)),q,'W1')
    with pytest.raises(ValueError,match='reserve'):a.forecast(h,{**q,'session':'2025-01-01'},'W1')
