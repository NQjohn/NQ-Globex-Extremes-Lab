import copy
import numpy as np
import pandas as pd
import pytest
from src.models.prior_phase_v42 import PriorPhaseRectangle,SHARES,AVAILABLE,FIELDS
from src.models.indicator_research import matrix,median_values,impute
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def fixture():
    h,q=copy.deepcopy(sample_rows());rng=np.random.default_rng(42)
    q['features']=copy.deepcopy(q['features'])
    for i,r in enumerate([*h,q]):
        flag=i%5!=0 or i==len(h);r['features'][AVAILABLE]=int(flag)
        values=rng.dirichlet(np.ones(4))[1:] if flag else [None]*3
        r['features'].update(dict(zip(SHARES,values)))
        r.update(contract='synthetic',prior_phase_source_contract='synthetic',
            prior_phase_source_end=r['cutoff']-pd.Timedelta(hours=7),
            prior_phase_source_latest=r['cutoff']-pd.Timedelta(hours=7),
            prior_phase_available_at=r['cutoff']-pd.Timedelta(hours=7))
    return h,q


def test_mask_controls_have_equal_dimensions_and_matched_missingness():
    h,q=fixture();cols=['x',*FIELDS]
    baseline=PriorPhaseRectangle(cols,'baseline');blank=PriorPhaseRectangle(cols,'blank')
    availability=PriorPhaseRectangle(cols,'availability');values=PriorPhaseRectangle(cols,'values')
    assert baseline.model.columns==['x'] and blank.model.columns==availability.model.columns==values.model.columns==cols
    for r in [*h,q]:
        b=blank.mask(r)['features'];a=availability.mask(r)['features'];v=values.mask(r)['features']
        assert all(b[k] is None for k in FIELDS)
        assert a[AVAILABLE]==v[AVAILABLE]==r['features'][AVAILABLE]
        for k in SHARES:
            assert (a[k] is None)==(v[k] is None)
            if a[k] is not None:assert a[k]==0
    ar=matrix([availability.mask(r) for r in h],cols);vr=matrix([values.mask(r) for r in h],cols)
    assert np.array_equal(impute(ar,median_values(ar))[:,len(cols):],impute(vr,median_values(vr))[:,len(cols):])


@pytest.mark.parametrize('kind',['blank','availability'])
def test_masked_known_values_poison_invariance_with_fresh_models(kind):
    h,q=fixture();hh,qq=copy.deepcopy((h,q))
    for r in [*hh,qq]:
        if r['features'][AVAILABLE]:r['features'].update(dict(zip(SHARES,[.1,.2,.3])))
    a=PriorPhaseRectangle(['x',*FIELDS],kind);b=PriorPhaseRectangle(['x',*FIELDS],kind)
    for wm in ['W1','W2']:
        first=a.forecast(h,q,wm);second=b.forecast(hh,qq,wm)
        for k in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(first[k],second[k])


def test_baseline_exact_original_scott_without_mutating_rows():
    h,q=fixture();original=copy.deepcopy(h);new=PriorPhaseRectangle(['x',*FIELDS],'baseline');old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=new.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[k],b[k])
        assert a['metadata']['prior_phase_mode']=='baseline'
    assert h==original


def test_current_target_poison_direct_sampler_causal_fences_and_missing_context():
    h,q=fixture();model=PriorPhaseRectangle(['x',*FIELDS],'values')
    y,w,p,m=model.model.samples(h,q)
    poison={**q,'hod':-1e30,'lod':1e30,'future_hod':1e40,'future_lod':-1e40,'true_extension_state':99,'training_valid':False}
    yy,ww,pp,_=model.model.samples(h,poison)
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    for wm in ['W1','W2']:
        forecast=model.forecast(h,q,wm)
        assert 0<=forecast['predictive_rectangle_mass']<=1+1e-12
        for lo,hi in [forecast['hod_zone'],forecast['lod_zone']]:assert hi-lo<=forecast['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):model.forecast([{**r,'end':q['cutoff']+pd.Timedelta(days=1)} for r in h],q,'W1')
    with pytest.raises(ValueError,match='Future'):model.forecast(h,{**q,'prior_phase_available_at':q['cutoff']+pd.Timedelta(seconds=1)},'W1')
    with pytest.raises(ValueError,match='contract'):model.forecast(h,{**q,'prior_phase_source_contract':'other',
        'features':{**q['features'],AVAILABLE:1,**dict(zip(SHARES,[.1,.2,.3]))}},'W1')
    with pytest.raises(ValueError,match='reserve'):model.forecast(h,{**q,'session':'2025-01-01'},'W1')
    absent={**q,'features':{**q['features'],AVAILABLE:0,**dict.fromkeys(SHARES,None)}}
    missing=PriorPhaseRectangle(['x',*FIELDS],'values').forecast(h,absent,'W1')
    assert missing['hod_zone'] is not None and missing['metadata']['prior_phase_context_available'] is False


def test_monthly_cache_and_backward_query_guard():
    h,q=fixture();model=PriorPhaseRectangle(['x',*FIELDS],'values');model.forecast(h,q,'W1')
    forest=model.model.forest
    later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    model.forecast(h[1:],later,'W1');assert model.model.forest is forest
    earlier={**q,'cutoff':q['cutoff']-pd.Timedelta(days=1),
        'prior_phase_source_end':q['cutoff']-pd.Timedelta(days=2),
        'prior_phase_source_latest':q['cutoff']-pd.Timedelta(days=2),
        'prior_phase_available_at':q['cutoff']-pd.Timedelta(days=2)}
    with pytest.raises(ValueError,match='Backward'):model.forecast(h,earlier,'W1')
