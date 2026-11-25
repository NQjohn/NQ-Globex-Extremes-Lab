"""Synthetic fixtures verify adapters only; they are not research market data."""
import copy

import numpy as np
import pandas as pd
import pytest

from src.models.joint_density_v9 import KINDS, JointDensityDistribution, cell_weights, marginal_bins


def data(n=240):
    rng = np.random.default_rng(17)
    cutoff = pd.Timestamp('2020-01-02T05:00Z')
    rows = []
    for i in range(n):
        end = cutoff - pd.Timedelta(days=n-i)
        ext = rng.exponential(.4, 2)
        ext[rng.random(2) < .2] = 0.
        rows.append(dict(mode='midnight', session=str(end.date()), cutoff=end-pd.Timedelta(hours=17),
            end=end, anchor=10000., atr=100., observed=[10010.,9990.],
            hod=10010.+100*ext[0], lod=9990.-100*ext[1],
            features={'x':float(rng.normal()), 'missing':None}))
    current = dict(mode='midnight', session='2020-01-02', cutoff=cutoff,
        anchor=10000., atr=100., observed=[10010.,9990.],
        features={'x':.2,'missing':None})
    return rows, current


@pytest.mark.parametrize('kind', KINDS)
def test_density_is_causal_finite_and_keeps_historical_support(kind):
    rows, current = data()
    model = JointDensityDistribution(['x','missing'], kind)
    y, w, p, meta = model.samples(rows, current)
    assert y.shape == (len(rows),2)
    assert np.isfinite(y).all() and (y>=0).all()
    assert np.isfinite(w).all() and (w>=0).all() and np.isclose(w.sum(),1)
    assert (p>=0).all() and np.isclose(p.sum(),1)
    assert meta['training_latest_end']<=meta['model_fit_cutoff']<=current['cutoff']
    changed = copy.deepcopy(current)
    changed.update(hod=1e10,lod=-1e10,future_hod=1e10,future_lod=-1e10,true_extension_state=3)
    y2,w2,p2,_ = model.samples(rows,changed)
    np.testing.assert_array_equal(y,y2)
    np.testing.assert_array_equal(w,w2)
    np.testing.assert_array_equal(p,p2)


def test_zero_atom_and_positive_bins_do_not_merge():
    values = np.array([0., .0001, .1, .25, .5, 2.])
    got = marginal_bins(values,np.array([.125,.25,.5,1.,2.]))
    np.testing.assert_array_equal(got,[0,1,1,3,4,6])
    with pytest.raises(ValueError):marginal_bins([-1.],np.array([.5]))


def test_unsupported_cartesian_cells_never_create_fake_pairs():
    h=np.array([0,1,1]);l=np.array([1,0,0]);mass=np.array([[.9,.04],[.06,0.]])
    w=cell_weights(h,l,mass,np.ones(3))
    np.testing.assert_allclose(w,[.4,.3,.3])


def test_future_training_label_is_rejected_before_fit():
    rows,current=data()
    rows[-1]['end']=current['cutoff']+pd.Timedelta(seconds=1)
    with pytest.raises(ValueError,match='Future training'):
        JointDensityDistribution(['x']).samples(rows,current)


def test_future_current_features_are_rejected_before_prediction():
    rows,current=data()
    current['feature_source_latest']=current['cutoff']+pd.Timedelta(seconds=1)
    with pytest.raises(ValueError,match='Unavailable current'):
        JointDensityDistribution(['x']).samples(rows,current)


def test_final_reserve_and_other_publication_rejected():
    rows,current=data()
    current['session']='2025-01-02'
    with pytest.raises(ValueError,match='Final reserve'):
        JointDensityDistribution(['x']).samples(rows,current)
    current['session']='2020-01-02'; current['mode']='globex_open'
    with pytest.raises(ValueError,match='midnight-only'):
        JointDensityDistribution(['x']).samples(rows,current)


def test_quantile_thresholds_stay_frozen_within_month():
    rows,current=data()
    model=JointDensityDistribution(['x'],'joint_bins_quantile')
    _,_,_,meta=model.samples(rows,current)
    new=copy.deepcopy(rows);new[-1]['hod']+=100000
    _,_,_,meta2=model.samples(new,current)
    assert meta2['density_h_edges']==meta['density_h_edges']


def test_small_history_fallback_uses_only_closed_pairs():
    rows,current=data(100)
    y,w,p,meta=JointDensityDistribution(['x']).samples(rows,current)
    assert meta['fallback'] and np.isclose(w.sum(),1) and np.isclose(p.sum(),1)
    assert (y>=0).all()
