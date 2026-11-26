import copy
import numpy as np
import pandas as pd
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.intersession_gap_v47 import GapRectangle,COLUMNS
from src.models.smooth_rectangle_v12 import SmoothRectangle


def inputs():
    history,q=sample_rows()
    for i,r in enumerate([*history,q]):
        r['features']=dict(r['features']);r['features'].update(dict(zip(COLUMNS,[float(i%5!=0),1.,np.sin(i) if i%5 else None])))
        r['intersession_gap_available_at']=r['cutoff']-pd.Timedelta(hours=5)
    columns=list(q['features']);return history,q,columns


def test_exact_baseline_and_missingness():
    h,q,c=inputs();a=SmoothRectangle([k for k in c if k not in COLUMNS],'scott');b=GapRectangle(c,'baseline')
    for wm in ['W1','W2']:
        x=a.forecast(h,q,wm);y=b.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(x[key],y[key])
    for row in [*h,q]:
        quality=GapRectangle(c,'quality').mask(row)['features']
        assert [quality[k] is None for k in COLUMNS]==[row['features'][k] is None for k in COLUMNS]
        assert quality[COLUMNS[0]]==row['features'][COLUMNS[0]] and quality[COLUMNS[1]]==row['features'][COLUMNS[1]]


@pytest.mark.parametrize('kind',['blank','quality','values'])
def test_direct_query_poison_caps_cache_immutable(kind):
    h,q,c=inputs();original=copy.deepcopy((h,q));a=GapRectangle(c,kind);b=GapRectangle(c,kind)
    for wm in ['W1','W2']:
        x=a.forecast(h,q,wm);y=b.forecast(h,{**q,'hod':1e30,'lod':-1e30,'future_hod':-1e30,'future_lod':1e30},wm)
        assert x['hod_zone']==y['hod_zone'] and x['lod_zone']==y['lod_zone']
        for key in ['hod_zone','lod_zone']:
            lo,hi=x[key];assert hi-lo<=x['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    assert (h,q)==original
    with pytest.raises(ValueError,match='Future'):a.forecast(h,{**q,'intersession_gap_available_at':q['cutoff']+pd.Timedelta(seconds=1)},'W1')


@pytest.mark.parametrize('kind',['blank','quality'])
def test_gap_value_invariance(kind):
    h,q,c=inputs();other=copy.deepcopy(h);oq=copy.deepcopy(q)
    for row in [*other,oq]:
        if row['features'][COLUMNS[2]] is not None:row['features'][COLUMNS[2]]+=123.
    a=GapRectangle(c,kind).forecast(h,q,'W1');b=GapRectangle(c,kind).forecast(other,oq,'W1')
    assert a['hod_zone']==b['hod_zone'] and a['lod_zone']==b['lod_zone']
