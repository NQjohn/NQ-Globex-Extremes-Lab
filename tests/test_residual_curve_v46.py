import copy
import numpy as np
import pandas as pd
import pytest
from tests.test_forecast_residual_v23 import fixture
from src.models.forecast_residual_v23 import ForecastResidualCalibration
from src.models.residual_curve_v46 import ResidualCurveCalibration,curve_mask
from src.models.next_curve_v45 import FIELDS


def inputs():
    journals,contexts,queries=fixture();rows=[]
    for i,q in enumerate(queries):
        features={**q['features'],**dict(zip(FIELDS,[1.,.5,float(i%30),np.sin(i),np.cos(i),None if i%7==0 else .1,None if i%11==0 else .2]))}
        q['features']=features
        q['end']=q['cutoff']+pd.Timedelta(hours=17)
        q['next_curve_source_available_at']=q['cutoff']-pd.Timedelta(minutes=1)
        q['next_curve_source_latest']=q['next_curve_source_available_at']
        rows.append(copy.deepcopy(q))
    return journals,contexts,queries,rows


def model(kind,j,c,r):return ResidualCurveCalibration(kind,journals=j,contexts=c,curve_rows=r)


def test_masks_and_dimensions():
    j,c,q,r=inputs()
    for kind,n in [('baseline',12),('blank',19),('quality',19),('values',19)]:
        m=model(kind,j,c,r);v=m.vector(m.sources['W1'][q[200]['session']].known,c[q[200]['session']])
        assert len(v)==n
    for row in r:
        quality=curve_mask(row['features'],'quality');values=curve_mask(row['features'],'values')
        assert [v is None for v in quality]==[v is None for v in values]
        assert quality[:3]==values[:3]
        assert all(v in (None,0.) for v in quality[3:])


def test_baseline_exact_and_cold_fallback_both_caps():
    j,c,q,r=inputs()
    a=ForecastResidualCalibration('conditional',journals=j,contexts=c);b=model('baseline',j,c,r)
    for idx in [30,200]:
        for wm in j:
            x=a.forecast([],q[idx],wm);y=b.forecast([],q[idx],wm)
            for key in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                assert np.array_equal(x[key],y[key])
    for kind in ['blank','quality','values']:
        m=model(kind,j,c,r)
        for wm in j:
            p=m.forecast([],q[30],wm)
            assert list(p['hod_zone'])==j[wm][30]['hod_zone'] and p['metadata']['fallback']


@pytest.mark.parametrize('kind',['blank','quality','values'])
def test_fresh_future_and_current_target_poison(kind):
    j,c,q,r=inputs();pj=copy.deepcopy(j);pr=copy.deepcopy(r)
    for rows in pj.values():
        for row in rows[200:]:row.update(hod=1e30,lod=-1e30)
    class Unreadable(dict):
        def get(self,*a):raise AssertionError('Future numerical context read')
        def __getitem__(self,*a):raise AssertionError('Future numerical context read')
    for row in pr[201:]:row['features']=Unreadable()
    a=model(kind,j,c,r);b=model(kind,pj,c,pr)
    for wm in j:
        x=a.forecast([],q[200],wm);y=b.forecast([],{**q[200],'hod':-1e30,'lod':1e30},wm)
        assert x['hod_zone']==y['hod_zone'] and x['lod_zone']==y['lod_zone']
        assert np.array_equal(x['state_probabilities'],y['state_probabilities'])
        for key in ['hod_zone','lod_zone']:
            lo,hi=x[key];assert hi-lo<=x['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert x['metadata']['residual_calibration_samples']==200
        assert x['metadata']['residual_calibration_latest_end']<=x['metadata']['residual_fit_cutoff']<=q[200]['cutoff']
        cache=a.cache[wm];a.forecast([],q[201],wm);assert a.cache[wm] is cache


@pytest.mark.parametrize('kind',['blank','quality'])
def test_value_poison_invariance_and_no_mutation(kind):
    j,c,q,r=inputs();original=copy.deepcopy(r);changed=copy.deepcopy(r);other=copy.deepcopy(q)
    for row in changed:
        for key in FIELDS[3:]:
            if row['features'][key] is not None:row['features'][key]+=123.
    for row in other:
        for key in FIELDS[3:]:
            if row['features'][key] is not None:row['features'][key]+=123.
    a=model(kind,j,c,r);b=model(kind,j,c,changed)
    for wm in j:
        x=a.forecast([],q[200],wm);y=b.forecast([],other[200],wm)
        assert x['hod_zone']==y['hod_zone'] and x['lod_zone']==y['lod_zone']
    assert r==original


@pytest.mark.parametrize('field',['contract','anchor','atr','observed','cutoff','end'])
def test_historical_join_and_availability_fences(field):
    j,c,q,r=inputs();bad=copy.deepcopy(r)
    if field in ['cutoff','end']:bad[50][field]+=pd.Timedelta(seconds=1)
    elif field=='contract':bad[50][field]='NQM9'
    elif field=='observed':bad[50][field]=[1.,2.]
    else:bad[50][field]+=1
    with pytest.raises(ValueError,match='snapshot'):model('values',j,c,bad).forecast([],q[200],'W1')


def test_future_context_guard_and_duplicate():
    j,c,q,r=inputs();bad=copy.deepcopy(r);bad[50]['next_curve_source_available_at']=bad[50]['cutoff']+pd.Timedelta(seconds=1)
    with pytest.raises(ValueError,match='Future'):model('values',j,c,bad).forecast([],q[200],'W1')
    with pytest.raises(ValueError,match='Duplicate'):model('values',j,c,r+[r[0]])
