import copy
import numpy as np
import pandas as pd
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.record_activity_v48 import COLUMNS,RecordActivityRectangle
from src.models.smooth_rectangle_v12 import SmoothRectangle


def inputs():
    h,q=sample_rows()
    for i,row in enumerate([*h,q]):
        row['features']=dict(row['features'])
        row['features'].update(dict(zip(COLUMNS,[1.,1.,(i%30+1)/300,float(i%4)])) if i%5 else dict(zip(COLUMNS,[0.,.9,None,None])))
        row['record_activity_available_at']=row['cutoff']-pd.Timedelta(minutes=1)
    return h,q,list(q['features'])


def test_baseline_exact_both_caps_and_control_masks():
    h,q,c=inputs();base=SmoothRectangle([k for k in c if k not in COLUMNS],'scott');control=RecordActivityRectangle(c,'baseline')
    for wm in ['W1','W2']:
        x=base.forecast(h,q,wm);y=control.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(x[key],y[key])
    for row in [*h,q]:
        f=RecordActivityRectangle(c,'quality').mask(row)['features']
        assert [f[k] is None for k in COLUMNS]==[row['features'][k] is None for k in COLUMNS]
        assert [f[k] for k in COLUMNS[:2]]==[row['features'][k] for k in COLUMNS[:2]]


@pytest.mark.parametrize('kind',['blank','quality','values'])
def test_poison_caps_fences_month_cache_and_immutability(kind):
    h,q,c=inputs();original=copy.deepcopy((h,q));a=RecordActivityRectangle(c,kind);b=RecordActivityRectangle(c,kind)
    for wm in ['W1','W2']:
        x=a.forecast(h,q,wm);y=b.forecast(h,{**q,'hod':1e30,'lod':-1e30,'future_hod':-1e30,'future_lod':1e30},wm)
        assert x['hod_zone']==y['hod_zone'] and x['lod_zone']==y['lod_zone']
        for key in ['hod_zone','lod_zone']:
            lo,hi=x[key];assert hi-lo<=x['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    fitted=a.model.forest;a.forecast(h,q,'W1');assert a.model.forest is fitted
    assert (h,q)==original
    with pytest.raises(ValueError,match='Future'):a.forecast(h,{**q,'record_activity_available_at':q['cutoff']+pd.Timedelta(seconds=1)},'W1')


@pytest.mark.parametrize('kind',['blank','quality'])
def test_value_invariance_and_zero_total_missing_concentration(kind):
    h,q,c=inputs();other=copy.deepcopy(h);oq=copy.deepcopy(q)
    for row in [*other,oq]:
        if row['features'][COLUMNS[2]] is not None:
            row['features'][COLUMNS[2]]=.5;row['features'][COLUMNS[3]]=50.
    x=RecordActivityRectangle(c,kind).forecast(h,q,'W1');y=RecordActivityRectangle(c,kind).forecast(other,oq,'W1')
    assert x['hod_zone']==y['hod_zone'] and x['lod_zone']==y['lod_zone']
    zero={**q,'features':{**q['features'],**dict(zip(COLUMNS,[1.,1.,0.,None]))}}
    assert RecordActivityRectangle(c,kind).forecast(h,zero,'W1')['hod_zone'] is not None
