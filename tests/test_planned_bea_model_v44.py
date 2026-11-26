import copy
import numpy as np
import pandas as pd
import pytest
from src.models.planned_bea_v44 import PlannedBEARectangle,KNOWN,VALUES,FIELDS
from src.models.indicator_research import matrix,median_values,impute
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def fixture():
    h,q=copy.deepcopy(sample_rows());q['features']=copy.deepcopy(q['features'])
    for i,r in enumerate([*h,q]):
        known=i%3!=0 or i==len(h);r['features'][KNOWN]=int(known)
        for key in VALUES:
            r['features'][key]=(int(i%7==0) if key.endswith('_today') else float(i%32)) if known else None
        r['planned_bea_source_known_at']=r['cutoff']-pd.Timedelta(days=5) if known else None
    return h,q


def test_equal_dimensions_and_missingness_and_unknown_years_stay_missing():
    h,q=fixture();columns=['x',*FIELDS]
    models={k:PlannedBEARectangle(columns,k) for k in ['baseline','blank','availability','calendar']}
    assert models['baseline'].model.columns==['x']
    assert all(models[k].model.columns==columns for k in ['blank','availability','calendar'])
    for row in [*h,q]:
        blank=models['blank'].mask(row)['features'];a=models['availability'].mask(row)['features'];v=models['calendar'].mask(row)['features']
        assert all(blank[k] is None for k in FIELDS)
        assert a[KNOWN]==v[KNOWN]==row['features'][KNOWN]
        for key in VALUES:
            assert (a[key] is None)==(v[key] is None)
            if a[key] is not None:assert a[key]==0
        if not row['features'][KNOWN]:assert all(v[k] is None for k in VALUES)
    ar=matrix([models['availability'].mask(r) for r in h],columns);vr=matrix([models['calendar'].mask(r) for r in h],columns)
    assert np.array_equal(impute(ar,median_values(ar))[:,len(columns):],impute(vr,median_values(vr))[:,len(columns):])


@pytest.mark.parametrize('kind',['blank','availability'])
def test_fresh_masked_calendar_values_poison_invariance(kind):
    h,q=fixture();hh,qq=copy.deepcopy((h,q))
    for row in [*hh,qq]:
        if row['features'][KNOWN]:
            for key in VALUES:row['features'][key]=0. if key.endswith('_today') else 31.
    a=PlannedBEARectangle(['x',*FIELDS],kind);b=PlannedBEARectangle(['x',*FIELDS],kind)
    for wm in ['W1','W2']:
        p=a.forecast(h,q,wm);other=b.forecast(hh,qq,wm)
        for key in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[key],other[key])


def test_exact_baseline_and_source_rows_not_mutated():
    h,q=fixture();original=copy.deepcopy(h);new=PlannedBEARectangle(['x',*FIELDS],'baseline');old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=new.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[key],b[key])
        assert a['metadata']['planned_bea_initial_planned_dates_only']
        assert a['metadata']['planned_bea_exact_historical_pdf_bytes_certified'] is False
    assert h==original


def test_direct_current_target_poison_fences_and_caps():
    h,q=fixture();model=PlannedBEARectangle(['x',*FIELDS],'calendar')
    y,w,p,_=model.model.samples(h,q)
    poison={**q,'hod':-1e30,'lod':1e30,'future_hod':1e40,'future_lod':-1e40,'true_extension_state':99,'training_valid':False}
    yy,ww,pp,_=model.model.samples(h,poison)
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    for wm in ['W1','W2']:
        z=model.forecast(h,q,wm)
        for lo,hi in [z['hod_zone'],z['lod_zone']]:assert hi-lo<=z['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=z['predictive_rectangle_mass']<=1+1e-12
    with pytest.raises(ValueError,match='Future'):model.forecast([{**r,'end':q['cutoff']+pd.Timedelta(days=1)} for r in h],q,'W1')
    with pytest.raises(ValueError,match='Future'):model.forecast(h,{**q,'planned_bea_source_known_at':q['cutoff']+pd.Timedelta(seconds=1)},'W1')
    with pytest.raises(ValueError,match='reserve'):model.forecast(h,{**q,'session':'2025-01-01'},'W1')
    unknown={**q,'features':{**q['features'],KNOWN:0,**dict.fromkeys(VALUES,None)},'planned_bea_source_known_at':None}
    result=PlannedBEARectangle(['x',*FIELDS],'calendar').forecast(h,unknown,'W1')
    assert result['hod_zone'] is not None and result['metadata']['planned_bea_context_known'] is False


def test_month_cache_and_invalid_known_missing_semantics():
    h,q=fixture();model=PlannedBEARectangle(['x',*FIELDS],'calendar');model.forecast(h,q,'W1');forest=model.model.forest
    later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    model.forecast(h[1:],later,'W1');assert model.model.forest is forest
    earlier={**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)}
    with pytest.raises(ValueError,match='Backward'):model.forecast(h,earlier,'W1')
    false_unknown={**q,'features':{**q['features'],KNOWN:0}}
    with pytest.raises(ValueError,match='remain missing'):PlannedBEARectangle(['x',*FIELDS],'blank').forecast(h,false_unknown,'W1')
    bad={**q,'features':{**q['features'],'planned_bea_GDP_days_until':32}}
    with pytest.raises(ValueError,match='capped31'):PlannedBEARectangle(['x',*FIELDS],'calendar').forecast(h,bad,'W1')


@pytest.mark.parametrize('boundary',['before_first','after_last'])
def test_known_year_missing_direction_is_preserved_and_forecasts(boundary):
    h,q=fixture()
    # A known annual plan can have no earlier/later date INSIDE that year.
    missing='days_since' if boundary=='before_first' else 'days_until'
    present='days_until' if boundary=='before_first' else 'days_since'
    q.update(session='2019-01-02' if boundary=='before_first' else '2019-12-30',
        cutoff=pd.Timestamp('2019-01-02T05:00Z' if boundary=='before_first' else '2019-12-30T05:00Z'),
        planned_bea_source_known_at=pd.Timestamp('2019-01-01T05:00Z'))
    q['features'][KNOWN]=1
    for family in ['GDP','PIO']:
        q['features'][f'planned_bea_{family}_today']=0
        q['features'][f'planned_bea_{family}_{missing}']=None
        q['features'][f'planned_bea_{family}_{present}']=15.
    availability=PlannedBEARectangle(['x',*FIELDS],'availability')
    calendar=PlannedBEARectangle(['x',*FIELDS],'calendar')
    for family in ['GDP','PIO']:
        key=f'planned_bea_{family}_{missing}'
        assert availability.mask(q)['features'][key] is calendar.mask(q)['features'][key] is None
        assert availability.mask(q)['features'][f'planned_bea_{family}_{present}']==0
    for model in [availability,calendar]:
        result=model.forecast(h,q,'W1')
        assert result['hod_zone'] is not None and result['metadata']['planned_bea_context_known'] is True
