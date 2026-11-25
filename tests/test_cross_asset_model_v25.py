import copy
import numpy as np
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.cross_asset_v25 import CrossAssetRectangle
from src.models.smooth_rectangle_v12 import SmoothRectangle

KEYS=['cross_eurusd_return_360_bps','cross_eurusd_coverage_360']


def fixture():
    h,q=copy.deepcopy(sample_rows())
    for i,p in enumerate([*h,q]):p['features'].update(dict(zip(KEYS,[float(i%17),.9])))
    return h,q


def test_baseline_exact_and_blank_cannot_read_price_context():
    h,q=fixture();original=copy.deepcopy((h,q))
    for kind in ['baseline','blank','availability']:
        m=CrossAssetRectangle(['x',*KEYS],kind);p=m.forecast(h,q,'W1')
        hh=copy.deepcopy(h);qq=copy.deepcopy(q)
        for row in [*hh,qq]:row['features'][KEYS[0]]=1e12
        pp=CrossAssetRectangle(['x',*KEYS],kind).forecast(hh,qq,'W1')
        assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
        if kind=='baseline':
            ref=SmoothRectangle(['x'],'scott').forecast(h,q,'W1')
            for key in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:
                assert np.array_equal(ref[key],p[key])
    assert (h,q)==original


def test_missing_era_controls_match_and_price_current_truth_poison():
    h,q=fixture()
    for row in [*h,q]:row['features'].update(dict.fromkeys(KEYS))
    outputs=[CrossAssetRectangle(['x',*KEYS],k).forecast(h,q,'W2') for k in ['blank','availability','prices']]
    assert all(p['hod_zone']==outputs[0]['hod_zone'] and p['lod_zone']==outputs[0]['lod_zone'] for p in outputs)
    h,q=fixture();m=CrossAssetRectangle(['x',*KEYS],'prices');p=m.forecast(h,q,'W2')
    pp=m.forecast(h,{**q,'hod':-1e12,'lod':1e12,'true_extension_state':99},'W2')
    assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
    for lo,hi in [p['hod_zone'],p['lod_zone']]:assert hi-lo<=p['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    assert 0<=p['predictive_rectangle_mass']<=1+1e-12
    with pytest.raises(ValueError):CrossAssetRectangle(['x'],'other')
