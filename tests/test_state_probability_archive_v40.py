import copy,json
import numpy as np
import pandas as pd
import pytest
import scripts.build_state_probability_archive_v40 as archive
from src.models.extension_distributions import MonthlyDistribution


def row(day,**changes):
    cut=pd.Timestamp(day+' 00:00',tz='America/New_York').tz_convert('UTC')
    r=dict(session=day,mode='midnight',contract='NQ_fixture',cutoff=cut,end=cut+pd.Timedelta(hours=17),
        feature_source_latest=cut-pd.Timedelta(minutes=5),anchor=100.,atr=10.,observed=[102.,98.],
        hod=103.,lod=97.,future_hod=103.,future_lod=97.,valid=True,training_valid=True,
        input_reason=None,features={'x':float(cut.day)})
    return {**r,**changes}


def old_journal(source,p=None,reason=None):
    return {k:v for k,v in {**source,'state_probabilities':[.1,.2,.3,.4] if p is None else p,
        'training_latest_end':pd.Timestamp('2018-01-01',tz='UTC'),
        'model_fit_cutoff':source['cutoff'],'training_samples':60,'calibration_samples':0,
        'fallback':False,'reason':reason}.items() if k!='features'}


class RecordingSampler:
    def __init__(self):self.calls=[]
    def samples(self,history,current,min_train):
        assert not set(current)&{'hod','lod','future_hod','future_lod','training_valid','true_extension_state'}
        assert all(r['end']<=current['cutoff'] for r in history)
        self.calls.append((copy.deepcopy(history),copy.deepcopy(current),min_train))
        return np.zeros((len(history),2)),np.full(len(history),1/len(history)),np.array([.4,.3,.2,.1]),{
            'training_latest_end':max(r['end'] for r in history),'model_fit_cutoff':current['cutoff']}


def test_generated_history_is_closed_and_labels_attach_after_prediction():
    source=[row('2018-01-01'),row('2018-01-02',end=pd.Timestamp('2018-01-10',tz='UTC')),
        row('2018-01-03'),row('2018-01-04')]
    original=copy.deepcopy(source);sampler=RecordingSampler()
    result,audit=archive.build_archive(source,['x'],{'W1':[],'W2':[]},sampler,min_train=1,train_window=2)
    assert source==original and len(result)==4
    assert [h[0]['session'] for h,q,n in sampler.calls]==['2018-01-01']*3
    assert [r['session'] for r in sampler.calls[-1][0]]==['2018-01-01','2018-01-03']
    assert result[0]['forecast_available'] is False and result[0]['state_certifiable'] is True
    assert result[0]['reason']=='insufficient_training_history' and result[0]['realized_state']==3
    assert result[-1]['label_available_at']==archive.time_text(source[-1]['end'])
    assert result[-1]['forecast_available_at']==archive.time_text(source[-1]['cutoff'])
    assert audit['phase_counts']['generated_pre2019']['missing_forecast_with_certifiable_label']==1


def test_real_sampler_current_label_poison_changes_label_only():
    source=[row(f'2018-01-{i:02d}',hod=102.+i%3,lod=98.-i%2) for i in range(1,9)]
    a,_=archive.build_archive(source,['x'],{'W1':[],'W2':[]},
        MonthlyDistribution(['x'],'leaf_forest',manage_threads=False),min_train=2,train_window=5)
    poisoned=copy.deepcopy(source)
    poisoned[-1].update(hod=None,lod=None,future_hod=-1e30,future_lod=1e30,
        training_valid=False,true_extension_state=99)
    b,_=archive.build_archive(poisoned,['x'],{'W1':[],'W2':[]},
        MonthlyDistribution(['x'],'leaf_forest',manage_threads=False),min_train=2,train_window=5)
    assert a[-1]['state_probabilities']==b[-1]['state_probabilities']
    assert a[-1]['training_latest_end']==b[-1]['training_latest_end']
    assert b[-1]['forecast_available'] is True and b[-1]['state_certifiable'] is False
    assert b[-1]['realized_state'] is None


def test_old_rows_copy_caps_metadata_and_never_call_sampler():
    class Forbidden:
        def samples(self,*args):raise AssertionError('2019 refit forbidden')
    past=row('2018-12-31',valid=False,input_reason='unavailable_input')
    current=row('2019-01-01');j=old_journal(current)
    result,audit=archive.build_archive([past,current],['x'],{'W1':[j],'W2':[copy.deepcopy(j)]},
        Forbidden(),min_train=1,train_window=2)
    copied=result[-1]
    assert copied['source']=='immutable_022' and copied['state_probabilities']==j['state_probabilities']
    assert copied['training_latest_end']==archive.time_text(j['training_latest_end'])
    assert copied['model_fit_cutoff']==archive.time_text(j['model_fit_cutoff'])
    assert audit['reference_width_parity_rows']=={'W1':1,'W2':1}


