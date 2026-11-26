import copy
import numpy as np
import pandas as pd
import pytest
from src.models.next_curve_v45 import NextCurveRectangle,AVAILABLE,QUALITY,VALUES,FIELDS
from src.models.indicator_research import matrix,median_values,impute
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def fixture():
    h,q=copy.deepcopy(sample_rows());q['features']=copy.deepcopy(q['features'])
    for i,r in enumerate([*h,q]):
        available=i%5!=0 or i==len(h);r['features'][AVAILABLE]=int(available)
        r['features'][QUALITY[0]]=.5 if available else 0.
        r['features'][QUALITY[1]]=float(i%60) if available else None
        for j,key in enumerate(VALUES):r['features'][key]=float(np.sin(i+j)) if available else None
        if available and i%7==0:r['features'][VALUES[2]]=None
        if available and i%11==0:r['features'][VALUES[3]]=None
        r.update(next_curve_source_latest=r['cutoff']-pd.Timedelta(minutes=3),
            next_curve_source_available_at=r['cutoff']-pd.Timedelta(minutes=3))
    return h,q


def test_masks_equal_dimensions_and_preserve_all_optional_missingness():
    h,q=fixture();cols=['x',*FIELDS];models={k:NextCurveRectangle(cols,k) for k in ['baseline','blank','quality','values']}
    assert models['baseline'].model.columns==['x']
    assert all(models[k].model.columns==cols for k in ['blank','quality','values'])
    for row in [*h,q]:
        blank=models['blank'].mask(row)['features'];quality=models['quality'].mask(row)['features'];values=models['values'].mask(row)['features']
        assert all(blank[k] is None for k in FIELDS)
        assert all(quality[k]==values[k] for k in [AVAILABLE,*QUALITY])
        for key in VALUES:
            assert (quality[key] is None)==(values[key] is None)
            if quality[key] is not None:assert quality[key]==0
    a=matrix([models['quality'].mask(r) for r in h],cols);v=matrix([models['values'].mask(r) for r in h],cols)
    assert np.array_equal(impute(a,median_values(a))[:,len(cols):],impute(v,median_values(v))[:,len(cols):])


@pytest.mark.parametrize('kind',['blank','quality'])
def test_fresh_value_poison_invariance_without_cache_hiding(kind):
    h,q=fixture();hh,qq=copy.deepcopy((h,q))
    for row in [*hh,qq]:
        for key in VALUES:
            if row['features'][key] is not None:row['features'][key]=10.
    a=NextCurveRectangle(['x',*FIELDS],kind);b=NextCurveRectangle(['x',*FIELDS],kind)
    for wm in ['W1','W2']:
        first=a.forecast(h,q,wm);second=b.forecast(hh,qq,wm)
        for key in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(first[key],second[key])


def test_baseline_exact_022_and_no_input_mutation():
    h,q=fixture();before=copy.deepcopy(h);new=NextCurveRectangle(['x',*FIELDS],'baseline');old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=new.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[key],b[key])
        assert not a['metadata']['next_curve_receipts_certified'] and not a['metadata']['next_curve_security_master_certified']
    assert h==before


def test_direct_current_targets_poison_time_scope_cache_and_caps():
    h,q=fixture();model=NextCurveRectangle(['x',*FIELDS],'values');y,w,p,_=model.model.samples(h,q)
    poisoned={**q,'hod':-1e30,'lod':1e30,'future_hod':1e40,'future_lod':-1e40,'true_extension_state':99,'training_valid':False}
    yy,ww,pp,_=model.model.samples(h,poisoned)
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    for wm in ['W1','W2']:
        result=model.forecast(h,q,wm)
        for lo,hi in [result['hod_zone'],result['lod_zone']]:assert hi-lo<=result['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=result['predictive_rectangle_mass']<=1+1e-12
    forest=model.model.forest;later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    model.forecast(h[1:],later,'W1');assert model.model.forest is forest
    with pytest.raises(ValueError,match='Future'):model.forecast([{**r,'end':q['cutoff']+pd.Timedelta(days=1)} for r in h],q,'W1')
    with pytest.raises(ValueError,match='Future'):model.forecast(h,{**q,'next_curve_source_available_at':q['cutoff']+pd.Timedelta(seconds=1)},'W1')
    with pytest.raises(ValueError,match='reserve'):model.forecast(h,{**q,'session':'2025-01-01'},'W1')


@pytest.mark.parametrize('optional_missing',['drift','volume_ratio','both'])
def test_sparse_one_pair_or_zero_volume_keeps_valid_gap_forecast(optional_missing):
    h,q=fixture();q['features'].update({AVAILABLE:1,QUALITY[0]:1/71,QUALITY[1]:180.,VALUES[0]:.1,VALUES[1]:.1})
    if optional_missing in ('drift','both'):q['features'][VALUES[2]]=None
    if optional_missing in ('volume_ratio','both'):q['features'][VALUES[3]]=None
    for kind in ['quality','values']:
        model=NextCurveRectangle(['x',*FIELDS],kind);result=model.forecast(h,q,'W1')
        assert result['hod_zone'] is not None and result['metadata']['next_curve_context_available']
        for key in VALUES:
            if q['features'][key] is None:assert model.mask(q)['features'][key] is None


def test_unavailable_values_can_keep_observed_quality_and_still_predict():
    h,q=fixture();q['features'].update({AVAILABLE:0,QUALITY[0]:.2,QUALITY[1]:70.,**dict.fromkeys(VALUES,None)})
    result=NextCurveRectangle(['x',*FIELDS],'values').forecast(h,q,'W1')
    assert result['hod_zone'] is not None and not result['metadata']['next_curve_context_available']
