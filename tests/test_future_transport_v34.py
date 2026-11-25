import copy
import numpy as np
import pandas as pd
import pytest
from src.models.future_transport_v34 import future_pairs,apply_barriers,FutureTransportDistribution,FutureTransportRectangle
from src.models.extension_distributions import MonthlyDistribution,target_pairs,states,nearest_indices
from src.models.indicator_research import matrix,median_values,impute
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def fixture():
    h,q=copy.deepcopy(sample_rows())
    for i,r in enumerate(h):
        # Both genuinely censored and extending paths, with paired directions.
        r['future_hod']=r['hod'] if i%3 else r['observed'][0]-10
        r['future_lod']=r['lod'] if i%4 else r['observed'][1]+10
        r['hod']=max(r['observed'][0],r['future_hod'])
        r['lod']=min(r['observed'][1],r['future_lod'])
    return h,q


def test_future_encoding_recovers_original_targets_and_current_barriers():
    h,q=fixture();u=future_pairs(h)
    for i,r in enumerate(h):assert np.allclose(apply_barriers(u[i:i+1],r)[0],target_pairs([r])[0])
    q={**q,'observed':[10005,9995]}
    y=apply_barriers(u,q)
    assert np.allclose(y,np.maximum(u-np.array([5,5])/q['atr'],0))
    # A censored historical high can become an extending current scenario.
    assert target_pairs([h[0]])[0,0]==0 and apply_barriers(u[:1],{**h[0],'observed':[10005,9995]})[0,0]>0
    with pytest.raises(ValueError,match='identity'):future_pairs([{**h[0],'hod':1e8}])
    with pytest.raises(ValueError,match='closed future'):future_pairs([{**h[0],'future_hod':None}])


def test_transport_has_exact_baseline_weights_and_monthly_support():
    h,q=fixture();base=MonthlyDistribution(['x'],'leaf_forest',manage_threads=False)
    model=FutureTransportDistribution(['x'],'transport')
    _,w,_,_=base.samples(h,q);y,ww,p,m=model.samples(h,q)
    assert np.array_equal(w,ww) and model.support_sessions==[r['session'] for r in h]
    assert np.array_equal(y,apply_barriers(future_pairs(h),q))
    assert np.allclose(p,np.bincount(states(y),weights=ww,minlength=4))
    # Sliding history within the same month must not misalign cached dates.
    later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    yy,www,_,_=model.samples(h[1:],later);_,bw,_,_=base.samples(h[1:],later)
    assert np.array_equal(www,bw) and np.array_equal(yy,apply_barriers(future_pairs(h),later))
    assert m['future_support_count']==len(h)


def test_learned_future_uses_same_forest_on_encoded_targets():
    h,q=fixture();u=future_pairs(h)
    synthetic=[{**r,'hod':r['observed'][0]+v[0]*r['atr'],'lod':r['observed'][1]-v[1]*r['atr']} for r,v in zip(h,u)]
    expected=MonthlyDistribution(['x'],'leaf_forest',manage_threads=False)
    _,w,_,_=expected.samples(synthetic,q)
    model=FutureTransportDistribution(['x'],'learned');y,ww,_,_=model.samples(h,q)
    assert np.array_equal(w,ww) and np.array_equal(y,apply_barriers(u,q))
    assert np.array_equal(model.base.forest.apply(model.base.x),expected.forest.apply(expected.x))


@pytest.mark.parametrize('kind',['transport','learned'])
def test_direct_sampler_poison_causality_fallback_and_caps(kind):
    h,q=fixture();original=copy.deepcopy(h);model=FutureTransportRectangle(['x'],kind)
    y,w,p,_=model.model.samples(h,q)
    poison={**q,'hod':-1e12,'lod':1e12,'future_hod':-1e15,'future_lod':1e15,'training_valid':False,'true_extension_state':99}
    yy,ww,pp,_=model.model.samples(h,poison)
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    assert h==original
    for wm in ['W1','W2']:
        z=model.forecast(h,q,wm)
        for lo,hi in [z['hod_zone'],z['lod_zone']]:assert hi-lo<=z['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=z['predictive_rectangle_mass']<=1+1e-12
    with pytest.raises(ValueError,match='Future'):model.model.samples([{**r,'end':q['cutoff']+pd.Timedelta(days=1)} for r in h],q)
    with pytest.raises(ValueError,match='Backward'):model.model.samples(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)})
    small=h[:100];fallback=FutureTransportDistribution(['x'],kind)
    fy,fw,_,fm=fallback.samples(small,q)
    raw=matrix(small,['x']);median=median_values(raw)
    ids=nearest_indices(impute(raw,median),impute(matrix([q],['x']),median)[0],60)
    assert fallback.support_sessions==[small[i]['session'] for i in ids]
    assert np.array_equal(fy,apply_barriers(future_pairs([small[i] for i in ids]),q))
    assert fm['fallback'] and np.allclose(fw,np.ones(60)/60)


def test_baseline_is_exact_scott():
    h,q=fixture();new=FutureTransportRectangle(['x'],'baseline');old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=new.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(a[k],b[k])
