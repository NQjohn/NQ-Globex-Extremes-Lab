"""Invented source metadata and fixed donors only; no forest fits or cache I/O."""
from datetime import date,timedelta
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.features.fed_policy_context_v54 import COLUMNS
from src.models.fed_policy_context_v54 import FedPolicyContextRectangle,check_fed,CONTROL_MASS_ABS_TOLERANCE
from src.models.smooth_rectangle_v12 import SmoothRectangle


def row(day):
    cut=pd.Timestamp(day+'T00:00:00',tz='America/New_York')
    return dict(mode='midnight',session=day,cutoff=cut,end=cut+pd.Timedelta(hours=17),
        anchor=15000.,atr=100.,observed=(15010.,14990.),hod=15100.,lod=14900.,
        features={'x':.25,COLUMNS[0]:1.,COLUMNS[1]:7.75,COLUMNS[2]:float((date.fromisoformat(day)-date(2018,9,1)).days)},
        fed_policy_global_audit_passed=True,fed_policy_active_announcement_date='2018-10-01',
        fed_policy_active_version_event_date='2018-10-01',fed_policy_last_change_date='2018-09-01',
        fed_policy_available_at='2018-10-02T00:00:00-04:00',
        fed_policy_active_target_available_at='2018-10-02T00:00:00-04:00',
        fed_policy_evidence_latest_event_date='2018-10-01',
        feature_source_latest=pd.Timestamp('2018-10-02T00:00:00-04:00'),
        fed_policy_active_event_id='HTML:2018-10-01',
        fed_policy_evidence_event_ids=['HTML:2018-09-01','HTML:2018-10-01'],
        fed_policy_active_source_url='https://www.federalreserve.gov/newsevents/pressreleases/monetary20181001a.htm')


def fixture():
    history=[row(str(date(2018,11,1)+timedelta(days=i))) for i in range(60)]
    return history,row('2019-01-03')


class FixedDonors:
    def __init__(self):self.calls=[]
    def samples(self,history,current):
        self.calls.append((history,current))
        y=np.column_stack((np.linspace(.1,.9,60),np.linspace(.2,.7,60)))
        w=np.ones(60)/60
        return y,w,np.array([0.,0.,0.,1.]),dict(training_latest_end=history[-1]['end'],
            model_fit_cutoff=current['cutoff'],training_samples=60,calibration_samples=0,fallback=False)


@pytest.mark.parametrize('kind',['baseline','blank','quality','values'])
def test_fixed_masks_original_forest_scott_and_immutability(kind):
    _,current=fixture();model=FedPolicyContextRectangle(['x',*COLUMNS],kind)
    assert model.rule=='scott' and model.model.kind=='leaf_forest'
    original=dict(current['features']);masked=model.mask(current)
    if kind=='baseline':
        assert model.model.columns==['x'] and not set(COLUMNS)&masked['features'].keys()
    else:
        assert model.model.columns==['x',*COLUMNS]
        expected={'blank':[0.,0.,0.],'quality':[1.,0.,0.],
                  'values':[original[c] for c in COLUMNS]}[kind]
        assert [masked['features'][c] for c in COLUMNS]==expected
    assert current['features']==original


@pytest.mark.parametrize('cap',['W1','W2'])
def test_baseline_exact_original_geometry_support_and_predeclared_mass_parity(cap):
    history,current=fixture()
    baseline=FedPolicyContextRectangle(['x',*COLUMNS],'baseline');baseline.model=FixedDonors()
    original=SmoothRectangle(['x'],'scott');original.model=FixedDonors()
    got=baseline.forecast(history,current,cap);expected=original.forecast(history,current,cap)
    for k in ('hod_zone','lod_zone','width_cap'):assert got[k]==expected[k]
    assert np.array_equal(got['state_probabilities'],expected['state_probabilities'])
    assert abs(got['predictive_rectangle_mass']-expected['predictive_rectangle_mass'])<=1e-12
    for key in ('kernel_bandwidth_atr','effective_support','training_latest_end','model_fit_cutoff'):
        assert got['metadata'][key]==expected['metadata'][key]
    assert [r['session'] for r in baseline.model.calls[0][0]]==[r['session'] for r in history]
    assert all(r['features']=={'x':.25} for r in baseline.model.calls[0][0])
    assert got['metadata']['mass_is_calibrated'] is False
    for zone in (got['hod_zone'],got['lod_zone']):
        assert all(value*4==round(value*4) for value in zone)
        assert zone[1]-zone[0]<=got['width_cap']
    assert CONTROL_MASS_ABS_TOLERANCE==1e-12


def test_current_target_poison_is_not_cast_and_each_history_has_own_age():
    history,current=fixture()
    class Poison:
        def __float__(self):raise AssertionError('Current outcome read')
        def __reduce__(self):raise AssertionError('Current outcome serialized')
        def __deepcopy__(self,memo):raise AssertionError('Current outcome copied')
    current['hod']=current['lod']=Poison()
    current['future_hod']=current['future_lod']=current['training_valid']=Poison()
    model=FedPolicyContextRectangle(['x',*COLUMNS],'values');model.model=FixedDonors()
    model.forecast(history,current,'W1')
    assert len({r['features'][COLUMNS[2]] for r in model.model.calls[0][0]})==60
    assert model.model.calls[0][1]['features'][COLUMNS[1]]==7.75


