import copy
import numpy as np
import pandas as pd
import pytest
from tests.test_honest_density_v11 import sample_rows
from src.models.sequence_analogue_v32 import CHANNELS,distances,SequenceAnalogueDistribution,SequenceAnalogueRectangle
from src.models.smooth_rectangle_v12 import SmoothRectangle


def fixture():
    h,q=copy.deepcopy(sample_rows());rng=np.random.default_rng(31)
    for p in [*h,q]:
        values=rng.normal(size=(6,4))
        p['features'].update({f'prefix_h{i}_{c}':float(values[i,j]) for i in range(6) for j,c in enumerate(CHANNELS)})
    return h,q


def test_alignment_identity_and_bounded_warp_known_shift():
    rng=np.random.default_rng(4);x=rng.normal(size=(8,6,4));q=rng.normal(size=(6,4));scale=np.array([1.,2.,3.,4.])
    assert np.allclose(distances(x,q,scale,0),np.mean(((x-q)/scale)**2,axis=(1,2)))
    assert np.all(distances(x,q,scale,1)<=distances(x,q,scale,0)+1e-12)
    a=np.tile(np.array([0,0,1,1,0,0])[:,None],(1,4));b=np.tile(np.array([0,1,1,0,0,0])[:,None],(1,4))
    assert distances(a[None,:],b,np.ones(4),1)[0]==0 and distances(a[None,:],b,np.ones(4),0)[0]>0


@pytest.mark.parametrize('kind',['aligned','warped'])
def test_selection_not_using_targets_and_current_direct_poison(kind):
    h,q=fixture();m=SequenceAnalogueDistribution(['x'],kind);y,w,p,meta=m.samples(h,q)
    yy,ww,pp,mm=m.samples(h,{**q,'hod':-1e12,'lod':1e12,'true_extension_state':99})
    assert np.array_equal(y,yy) and np.array_equal(w,ww) and np.array_equal(p,pp)
    hh=copy.deepcopy(h)
    for r in hh:r.update(hod=r['observed'][0]+1e6,lod=r['observed'][1]-1e6)
    _,_,_,poison=SequenceAnalogueDistribution(['x'],kind).samples(hh,q)
    assert poison['sequence_selected_sessions']==meta['sequence_selected_sessions']
    assert len(y)==60 and w.sum()==pytest.approx(1) and p.sum()==pytest.approx(1)
    a=SequenceAnalogueRectangle(['x'],kind)
    for wm in ['W1','W2']:
        z=a.forecast(h,q,wm)
        for lo,hi in [z['hod_zone'],z['lod_zone']]:assert hi-lo<=z['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=z['predictive_rectangle_mass']<=1+1e-12
    with pytest.raises(ValueError,match='Future'):m.samples([{**h[0],'end':q['cutoff']+pd.Timedelta(days=1)}]*60,q)
    with pytest.raises(ValueError,match='reserve'):m.samples(h,{**q,'session':'2025-01-01'})


def test_baseline_and_incomplete_prefix_fallback_exact():
    h,q=fixture();a=SequenceAnalogueRectangle(['x'],'baseline');b=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        z=a.forecast(h,q,wm);zz=b.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(z[k],zz[k])
    q=copy.deepcopy(q);q['features']['prefix_h2_close_z']=None
    f=SequenceAnalogueRectangle(['x'],'warped').forecast(h,q,'W1');ref=SmoothRectangle(['x'],'scott').forecast(h,q,'W1')
    assert f['hod_zone']==ref['hod_zone'] and f['lod_zone']==ref['lod_zone'] and f['metadata']['sequence_fallback']
