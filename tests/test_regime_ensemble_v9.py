"""Synthetic fixtures validate causality, never research performance."""
from copy import deepcopy

import numpy as np
import pandas as pd
import pytest

from src.models.regime_ensemble_v9 import CausalExpertSelector,CONTEXT_COLUMNS,METHODS


class UnreadableTruth:
    def __le__(self,other):raise AssertionError('Current/future truth was read')
    def __ge__(self,other):raise AssertionError('Current/future truth was read')
    def __lt__(self,other):raise AssertionError('Current/future truth was read')
    def __gt__(self,other):raise AssertionError('Current/future truth was read')


def fixture_sources(n=90):
    rows={'a':[],'b':[]};features={}
    dates=pd.bdate_range('2023-01-02',periods=n)
    for i,d in enumerate(dates):
        sid=d.strftime('%Y-%m-%d')
        cut=d.tz_localize('America/New_York').tz_convert('UTC')
        features[sid]={k:.2+i/1000 for k in CONTEXT_COLUMNS}
        base=dict(session=sid,mode='midnight',cutoff=cut.isoformat(),
            end=(cut+pd.Timedelta(hours=17)).isoformat(),contract='NQH3',
            anchor=27000.,atr=100.,observed=[27100.,26900.],width_cap=50.,
            hod=27180.,lod=26820.,training_latest_end=(cut-pd.Timedelta(days=1)).isoformat())
        rows['a'].append(dict(base,hod_zone=[27100.,27150.],lod_zone=[26850.,26900.]))
        rows['b'].append(dict(base,hod_zone=[27150.,27200.],lod_zone=[26800.,26850.]))
    p=rows['a'][-2]
    current={k:p[k] for k in ['session','mode','cutoff','end','contract','anchor','atr','observed']}
    current['features']=features[current['session']]
    history=[dict(end=r['end']) for r in rows['a'][:-2]]
    return {'W1':rows},features,current,history


@pytest.mark.parametrize('method',METHODS)
def test_current_future_truth_and_target_certification_are_not_inputs(method):
    sources,features,current,history=fixture_sources()
    sid=current['session']
    for expert in sources['W1'].values():
        for r in expert:
            if r['session']>=sid:r.update(hod=UnreadableTruth(),lod=UnreadableTruth())
    selector=CausalExpertSelector(method,journals=sources,feature_rows=features)
    answer=selector.forecast(history,current,'W1')
    assert answer['metadata']['selected_expert']=='b'
    assert answer['hod_zone']==[27150.,27200.]
    assert answer['lod_zone']==[26800.,26850.]
    assert answer['predictive_rectangle_mass'] is None
    cut=pd.Timestamp(current['cutoff'])
    for key in ['training_latest_end','model_fit_cutoff','selector_latest_end','source_forecast_cutoff']:
        assert pd.Timestamp(answer['metadata'][key])<=cut


def test_only_past_outcomes_can_change_selection():
    sources,features,current,history=fixture_sources()
    selected=CausalExpertSelector('expert_beta63',journals=sources,feature_rows=features).forecast(history,current,'W1')
    assert selected['metadata']['selected_expert']=='b'
    other=deepcopy(sources)
    for expert in other['W1'].values():
        for r in expert:
            if pd.Timestamp(r['end'])<=pd.Timestamp(current['cutoff']):r.update(hod=27120.,lod=26880.)
    selected=CausalExpertSelector('expert_beta63',journals=other,feature_rows=features).forecast(history,current,'W1')
    assert selected['metadata']['selected_expert']=='a'


def test_unknown_labels_and_missing_predictions_remain_failures():
    sources,features,current,history=fixture_sources()
    for name,expert in sources['W1'].items():
        for r in expert[:-2]:
            if name=='a':r.update(hod=27120.,lod=26880.)
            else:r.update(hod_zone=None,lod_zone=None)
    # Several unknown outcomes cannot be dropped to inflate an expert's rate.
    for expert in sources['W1'].values():
        for r in expert[-12:-2]:r.update(hod=None,lod=None)
    answer=CausalExpertSelector('expert_beta63',journals=sources,feature_rows=features).forecast(history,current,'W1')
    assert answer['metadata']['selected_expert']=='a'
    assert answer['metadata']['training_samples']==63
    assert np.isclose(answer['metadata']['gate_score'],54/65)


def test_current_missing_expert_cannot_be_selected():
    sources,features,current,history=fixture_sources()
    sources['W1']['b'][-2].update(hod_zone=None,lod_zone=None)
    answer=CausalExpertSelector('expert_beta63',journals=sources,feature_rows=features).forecast(history,current,'W1')
    assert answer['metadata']['selected_expert']=='a'


def test_zone_cap_and_tick_mismatch_is_rejected():
    sources,features,current,history=fixture_sources()
    sources['W1']['b'][-2]['hod_zone']=[27150.,27200.25]
    with pytest.raises(ValueError,match='cap or NQ tick'):
        CausalExpertSelector('expert_beta63',journals=sources,feature_rows=features).forecast(history,current,'W1')


def test_current_snapshot_or_future_history_mismatch_is_rejected():
    sources,features,current,history=fixture_sources()
    future_history=history+[dict(end=pd.Timestamp(current['cutoff'])+pd.Timedelta(hours=1))]
    with pytest.raises(ValueError,match='Future training'):
        CausalExpertSelector('expert_beta63',journals=sources,feature_rows=features).forecast(future_history,current,'W1')
    current['anchor']+=.25
    with pytest.raises(ValueError,match='does not match'):
        CausalExpertSelector('expert_beta63',journals=sources,feature_rows=features).forecast(history,current,'W1')


def test_forecast_does_not_mutate_source_zones():
    sources,features,current,history=fixture_sources()
    selector=CausalExpertSelector('expert_beta63',journals=sources,feature_rows=features)
    a=selector.forecast(history,current,'W1');a['hod_zone'][0]=1
    b=selector.forecast(history,current,'W1')
    assert b['hod_zone']==[27150.,27200.]
