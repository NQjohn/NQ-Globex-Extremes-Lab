"""Synthetic tests validate the adapter, never assert research performance."""
from copy import deepcopy
import numpy as np
import pandas as pd
import pytest

from src.models.quantile_density_v9 import (
    MonthlyQuantileDensity, METHODS, complete_curve, calibrated_pit, inverse_curve,
)
from src.models.extension_distributions import project_pairs, states


def observations(n=220, all_zero=False):
    rng = np.random.default_rng(4321)
    current_cut = pd.Timestamp('2024-01-02T05:00:00Z')
    rows = []
    for i in range(n):
        end = current_cut-pd.Timedelta(days=n-i)
        ext = np.zeros(2) if all_zero else rng.exponential(.65, 2)*(rng.random(2)>.28)
        rows.append(dict(mode='midnight', session=end.strftime('%Y-%m-%d'),
            cutoff=end-pd.Timedelta(hours=17), end=end, anchor=16000., atr=100.,
            observed=[16020.,15980.], hod=16020.+ext[0]*100.,
            lod=15980.-ext[1]*100., features={'signal':float(rng.normal()),'ewma94':.7}))
    current=dict(mode='midnight',session='2024-01-02',cutoff=current_cut,
        end=current_cut+pd.Timedelta(hours=17),anchor=16000.,atr=100.,
        observed=[16020.,15980.],hod=99999.,lod=1.,
        features={'signal':.2,'ewma94':.8})
    return rows,current


def test_monotone_quantile_curve_and_tail_completion():
    curve=complete_curve([.3,.2,.1,.4,.6,.8,.7])
    assert len(curve)==9 and (np.diff(curve)>=0).all() and curve[0]>=0
    assert curve[-1]==pytest.approx(.8+(.8-.7)*.5)
    output=inverse_curve(np.linspace(0,1,50),curve)
    assert np.isfinite(output).all() and (np.diff(output)>=0).all()


def test_pit_randomizes_known_atoms_only():
    curve=complete_curve([0.,0.,0.,.5,.8,1.,2.])
    low=calibrated_pit(0.,curve,0.)
    high=calibrated_pit(0.,curve,1.)
    assert low==0 and high==pytest.approx(.3)


@pytest.mark.parametrize('kind',METHODS)
def test_current_future_labels_not_read_and_support_preserved(kind):
    history,current=observations()
    model=MonthlyQuantileDensity(['signal','ewma94'],kind)
    y,w,p,meta=model.samples(history,current)
    changed=deepcopy(current)
    changed.update(hod=-1e9,lod=1e9,future_hod=-1e9,future_lod=1e9,true_extension_state=0)
    yy,ww,pp,mm=model.samples(history,changed)
    np.testing.assert_array_equal(y,yy)
    np.testing.assert_array_equal(w,ww)
    np.testing.assert_array_equal(p,pp)
    assert (y>=0).all() and np.isfinite(y).all()
    assert np.isclose(w.sum(),1) and np.isclose(p.sum(),1)
    np.testing.assert_allclose(p,np.bincount(states(y),weights=w,minlength=4))
    points=project_pairs(y,current)
    assert (points[:,0]>=current['observed'][0]).all()
    assert (points[:,1]<=current['observed'][1]).all()
    assert meta['training_latest_end']<=meta['model_fit_cutoff']<=current['cutoff']
    assert meta['copula_calibration_latest_end']<=current['cutoff']


def test_history_future_row_rejected_before_fit():
    history,current=observations()
    history[-1]['end']=current['cutoff']+pd.Timedelta(hours=1)
    with pytest.raises(ValueError,match='Future training'):
        MonthlyQuantileDensity(['signal'],'quantile_hurdle_copula').samples(history,current)


@pytest.mark.parametrize('kind',METHODS)
def test_initial_fallback_is_explicit(kind):
    history,current=observations(70)
    y,w,p,meta=MonthlyQuantileDensity(['signal'],kind).samples(history,current)
    assert meta['fallback'] is True
    assert meta['quantile_fallback']=='extension_neighbors'
    assert (y>=0).all() and np.isclose(w.sum(),1) and np.isclose(p.sum(),1)


def test_unseen_positive_state_not_invented():
    history,current=observations(all_zero=True)
    y,w,p,meta=MonthlyQuantileDensity(['signal'],'quantile_hurdle_copula').samples(history,current)
    np.testing.assert_array_equal(y,np.zeros((1,2)))
    np.testing.assert_array_equal(p,[1.,0.,0.,0.])


def test_ewma_missing_is_reported_not_fabricated():
    history,current=observations()
    current['features']['ewma94']=None
    _,_,_,meta=MonthlyQuantileDensity(['signal'],'quantile_hurdle_ewma').samples(history,current)
    assert meta['fallback'] is True and meta['target_scale']=='ewma94'
