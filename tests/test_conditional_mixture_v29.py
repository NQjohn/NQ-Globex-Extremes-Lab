from types import SimpleNamespace
import copy
import numpy as np
import pandas as pd
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.conditional_mixture_v29 import conditional_components,ConditionalHurdleMixture,ConditionalMixtureRectangle,CONTEXT
from src.models.smooth_rectangle_v12 import SmoothRectangle


def fixture():
    h,q=copy.deepcopy(sample_rows())
    for i,p in enumerate(h):
        s=i%4;p['hod']=p['observed'][0]+(10+i%13 if s&1 else 0)
        p['lod']=p['observed'][1]-(12+i%17 if s&2 else 0)
        p['features'].update({k:float((i+j)%19)/19 for j,k in enumerate(CONTEXT)})
    q['features'].update({k:.4 for k in CONTEXT})
    return h,q


def test_conditional_gaussian_formula():
    model=SimpleNamespace(weights_=np.array([1.]),means_=np.array([[1.,2.]]),covariances_=np.array([[[1.,.5],[.5,2.]]]))
    w,means,covs=conditional_components(model,np.array([3.]),1)
    assert w[0]==1 and means[0][0]==3 and covs[0][0,0]==1.75


def test_baseline_and_compact_exact_controls():
    h,q=fixture()
    for kind,columns in [('baseline',['x']),('compact',CONTEXT)]:
        a=ConditionalMixtureRectangle(['x'],kind);b=SmoothRectangle(columns,'scott')
        for wm in ['W1','W2']:
            p=a.forecast(h,q,wm);pp=b.forecast(h,q,wm)
            for k in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],pp[k])


def test_mixture_scenarios_states_and_poison_without_selector_cache():
    h,q=fixture();m=ConditionalHurdleMixture();y,w,p,meta=m.samples(h,q)
    yy,ww,pp,_=m.samples(h,{**q,'hod':-1e12,'lod':1e12,'true_extension_state':99,'training_valid':False})
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    assert np.isfinite(y).all() and (y>=0).all() and w.sum()==pytest.approx(1)
    assert p.sum()==pytest.approx(1) and np.allclose(p,meta['mixture_predicted_state_mass'])
    assert meta['training_latest_end']<=meta['model_fit_cutoff']<=q['cutoff']
    assert meta['predictive_scenarios'] and meta['mixture_log_clip_count']>=0
    a=ConditionalMixtureRectangle(['x'],'mixture')
    for wm in ['W1','W2']:
        z=a.forecast(h,q,wm)
        assert 0<=z['predictive_rectangle_mass']<=1+1e-12
        for lo,hi in [z['hod_zone'],z['lod_zone']]:assert hi-lo<=z['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):m.samples([{**h[0],'end':q['cutoff']+pd.Timedelta(days=1)}]*60,q)
    with pytest.raises(ValueError,match='reserve'):m.samples(h,{**q,'session':'2025-01-01'})
    with pytest.raises(ValueError,match='Backward'):m.samples(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)})


def test_small_states_empirical_and_warmup():
    h,q=fixture()
    for i,r in enumerate(h):
        if i>=20:r.update(hod=r['observed'][0]+10,lod=r['observed'][1]-10)
    y,w,p,meta=ConditionalHurdleMixture().samples(h,q)
    assert {1,2}.issubset(meta['mixture_empirical_states']) and w.sum()==pytest.approx(1)
    m=ConditionalHurdleMixture().samples(h[-100:],q)
    assert m[3]['fallback'] and not m[3]['predictive_scenarios']