@pytest.mark.parametrize('change',['future_end','own_equal_end','nan_end','naive_end','insufficient','too_many','duplicate','unordered','future_source','historical_own_age'])
def test_closed_training_and_lineage_guards_stop_before_stub_or_fit(change):
    history,current=fixture();model=FedPolicyContextRectangle(['x',*COLUMNS],'values');stub=FixedDonors();model.model=stub
    if change=='future_end':history[0]['end']=current['cutoff']+pd.Timedelta('1ns')
    elif change=='own_equal_end':history[0]['end']=history[0]['cutoff']
    elif change=='nan_end':history[0]['end']=pd.NaT
    elif change=='naive_end':history[0]['end']=pd.Timestamp('2018-11-01')
    elif change=='insufficient':history=history[:-1]
    elif change=='too_many':history=history*9
    elif change=='duplicate':history[1]=dict(history[0])
    elif change=='unordered':history=history[::-1]
    elif change=='future_source':history[0]['feature_source_latest']=current['cutoff']
    else:history[0]['features'][COLUMNS[2]]=current['features'][COLUMNS[2]]
    with pytest.raises(ValueError):model.forecast(history,current,'W1')
    assert stub.calls==[]


@pytest.mark.parametrize('change',['session2025','cutoff2025','nanosecond','globalFalse','global1','flag0','upperNone','ageNone','wrong_age','missing_ID','wrong_source','backdated_evidence','wrong_active_availability'])
def test_current_scope_and_provenance_fail_before_forecast(change):
    history,current=fixture();model=FedPolicyContextRectangle(['x',*COLUMNS],'values');stub=FixedDonors();model.model=stub
    if change=='session2025':current['session']='2025-01-01'
    elif change=='cutoff2025':current['cutoff']=pd.Timestamp('2025-01-01T00:00:00-05:00')
    elif change=='nanosecond':current['cutoff']+=pd.Timedelta('1ns')
    elif change=='globalFalse':current['fed_policy_global_audit_passed']=False
    elif change=='global1':current['fed_policy_global_audit_passed']=1
    elif change=='flag0':current['features'][COLUMNS[0]]=0.
    elif change=='upperNone':current['features'][COLUMNS[1]]=None
    elif change=='ageNone':current['features'][COLUMNS[2]]=None
    elif change=='wrong_age':current['features'][COLUMNS[2]]=1.
    elif change=='missing_ID':current['fed_policy_evidence_event_ids']=[]
    elif change=='wrong_source':current['fed_policy_active_source_url']='https://example.com/statement'
    elif change=='backdated_evidence':current['fed_policy_evidence_latest_event_date']='2019-01-02'
    else:current['fed_policy_active_target_available_at']='2018-10-03T00:00:00-04:00'
    with pytest.raises(ValueError):model.forecast(history,current,'W1')
    assert stub.calls==[]


def test_old_correction_available_later_without_resetting_active_change_age():
    current=row('2019-01-03')
    current.update(fed_policy_evidence_latest_event_date='2019-01-02',
        fed_policy_available_at='2019-01-03T00:00:00-05:00',
        feature_source_latest=current['cutoff'])
    check_fed(current)
    assert current['features'][COLUMNS[2]]==(date(2019,1,3)-date(2018,9,1)).days


@pytest.mark.parametrize('cap',['W3','W4','other'])
def test_only_frozen_caps_before_source_or_fit(cap):
    model=FedPolicyContextRectangle(['x',*COLUMNS],'values')
    with pytest.raises(ValueError):model.forecast(None,None,cap)


def test_fixed_model_config_and_no_stale_run_bindings():
    cfg=json.loads((Path(__file__).resolve().parents[1]/'configs/midnight_fed_policy_context_v54.json').read_bytes())
    assert type(cfg['implementation_only']) is bool
    if cfg['implementation_only']:
        assert cfg['external_verification']=={'path':None,'sha256':None}
    else:
        assert cfg['global_source_audit_passed'] is True
        assert cfg['external_verification']['path']=='results/FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54.json'
        assert re.fullmatch('[0-9a-f]{64}',cfg['external_verification']['sha256'])
    assert cfg['experiment_id']=='EXP-20261126-061' and cfg['width_models']==['W1','W2']
    assert (cfg['train_window'],cfg['min_train'],cfg['expected_all_eligible_sessions'])==(504,60,1551)
    assert cfg['methods_by_mode']['midnight']==['fed_baseline','fed_blank','fed_quality','fed_values']
    assert cfg['primary_comparison']=='fed_values minus fed_quality'
    assert cfg['control_predictive_mass_abs_tolerance']==1e-12
    assert cfg['feature_sets']['fed_policy_context']==['base','market','external','path','liquidity','deviations','fed_policy_context']
    assert cfg['promote_to_production'] is False
    if cfg['implementation_only']:
        assert 'feature_input_sha256' not in cfg
    else:
        assert re.fullmatch('[0-9a-f]{64}',cfg['feature_input_sha256'])


