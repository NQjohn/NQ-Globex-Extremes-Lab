import copy
import numpy as np
import pytest
from scripts.audit_reference_inputs_v33 import blob_hash,pinned_copy_transform
from src.models.reference_context_v33 import ReferenceContextRectangle
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def test_source_copy_transform_is_exact_and_limited():
    raw=b'owned reference source';expected=blob_hash(raw)
    assert pinned_copy_transform(raw,expected)=='byte_exact'
    assert pinned_copy_transform(raw+b'\n',expected)=='one_appended_LF'
    with pytest.raises(ValueError):pinned_copy_transform(raw+b'\n\n',expected)
    with pytest.raises(ValueError):pinned_copy_transform(raw+b' changed',expected)


def test_baseline_exact_and_blank_ignores_reference_values():
    h,q=copy.deepcopy(sample_rows())
    for i,p in enumerate([*h,q]):p['features'].update(quant_z=float(i%5),kestrel_5s_long_count=float(i%3))
    cols=['x','quant_z','kestrel_5s_long_count']
    baseline=ReferenceContextRectangle(cols,'baseline');old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=baseline.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[key],b[key])
    blank=ReferenceContextRectangle(cols,'blank');a=blank.forecast(h,q,'W1')
    hh,qq=copy.deepcopy((h,q))
    for p in [*hh,qq]:p['features'].update(quant_z=1e20,kestrel_5s_long_count=-1e20)
    b=ReferenceContextRectangle(cols,'blank').forecast(hh,qq,'W1')
    assert a['hod_zone']==b['hod_zone'] and a['lod_zone']==b['lod_zone']


def test_reference_direct_sampler_truth_poison_and_caps():
    h,q=copy.deepcopy(sample_rows())
    for i,p in enumerate([*h,q]):p['features'].update(quant_z=float(i%5),kestrel_5s_long_count=float(i%3))
    model=ReferenceContextRectangle(['x','quant_z','kestrel_5s_long_count'],'references')
    y,w,p,m=model.model.samples(h,q)
    yy,ww,pp,_=model.model.samples(h,{**q,'hod':-1e12,'lod':1e12,'true_extension_state':99})
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    for wm in ['W1','W2']:
        z=model.forecast(h,q,wm)
        for lo,hi in [z['hod_zone'],z['lod_zone']]:assert hi-lo<=z['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=z['predictive_rectangle_mass']<=1+1e-12