def test_old_missing_forecast_keeps_certifiable_state_and_reason():
    current=row('2019-01-01',valid=False,input_reason='missing_prefix')
    journal=old_journal(current,reason='missing_prefix')
    journal.update(state_probabilities=None,training_latest_end=None,model_fit_cutoff=None)
    result,_=archive.build_archive([current],['x'],{'W1':[journal],'W2':[copy.deepcopy(journal)]},
        RecordingSampler(),min_train=1,train_window=2)
    assert result[0]['forecast_available'] is False and result[0]['state_probabilities'] is None
    assert result[0]['reason']=='missing_prefix' and result[0]['state_certifiable'] is True
    assert result[0]['realized_state']==3 and result[0]['training_latest_end'] is None


@pytest.mark.parametrize('field,value',[('state_probabilities',[.4,.3,.2,.1]),
    ('model_fit_cutoff',pd.Timestamp('2018-12-31',tz='UTC')),('anchor',101.)])
def test_old_cap_or_source_disagreement_is_rejected(field,value):
    past=row('2018-12-31',valid=False,input_reason='unavailable_input');current=row('2019-01-01')
    a=old_journal(current);b={**a,field:value}
    with pytest.raises(AssertionError,match='parity'):
        archive.build_archive([past,current],['x'],{'W1':[a],'W2':[b]},RecordingSampler(),min_train=1,train_window=2)


def test_absence_is_not_unknown_label_and_archive_contains_no_prices():
    source=[row('2018-01-01',valid=False,input_reason='missing_input'),
        row('2018-01-02',training_valid=False,hod=None,lod=None)]
    result,audit=archive.build_archive(source,['x'],{'W1':[],'W2':[]},RecordingSampler(),min_train=1,train_window=2)
    assert result[0]['forecast_available'] is False and result[0]['state_certifiable'] is True
    assert result[1]['forecast_available'] is True and result[1]['state_certifiable'] is False
    forbidden={'features','anchor','atr','observed','hod','lod','future_hod','future_lod','hod_zone','lod_zone'}
    assert all(set(r)==archive.ROW_FIELDS and not set(r)&forbidden for r in result)
    c=audit['phase_counts']['generated_pre2019']
    assert c['forecasts_missing']==1 and c['labels_unknown']==1
    assert c['missing_forecast_with_certifiable_label']==1 and c['available_forecast_with_unknown_label']==1
    with pytest.raises(AssertionError,match='Final holdout'):
        archive.build_archive([row('2025-01-01')],['x'],{'W1':[],'W2':[]},RecordingSampler())


def test_physical_state_known_without_atr_or_training_validity():
    source=[row('2018-01-01',valid=False,training_valid=False,atr=None,input_reason='atr_unavailable')]
    result,audit=archive.build_archive(source,['x'],{'W1':[],'W2':[]},RecordingSampler(),min_train=1,train_window=2)
    assert result[0]['forecast_available'] is False and result[0]['state_certifiable'] is True
    assert result[0]['realized_state']==3 and source[0]['training_valid'] is False
    assert audit['phase_counts']['generated_pre2019']['missing_forecast_with_certifiable_label']==1
    for hod,lod,state in [(102.,98.,0),(103.,98.,1),(102.,97.,2),(103.,97.,3)]:
        assert archive.physical_state(row('2018-01-01',hod=hod,lod=lod,training_valid=False))==state
    for bad in [dict(hod=None),dict(lod=None),dict(observed=None),dict(observed=[float('nan'),98.]),
        dict(hod=101.),dict(lod=99.)]:
        assert archive.physical_state(row('2018-01-01',**bad)) is None


def test_byte_immutable_rebuild(tmp_path,monkeypatch):
    monkeypatch.setattr(archive,'ROOT',tmp_path)
    payload={'fixed':[1,None,False]}
    archive.immutable_json('artifact.json',payload);first=(tmp_path/'artifact.json').read_bytes()
    archive.immutable_json('artifact.json',copy.deepcopy(payload))
    assert (tmp_path/'artifact.json').read_bytes()==first
    assert json.loads(first)==payload
    with pytest.raises(AssertionError,match='Immutable rebuild'):
        archive.immutable_json('artifact.json',{'fixed':[2]})