def test_defensive_probability_metadata_and_percap_cache_copies():
    history,current=fixture();model=FedPolicyContextRectangle(['x',*COLUMNS],'values');stub=FixedDonors();model.model=stub
    first=model.forecast(history,current,'W1')
    original_bands=list(first['metadata']['kernel_bandwidth_atr'])
    original_zone=first['hod_zone']
    first['state_probabilities'][:]=0
    first['metadata']['kernel_bandwidth_atr'].clear()
    first['metadata']['fed_policy_context_mode']='mutated'
    second=model.forecast(history,current,'W2')
    assert second['state_probabilities'].tolist()==[0.,0.,0.,1.]
    again=model.forecast(history,current,'W1')
    assert again['state_probabilities'].tolist()==[0.,0.,0.,1.]
    assert again['metadata']['kernel_bandwidth_atr']==original_bands
    assert again['metadata']['fed_policy_context_mode']=='values' and again['hod_zone']==original_zone
    again['state_probabilities'][:]=0
    assert model.forecast(history,current,'W1')['state_probabilities'].tolist()==[0.,0.,0.,1.]
    assert len(stub.calls)==1


@pytest.mark.parametrize('change',['observed','current_feature','historical_feature','historical_label','valid_evidence_id'])
@pytest.mark.parametrize('second_cap',['W1','W2'])
def test_publication_input_changes_rejected_before_cached_or_other_cap(change,second_cap):
    history,current=fixture();model=FedPolicyContextRectangle(['x',*COLUMNS],'values');stub=FixedDonors();model.model=stub
    model.forecast(history,current,'W1')
    if change=='observed':current['observed']=(15110.,14890.)
    elif change=='current_feature':current['features']['x']=.5
    elif change=='historical_feature':history[0]['features']['x']=.5
    elif change=='historical_label':history[0]['hod']+=1
    else:current['fed_policy_evidence_event_ids'].append('HTML:2018-06-01')
    with pytest.raises(ValueError,match='identity changed'):model.forecast(history,current,second_cap)
    assert len(stub.calls)==1


@pytest.mark.parametrize('identifier',['HTML:2030-01-01','HTML:2015-12-31','HTML:2019-01-01',
    'PDF:2018-10-01','HTML:2018-02-30','HTML:2018-1-01',2030])
def test_every_evidence_id_schema_budget_and_active_announcement_fence(identifier):
    current=row('2019-01-03');current['fed_policy_evidence_event_ids'].append(identifier)
    with pytest.raises(ValueError):check_fed(current)


def benchmark_synthetic_504_75():
    """Two cap validations, no mutable-id memo, no fit or real source reads."""
    from time import perf_counter
    history=[row(str(date(2018,11,1)+timedelta(days=i))) for i in range(504)]
    current=row(str(date(2018,11,1)+timedelta(days=504)))
    ids=['HTML:'+str(date(2018,7,1)+timedelta(days=i)) for i in range(74)]+['HTML:2018-10-01']
    for r in [*history,current]:r['fed_policy_evidence_event_ids']=list(ids)
    class Donors504(FixedDonors):
        def samples(self,history,current):
            self.calls.append((history,current))
            y=np.column_stack((np.linspace(.1,.9,504),np.linspace(.2,.7,504)))
            return y,np.ones(504)/504,np.array([0.,0.,0.,1.]),dict(training_latest_end=history[-1]['end'],
                model_fit_cutoff=current['cutoff'],training_samples=504,calibration_samples=0,fallback=False)
    model=FedPolicyContextRectangle(['x',*COLUMNS],'values');stub=Donors504();model.model=stub
    durations=[]
    for cap in ('W1','W2','W1'):
        start=perf_counter();model.forecast(history,current,cap);durations.append(perf_counter()-start)
    return {'history_rows':504,'ids_per_row':75,'calls':len(stub.calls),'seconds':durations,'fits':0}


def test_synthetic_maximum_support_75_ids_benchmark_has_one_donor_query_no_fit():
    report=benchmark_synthetic_504_75()
    assert report['history_rows']==504 and report['ids_per_row']==75
    assert report['calls']==1 and report['fits']==0 and all(t>=0 for t in report['seconds'])


def test_future_history_scope_rejected_before_feature_or_label_identity_access():
    history,current=fixture()
    class PoisonFeatures(dict):
        def get(self,*args):raise AssertionError('Future historical features read')
    class PoisonLabel:
        def __float__(self):raise AssertionError('Future historical target cast')
        def __reduce__(self):raise AssertionError('Future historical target serialized')
        def __deepcopy__(self,memo):raise AssertionError('Future historical target copied')
    history[0]['features']=PoisonFeatures()
    history[0]['hod']=history[0]['lod']=PoisonLabel()
    history[0]['end']=current['cutoff']+pd.Timedelta('1ns')
    model=FedPolicyContextRectangle(['x',*COLUMNS],'values');stub=FixedDonors();model.model=stub
    with pytest.raises(ValueError,match='closed'):model.forecast(history,current,'W1')
    assert stub.calls==[]
