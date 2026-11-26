"""Synthetic matched controls and causal fences; Scott is stubbed, no fits."""
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path

import pytest

from src.features.close_drawdown_v53 import COLUMNS
from src.models.close_drawdown_v53 import CloseDrawdownRectangle, check_close_drawdown, NY
from src.models.smooth_rectangle_v12 import SmoothRectangle


def row(day='2020-03-10', known=True, dd=1.2, du=3.4):
    cut=datetime.fromisoformat(day).replace(tzinfo=NY)
    return {'mode':'midnight','session':day,'cutoff':cut,
        'end':cut+timedelta(hours=17),'contract':'SYNTHH0','atr':80.,'anchor':10000.,
        'features':{'legacy':2.,**dict(zip(COLUMNS,[1.,dd,du] if known else [0.,None,None]))},
        'close_drawdown_source_latest':cut if known else None,
        'close_drawdown_available_at':cut if known else None,
        'close_drawdown_grid_start':cut-timedelta(hours=6) if known else None,
        'close_drawdown_grid_end':cut-timedelta(minutes=5) if known else None,
        'close_drawdown_contract':'SYNTHH0' if known else None,
        'close_drawdown_bar_count':72 if known else None,
        'close_drawdown_grid_complete':known}


def history():
    current=row()
    return [row((current['cutoff'].date()-timedelta(days=d)).isoformat(),known=d%5!=0)
            for d in range(60,0,-1)],current


def test_flat_monotone_and_missing_controls_are_distinct_and_immutable():
    for dd,du in [(0.,0.),(0.,2.),(2.,0.),(1.2,3.4)]:
        known=row(dd=dd,du=du);check_close_drawdown(known)
    absent=row(known=False);check_close_drawdown(absent)
    for source in [known,absent]:
        before=deepcopy(source)
        for kind in ('baseline','blank','quality','values'):
            model=CloseDrawdownRectangle(['legacy',*COLUMNS],kind)
            masked=model.mask(source)
            assert model.rule=='scott'
            if kind=='baseline':
                assert model.model.columns==['legacy']
            else:
                assert model.model.columns==['legacy',*COLUMNS]
            if kind in ('baseline','blank'):
                assert [masked['features'][k] for k in COLUMNS]==[None]*3
            elif kind=='quality':
                assert masked['features'][COLUMNS[0]]==source['features'][COLUMNS[0]]
                assert [masked['features'][k] is None for k in COLUMNS]==[source['features'][k] is None for k in COLUMNS]
                assert [masked['features'][k] for k in COLUMNS[1:]]==([0.,0.] if source is known else [None,None])
            else:
                assert masked['features']==source['features']
        assert source==before


@pytest.mark.parametrize('kind',['baseline','blank','quality'])
def test_numerical_pair_poison_has_no_control_effect(kind):
    source=row();other=deepcopy(source)
    other['features'].update(dict(zip(COLUMNS[1:],[55.,66.])))
    model=CloseDrawdownRectangle(['legacy',*COLUMNS],kind)
    assert model.mask(source)['features']==model.mask(other)['features']


@pytest.mark.parametrize('patch,message',[
    ({'close_drawdown_source_latest':datetime(2020,3,11,tzinfo=NY)},'Future'),
    ({'close_drawdown_available_at':datetime(2020,3,11,tzinfo=NY)},'Future'),
    ({'close_drawdown_contract':'FOREIGNH0'},'contract mismatch'),
    ({'close_drawdown_bar_count':71},'Complete72'),
    ({'close_drawdown_grid_complete':False},'Complete72'),
    ({'close_drawdown_grid_end':datetime(2020,3,10,tzinfo=NY)},'grid provenance'),
    ({'close_drawdown_grid_start':datetime(2020,3,9,19,tzinfo=NY)},'grid provenance'),
    ({'close_drawdown_source_latest':'NaT'},'invalid'),
    ({'atr':0.},'positive'),
    ({'session':'2025-01-01'},'Final reserve'),
    ({'cutoff':datetime(2025,1,1,tzinfo=NY)},'Final reserve'),
])
def test_own_prefix_source_and_final_scope_fences(patch,message):
    with pytest.raises(ValueError,match=message):
        check_close_drawdown({**row(),**patch})


@pytest.mark.parametrize('values',[[1.,-1.,0.],[1.,float('nan'),0.],[1.,None,0.],
                                  [0.,0.,None],[0.,None,0.],[2.,None,None]])
def test_nonfinite_negative_or_unavailable_numeric_values_fail(values):
    source=row();source['features'].update(dict(zip(COLUMNS,values)))
    with pytest.raises(ValueError):check_close_drawdown(source)


def test_forecast_delegates_both_caps_after_closed_history_and_without_current_truth(monkeypatch):
    h,q=history();before=deepcopy((h,q));calls=[]
    def inherited(self,past,current,cap):
        calls.append((past,current,cap,self.model.columns,self.rule))
        return {'metadata':{'unchanged_scott':True},'sentinel':'unchanged'}
    monkeypatch.setattr(SmoothRectangle,'forecast',inherited)
    for kind in ('baseline','blank','quality','values'):
        model=CloseDrawdownRectangle(['legacy',*COLUMNS],kind)
        for cap in ('W1','W2'):
            result=model.forecast(h,{**q,'hod':object(),'lod':object(),'future_hod':object(),'future_lod':object()},cap)
            assert result['sentinel']=='unchanged' and result['metadata']['unchanged_scott']
            assert calls[-1][2]==cap and calls[-1][4]=='scott'
    assert (h,q)==before
    with pytest.raises(ValueError,match='Future training labels'):
        model.forecast([{**h[0],'end':q['cutoff']+timedelta(seconds=1)},*h[1:]],q,'W1')
    with pytest.raises(ValueError,match='Insufficient'):
        model.forecast(h[:59],q,'W1')
    bad=deepcopy(h);bad[0]['close_drawdown_available_at']=bad[0]['cutoff']+timedelta(minutes=1)
    with pytest.raises(ValueError,match='Future'):
        model.forecast(bad,q,'W1')


def test_future_source_fence_precedes_numerical_inspection():
    source=row();source['features'][COLUMNS[1]]=object()
    source['close_drawdown_available_at']=source['cutoff']+timedelta(seconds=1)
    with pytest.raises(ValueError,match='Future'):
        check_close_drawdown(source)


def test_implementation_config_keeps_matched_fixed_plan_without_stale_freezes():
    cfg=json.loads((Path(__file__).resolve().parents[1]/'configs/midnight_close_drawdown_v53.json').read_text())
    assert cfg['experiment_id']=='EXP-20261126-060' and cfg['implementation_only'] is True
    assert cfg['feature_columns']==list(COLUMNS)
    assert cfg['train_window']==504 and cfg['min_train']==60
    assert cfg['width_models']==['W1','W2'] and cfg['expected_all_eligible_sessions']==1551
    assert len(cfg['model_factories'])==4 and cfg['promote_to_production'] is False
    assert not any('sha256' in k or 'freeze' in k for k in cfg)
