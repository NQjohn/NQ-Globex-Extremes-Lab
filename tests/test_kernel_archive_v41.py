import copy,math
import numpy as np
import pandas as pd
import pytest
import scripts.build_kernel_archive_v41 as archive
from src.models.kernel_mixture_v41 import kernel_bandwidth,mixed_log_density
from src.models.extension_distributions import states
from src.prediction.zones import width


def row(day,**changes):
    cut=pd.Timestamp(day+' 00:00',tz='America/New_York').tz_convert('UTC')
    return {**dict(session=day,mode='midnight',contract='NQ_fixture',cutoff=cut,
        end=cut+pd.Timedelta(hours=17),feature_source_latest=cut-pd.Timedelta(minutes=5),
        anchor=100.,atr=10.,observed=[102.,98.],hod=103.,lod=97.,future_hod=103.,future_lod=97.,
        valid=True,training_valid=True,input_reason=None,features={'x':1.}),**changes}


def inputs(rows):
    native=copy.deepcopy(rows)
    for r in native:
        r['features']['native_x']=2.
        r['native_texture_assumed_available_at']=r['cutoff']-pd.Timedelta(minutes=1)
    return {'022_deviations':copy.deepcopy(rows),'027_native_compact':native}


def empty_journals():return {key:{'W1':[],'W2':[]} for key in archive.SOURCE_KEYS}


class FakeKernel:
    def __init__(self,y):self.fixed=np.asarray(y,float);self.key=None;self.kernel_calls=0;self.forecast_calls=0;self.queries=[]
    def forecast(self,history,current,wm):
        self.forecast_calls+=1
        assert not set(current)&{'hod','lod','future_hod','future_lod','true_extension_state','training_valid'}
        assert all(r['end']<=current['cutoff'] for r in history)
        if self.key!=current['session']:
            self.key=current['session'];self.kernel_calls+=1;self.queries.append(copy.deepcopy(current))
            self.y=self.fixed.copy();self.w=np.full(len(self.y),1/len(self.y))
            self.p=np.bincount(states(self.y),weights=self.w,minlength=4)
            self.meta=dict(training_latest_end=max(r['end'] for r in history),model_fit_cutoff=current['cutoff'],
                training_samples=len(history),calibration_samples=0,fallback=False,kernel_bandwidth_rule='scott',
                kernel_bandwidth_atr=kernel_bandwidth(self.y,self.w,current['atr']).tolist(),effective_support=float(len(self.y)))
        cap=width(wm,current['anchor']);span=np.floor(cap*4)/4;h,l=current['observed']
        return dict(hod_zone=(h,h+span),lod_zone=(l-span,l),width_cap=cap,
            state_probabilities=self.p.copy(),predictive_rectangle_mass=.25,metadata=copy.deepcopy(self.meta))


def fake_models():return {'022_deviations':FakeKernel([[0,0]]),'027_native_compact':FakeKernel([[1,1]])}


def test_mixed_measure_atoms_and_positive_pdf_have_manual_log_density():
    assert mixed_log_density([[0,0],[1,1]],[.25,.75],[.2,.3],[0,0])==pytest.approx(math.log(.25))
    normalizer=.5*(1+math.erf(5/math.sqrt(2)))
    expected=-.5*math.log(2*math.pi)-math.log(.2)-math.log(normalizer)
    assert mixed_log_density([[1,0]],[1.],[.2,.3],[1,0])==pytest.approx(expected)
    assert np.isneginf(mixed_log_density([[0,0]],[1.],[.2,.3],[1,0]))


def test_generation_scores_truth_after_both_sources_and_keeps_missing_distinct():
    rows=[row('2018-01-01',valid=False,input_reason='missing_input'),row('2018-01-02'),
        row('2018-01-03',hod=None,lod=None,training_valid=False)]
    data=inputs(rows);original=copy.deepcopy(data);models=fake_models()
    result,audit=archive.build_archive(data,{k:['x'] for k in archive.SOURCE_KEYS},empty_journals(),models,min_train=1,train_window=2)
    assert data==original and len(result)==3
    first,known,unknown=result
    assert first['target_certifiable'] is True and first['realized_state']==3
    for s in first['sources'].values():
        assert s['forecast_available'] is False and s['log_density_at_truth'] is None
        assert s['log_density_is_zero'] is False and s['log_density_reason']=='missing_forecast'
    a,b=known['sources'].values()
    assert a['log_density_at_truth'] is None and a['log_density_is_zero'] is True
    assert a['log_density_reason']=='structural_zero'
    assert np.isfinite(b['log_density_at_truth']) and b['log_density_is_zero'] is False
    assert unknown['target_certifiable'] is False
    assert all(s['forecast_available'] and s['log_density_at_truth'] is None and not s['log_density_is_zero']
        and s['log_density_reason']=='unknown_target' for s in unknown['sources'].values())
    assert all(m.kernel_calls==2 and m.forecast_calls==4 for m in models.values())
    assert audit['phase_counts']['2017_2018']['structural_zero_one_source']==1
    latest=data['027_native_compact'][1]['native_texture_assumed_available_at']
    assert known['sources']['027_native_compact']['feature_source_latest']==archive.time_text(latest)
    assert known['feature_source_latest']==archive.time_text(latest)
    assert known['label_available_at']==archive.time_text(rows[1]['end'])
    assert all(not set(s)&{'_y','_w','anchor','atr','observed','hod','lod','features'} for r in result for s in r['sources'].values())


