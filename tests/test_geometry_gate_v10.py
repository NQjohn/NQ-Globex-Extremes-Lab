"""Synthetic adapter tests only; no019performance evaluation."""
from copy import deepcopy

import numpy as np
import pandas as pd
import pytest

from src.models.geometry_gate_v10 import GeometryCoverageGate,GEOMETRY_NAMES,METHODS


class UnreadableTruth:
    def __le__(self,other):raise AssertionError('Current/future truth was used')
    def __ge__(self,other):raise AssertionError('Current/future truth was used')
    def __lt__(self,other):raise AssertionError('Current/future truth was used')
    def __gt__(self,other):raise AssertionError('Current/future truth was used')


def fixture(n=320):
    experts={'a':[],'b':[]};publications=[]
    dates=pd.bdate_range('2023-01-02',periods=n)
    for i,d in enumerate(dates):
        sid=d.strftime('%Y-%m-%d');cut=d.tz_localize('America/New_York').tz_convert('UTC')
        p=dict(session=sid,mode='midnight',cutoff=cut.isoformat(),end=(cut+pd.Timedelta(hours=17)).isoformat(),
            contract='NQH3',anchor=27000.,atr=100.,observed=[27100.,26900.],
            features={'signal':float(i%5)},feature_source_latest=cut.isoformat())
        publications.append(p)
        base=dict(p,width_cap=50.,hod=27180.,lod=26820.,
            training_latest_end=(cut-pd.Timedelta(days=1)).isoformat())
        experts['a'].append(dict(base,hod_zone=[27100.,27150.],lod_zone=[26850.,26900.],state_probabilities=None))
        experts['b'].append(dict(base,hod_zone=[27150.,27200.],lod_zone=[26800.,26850.],state_probabilities=[0,.2,.3,.5]))
    current=deepcopy(publications[-2])
    history=[dict(end=p['end']) for p in publications[:-2]]
    return {'W1':experts},publications,current,history


@pytest.mark.parametrize('method',METHODS)
def test_current_truth_opaque_and_closed_training_only(method):
    sources,pubs,current,history=fixture()
    for expert in sources['W1'].values():
        for r in expert:
            if r['session']>=current['session']:r.update(hod=UnreadableTruth(),lod=UnreadableTruth(),training_valid=UnreadableTruth())
    # Publication store intentionally has no realized or certification fields.
    model=GeometryCoverageGate(method,columns=['signal'],journals=sources,publication_rows=pubs)
    result=model.forecast(history,current,'W1')
    assert result['metadata']['selected_expert']=='b'
    assert result['hod_zone']==[27150.,27200.] and result['lod_zone']==[26800.,26850.]
    assert result['predictive_rectangle_mass'] is None
    cut=pd.Timestamp(current['cutoff'])
    for k in ['training_latest_end','selector_latest_end','gate_fit_cutoff','source_forecast_cutoff','model_fit_cutoff']:
        assert pd.Timestamp(result['metadata'][k])<=cut
    assert np.isclose(result['metadata']['gate_training_total_weight'],result['metadata']['training_samples'])
    assert result['metadata']['training_candidate_rows']==2*result['metadata']['training_samples']


def test_geometry_is_only_known_proposals_and_known_prefix():
    sources,pubs,current,history=fixture(80)
    model=GeometryCoverageGate('geometry_full',columns=['signal'],journals=sources,publication_rows=pubs)
    names,g=model._geometry(current,'W1')
    assert g.shape==(2,len(GEOMETRY_NAMES)) and names==['a','b']
    cols={n:i for i,n in enumerate(GEOMETRY_NAMES)}
    assert g[0,cols['touch_both_atoms']]==1
    assert g[1,cols['touch_both_atoms']]==0
    assert g[0,cols['state_probabilities_known']]==0
    assert np.isnan(g[0,cols['state0']])
    assert g[1,cols['state_probabilities_known']]==1
    # Different current future labels cannot change proposal geometry.
    current['hod']=UnreadableTruth();current['lod']=UnreadableTruth()
    np.testing.assert_array_equal(g,model._geometry(current,'W1')[1])


def test_missing_candidates_and_unknown_closed_labels_do_not_expand_denominator():
    sources,pubs,current,history=fixture(90)
    for r in sources['W1']['a'][:-2]:r.update(hod_zone=None,lod_zone=None)
    for expert in sources['W1'].values():
        for r in expert[-12:-2]:r.update(hod=None,lod=None)
    model=GeometryCoverageGate('geometry_full',columns=['signal'],journals=sources,publication_rows=pubs)
    result=model.forecast(history,current,'W1')
    assert result['metadata']['training_samples']==88
    assert result['metadata']['training_candidate_rows']==88
    assert result['metadata']['gate_training_total_weight']==88
    # All unavailable on current session => an explicit missing forecast.
    for expert in model.sources['W1'].values():
        expert[current['session']]['hod_zone']=None;expert[current['session']]['lod_zone']=None
    result=model.forecast(history,current,'W1')
    assert result['hod_zone'] is None and result['metadata']['reason']=='no_available_source_expert'


def test_source_bounds_are_not_widened_and_bad_width_rejected():
    sources,pubs,current,history=fixture(80)
    sources['W1']['b'][-2]['lod_zone']=[26799.75,26850.]
    model=GeometryCoverageGate('geometry_compact',journals=sources,publication_rows=pubs)
    with pytest.raises(ValueError,match='cap/tick'):
        model.forecast(history,current,'W1')


def test_fit_preserves_publication_month_and_does_not_refit_on_unclosed_truth():
    sources,pubs,_,_=fixture()
    # Pick two consecutive publications inside the same month after enough history.
    i=next(i for i in range(200,300) if pubs[i]['session'][:7]==pubs[i+1]['session'][:7])
    first=deepcopy(pubs[i]);second=deepcopy(pubs[i+1])
    model=GeometryCoverageGate('geometry_full',columns=['signal'],journals=sources,publication_rows=pubs)
    a=model.forecast([],first,'W1')
    # First session has now closed but monthly model is still frozen; poison its
    # truth to detect an unannounced refit rather than merely checking timestamps.
    for expert in model.sources['W1'].values():expert[first['session']]['truth']=(UnreadableTruth(),UnreadableTruth())
    b=model.forecast([],second,'W1')
    assert a['metadata']['gate_fit_cutoff']==b['metadata']['gate_fit_cutoff']


def test_final_reserve_or_future_history_is_rejected():
    sources,pubs,current,history=fixture(80)
    model=GeometryCoverageGate('geometry_compact',journals=sources,publication_rows=pubs)
    with pytest.raises(ValueError,match='Future supplied'):
        model.forecast([dict(end=pd.Timestamp(current['cutoff'])+pd.Timedelta(hours=1))],current,'W1')
    current['session']='2025-01-02'
    with pytest.raises(ValueError,match='pre-2025'):
        model.forecast([],current,'W1')
