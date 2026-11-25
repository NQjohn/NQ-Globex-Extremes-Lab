import copy
import numpy as np
import pandas as pd
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.variance_clock_scale_v24 import clock_scale,ClockDistribution,VarianceClockRectangle
from src.models.smooth_rectangle_v12 import SmoothRectangle


def fixture():
    history,q=sample_rows()
    history=copy.deepcopy(history);q=copy.deepcopy(q)
    for i,p in enumerate([*history,q]):
        p['features'].update(clock_expected_sigma=.2+i/500,clock_prefix_ratio=.3+(i%13)/5)
    return history,q


def test_scale_formula_missing_and_bounds():
    p={'features':{'clock_expected_sigma':2.,'clock_prefix_ratio':3.}}
    assert clock_scale(p,'updated')==(2*np.sqrt(2),False)
    assert clock_scale({'features':{}},'clock')==(1.,True)
    assert clock_scale({'features':{'clock_expected_sigma':2}},'updated')==(2.,True)
    assert clock_scale({'features':{'clock_expected_sigma':100,'clock_prefix_ratio':1e8}},'updated')==(4.,False)
    assert clock_scale({'features':{'clock_expected_sigma':.001}},'clock')==(.05,False)
    with pytest.raises(ValueError):clock_scale(p,'other')


def test_atr_control_exact_parity():
    h,q=fixture();a=SmoothRectangle(['x'],'scott');b=VarianceClockRectangle(['x'],'atr')
    for wm in ['W1','W2']:
        pa=a.forecast(h,q,wm);pb=b.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:
            assert np.array_equal(pa[key],pb[key])


@pytest.mark.parametrize('kind',['clock','updated'])
def test_causal_projection_and_fences(kind):
    h,q=fixture();m=VarianceClockRectangle(['x'],kind)
    for wm in ['W1','W2']:
        p=m.forecast(h,q,wm)
        pp=m.forecast(h,{**q,'hod':-1e12,'lod':1e12,'training_valid':False,'true_extension_state':99},wm)
        assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
        assert p['metadata']['variance_clock_factor']==clock_scale(q,kind)[0]
        assert 0<=p['predictive_rectangle_mass']<=1+1e-12
        for lo,hi in [p['hod_zone'],p['lod_zone']]:
            assert hi-lo<=p['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert p['hod_zone'][0]>=q['observed'][0] and p['lod_zone'][1]<=q['observed'][1]
    with pytest.raises(ValueError,match='Future'):
        ClockDistribution(['x'],kind).samples([{**h[0],'end':q['cutoff']+pd.Timedelta(days=1)}],q)
    with pytest.raises(ValueError,match='Future source'):
        ClockDistribution(['x'],kind).samples(h,{**q,'feature_source_latest':q['cutoff']+pd.Timedelta(seconds=1)})
    with pytest.raises(ValueError,match='Final reserve'):
        ClockDistribution(['x'],kind).samples(h,{**q,'session':'2025-01-01'})
    with pytest.raises(ValueError,match='Backward'):
        m.forecast(h,{**q,'session':'2018-12-31','cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')


def test_samples_rescale_back_to_original_atr():
    h,q=fixture();model=ClockDistribution(['x'],'updated')
    y,w,prob,meta=model.samples(h,q)
    factor=clock_scale(q,'updated')[0]
    raw,ww,pp,_=model.model.samples(h,{**q,'atr':q['atr']*factor})
    assert np.array_equal(y,raw*factor) and np.array_equal(w,ww) and np.array_equal(prob,pp)
    assert np.all(y>=0) and w.sum()==pytest.approx(1) and prob.sum()==pytest.approx(1)
    assert meta['training_latest_end']<=q['cutoff']