def test_current_truth_poison_does_not_change_source_kernel_payload():
    rows=[row('2018-01-01'),row('2018-01-02')];a=fake_models();b=fake_models()
    clean,_=archive.build_archive(inputs(rows),{k:['x'] for k in archive.SOURCE_KEYS},empty_journals(),a,min_train=1,train_window=2)
    poisoned=copy.deepcopy(rows);poisoned[-1].update(hod=None,lod=None,future_hod=-1e30,future_lod=1e30,training_valid=False)
    dirty,_=archive.build_archive(inputs(poisoned),{k:['x'] for k in archive.SOURCE_KEYS},empty_journals(),b,min_train=1,train_window=2)
    for key in archive.SOURCE_KEYS:
        for field in ['state_probabilities','kernel_bandwidth_atr','training_latest_end','model_fit_cutoff']:
            assert clean[-1]['sources'][key][field]==dirty[-1]['sources'][key][field]
        assert a[key].queries==b[key].queries


def test_missing_atr_does_not_make_physical_target_unknown():
    source=inputs([row('2018-01-01',valid=False,training_valid=False,atr=None,input_reason='atr_missing')])
    result,_=archive.build_archive(source,{k:['x'] for k in archive.SOURCE_KEYS},empty_journals(),fake_models(),min_train=1,train_window=2)
    assert result[0]['target_certifiable'] is True and result[0]['realized_state']==3
    assert all(not s['forecast_available'] and s['log_density_reason']=='missing_forecast' for s in result[0]['sources'].values())


def test_finite_tail_log_density_is_never_floored_to_structural_zero():
    snapshot=dict(forecast_available=True,_y=np.array([[1.,1.]]),_w=np.array([1.]),kernel_bandwidth_atr=[.25,.25])
    current=row('2018-01-01',hod=1000102.,lod=-999902.)
    value,zero,reason=archive.evaluate_truth(snapshot,current,True)
    assert np.isfinite(value) and value<-1e10 and not zero and reason is None


def test_source_alignment_fences_and_holdout_are_checked():
    data=inputs([row('2018-01-01')]);bad=copy.deepcopy(data)
    bad['027_native_compact'][0]['features']['x']=2.
    with pytest.raises(AssertionError,match='Legacy'):archive.aligned_inputs(bad)
    bad=copy.deepcopy(data);bad['027_native_compact'][0]['native_texture_assumed_available_at']+=pd.Timedelta(minutes=2)
    with pytest.raises(AssertionError,match='publication fence'):archive.aligned_inputs(bad)
    bad=inputs([row('2025-01-01')])
    with pytest.raises(AssertionError,match='Final holdout'):archive.aligned_inputs(bad)


def controls(data):
    journals={};models=fake_models()
    for key in archive.SOURCE_KEYS:
        past,current=data[key];query=archive.publication_query(current);journals[key]={}
        for wm in ['W1','W2']:
            p=models[key].forecast([past],query,wm)
            journals[key][wm]=[archive.plain({**{k:v for k,v in current.items() if k!='features'},
                **archive.forecast_record(p,[past],current,None)})]
    return journals


def test_old_forecasts_match_both_caps_and_mismatch_is_rejected():
    data=inputs([row('2018-12-31',valid=False,input_reason='missing_input'),row('2019-01-01')])
    journal=controls(data)
    result,audit=archive.build_archive(data,{k:['x'] for k in archive.SOURCE_KEYS},journal,fake_models(),min_train=1,train_window=2)
    assert len(result)==2 and audit['immutable_forecast_parity_rows']=={k:{'W1':1,'W2':1} for k in archive.SOURCE_KEYS}
    bad=copy.deepcopy(journal);bad['027_native_compact']['W2'][0]['predictive_rectangle_mass']+=.1
    with pytest.raises(AssertionError,match='parity'):
        archive.build_archive(data,{k:['x'] for k in archive.SOURCE_KEYS},bad,fake_models(),min_train=1,train_window=2)


def test_byte_immutable_json(tmp_path,monkeypatch):
    monkeypatch.setattr(archive,'ROOT',tmp_path);value={'log_density_at_truth':None,'log_density_is_zero':True}
    archive.immutable_json('test.json',value);payload=(tmp_path/'test.json').read_bytes()
    archive.immutable_json('test.json',copy.deepcopy(value));assert (tmp_path/'test.json').read_bytes()==payload
    with pytest.raises(AssertionError,match='Immutable rebuild'):archive.immutable_json('test.json',{})
