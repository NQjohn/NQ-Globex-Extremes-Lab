import copy
import numpy as np
import pandas as pd
import pytest
from src.models.forecast_residual_v23 import ForecastResidualCalibration
from src.prediction.zones import width


def fixture():
    rng=np.random.default_rng(71);journals={wm:[] for wm in ['W1','W2']};contexts={};queries=[]
    for i,day in enumerate(pd.bdate_range('2019-01-02',periods=210)):
        sid=day.strftime('%Y-%m-%d');cut=pd.Timestamp(sid,tz='America/New_York')
        features=dict(log_atr_price=np.log(.01),observed_high=.2,observed_low=-.2,
            path_range=.4,path_position=.5,path_rv=float(rng.uniform(.1,.5)),return_360=float(rng.normal()),log_vxn=np.log(20))
        contexts[sid]=features
        q=dict(mode='midnight',session=sid,cutoff=cut,contract='NQH9',anchor=10000.,atr=100.,
            observed=[10020.,9980.],features=features,feature_source_latest=cut)
        queries.append(q)
        high=10020+np.floor(rng.exponential(35)*4)/4;low=9980-np.floor(rng.exponential(35)*4)/4
        for wm in journals:
            cap=width(wm,q['anchor']);span=np.floor(cap*4)/4
            journals[wm].append(dict(q,end=cut+pd.Timedelta(hours=17),hod=high,lod=low,
                hod_zone=[10030.,10030.+span],lod_zone=[9970.-span,9970.],width_cap=cap,
                state_probabilities=[.1,.2,.2,.5],predictive_rectangle_mass=.2,
                training_latest_end=cut-pd.Timedelta(hours=7),model_fit_cutoff=cut))
    return journals,contexts,queries


@pytest.mark.parametrize('kind',['uniform','conditional'])
def test_poison_current_future_and_causal_fit(kind):
    journals,contexts,queries=fixture();q=queries[200]
    poisoned=copy.deepcopy(journals)
    for rows in poisoned.values():
        for r in rows[200:]:r.update(hod=1e30,lod=-1e30,training_valid=False,true_extension_state=99)
    a=ForecastResidualCalibration(kind,journals=journals,contexts=contexts)
    b=ForecastResidualCalibration(kind,journals=poisoned,contexts=contexts)
    for wm in journals:
        p=a.forecast([],q,wm);other=b.forecast([],{**q,'hod':-1e20,'lod':1e20},wm)
        assert p['hod_zone']==other['hod_zone'] and p['lod_zone']==other['lod_zone']
        m=p['metadata'];assert m['residual_calibration_samples']==200
        assert m['residual_calibration_latest_end']<=m['residual_fit_cutoff']<=q['cutoff']
        assert m['training_latest_end']<=m['model_fit_cutoff']<=q['cutoff']
        assert m['residual_calibration_mode']==('forest' if kind=='conditional' else 'uniform')
        assert sum(p['state_probabilities'])==pytest.approx(1)
        assert 0<=p['predictive_rectangle_mass']<=1+1e-12
        assert p['hod_zone'][0]>=q['observed'][0] and p['lod_zone'][1]<=q['observed'][1]
        for lo,hi in [p['hod_zone'],p['lod_zone']]:
            assert hi-lo<=width(wm,q['anchor']) and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Unclosed'):a.sources['W1'][q['session']].closed_truth(q['cutoff'])
    with pytest.raises(ValueError,match='Backward'):a.forecast([],queries[199],'W1')
    with pytest.raises(ValueError,match='Future'):a.forecast([{'end':q['cutoff']+pd.Timedelta(days=1)}],q,'W1')


def test_warmup_copies_only_original_immutable_zones():
    journals,contexts,queries=fixture();q=queries[30]
    model=ForecastResidualCalibration('uniform',journals=journals,contexts=contexts)
    for wm in journals:
        p=model.forecast([],q,wm)
        assert list(p['hod_zone'])==journals[wm][30]['hod_zone'] and list(p['lod_zone'])==journals[wm][30]['lod_zone']
        assert p['metadata']['fallback'] and p['metadata']['residual_calibration_samples']==0


def test_closed_truth_changes_calibration_but_snapshot_mismatch_rejected():
    journals,contexts,queries=fixture();q=queries[200];changed=copy.deepcopy(journals)
    for r in changed['W1'][:200]:r['hod']+=1000;r['lod']-=1000
    a=ForecastResidualCalibration('uniform',journals=journals,contexts=contexts)
    b=ForecastResidualCalibration('uniform',journals=changed,contexts=contexts)
    assert a.forecast([],q,'W1')['hod_zone']!=b.forecast([],q,'W1')['hod_zone']
    fresh=ForecastResidualCalibration('uniform',journals=journals,contexts=contexts)
    with pytest.raises(ValueError,match='snapshot'):fresh.forecast([],{**q,'anchor':10001},'W1')
    with pytest.raises(ValueError,match='reserve'):fresh.forecast([],{**q,'session':'2025-01-01'},'W1')
