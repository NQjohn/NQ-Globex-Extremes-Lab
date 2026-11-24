import pandas as pd
import pytest
from src.data.cme_calendar import build_calendar,expected_grid,local_time
from src.data.rollovers import choose_contract,same_contract_tr,WilderState
from src.data.audited_dataset import prepare_snapshots
from src.evaluation.metrics import evaluate


def test_pause_removed_on_effective_trade_date():
    cal=build_calendar('2021-06-25','2021-06-28').set_index('session')
    assert cal.loc['2021-06-25','expected_bars']==273
    assert cal.loc['2021-06-28','expected_bars']==276
    assert local_time('2021-06-25','16:15') not in expected_grid(cal.loc['2021-06-25'])
    assert local_time('2021-06-28','16:15') in expected_grid(cal.loc['2021-06-28'])


def test_holidays_and_dst_are_not_weekday_heuristics():
    cal=build_calendar('2024-01-01','2024-12-31').set_index('session')
    assert not cal.loc['2024-01-01','is_open']
    assert not cal.loc['2024-03-29','is_open']
    assert cal.loc['2024-11-29','expected_bars']==231
    assert cal.loc['2024-11-29','end'].tz_convert('America/New_York').hour==13
    assert cal.loc['2024-11-29','end'].tz_convert('America/New_York').minute==15
    assert cal.loc['2024-03-08','start'].hour==23
    assert cal.loc['2024-03-11','start'].hour==22
    assert cal.loc['2024-11-04','start'].hour==23


def test_good_friday_nfp_exception_kept():
    cal=build_calendar('2021-04-02','2021-04-02').iloc[0]
    assert cal.expected_bars==183
    assert cal.end==local_time('2021-04-02','09:15')


def test_observed_independence_day_is_not_the_eve():
    holiday=build_calendar('2020-07-03','2020-07-03').iloc[0]
    assert holiday.end==local_time('2020-07-03','13:00')
    assert holiday.expected_bars==228
    eve=build_calendar('2019-07-03','2019-07-03').iloc[0]
    assert eve.end==local_time('2019-07-03','13:15')


def test_calendar_refuses_holdout():
    with pytest.raises(ValueError,match='holdout'):
        build_calendar('2024-12-01','2025-01-01')


def test_roll_uses_prior_volume_and_never_reverts():
    prior=pd.DataFrame({'contract':['NQH4','NQM4'],'volume':[1000,2000]})
    assert choose_contract(prior,'2024-03-11','NQH4')=='NQM4'
    later=pd.DataFrame({'contract':['NQH4','NQM4'],'volume':[9000,1000]})
    assert choose_contract(later,'2024-03-12','NQM4')=='NQM4'


def test_same_contract_tr_removes_artificial_gap_without_reset():
    corrected=same_contract_tr(2010,1990,2000)
    naive=same_contract_tr(2010,1990,1900)
    assert corrected==20 and naive==110
    state=WilderState(3)
    for _ in range(3): state.update(20)
    assert state.update(corrected)==20
    state.update(float('nan'))
    assert state.value is None


def fixture_data():
    cal=build_calendar('2024-01-02','2024-03-05')
    rows=[]
    for day in cal.to_dict('records'):
        if not day['is_open']: continue
        for t in expected_grid(day):
            rows.append(dict(timestamp=t,available_at=t+pd.Timedelta(minutes=5),contract='NQH4',
                open=100.,high=101.,low=99.,close=100.,volume=10))
    return pd.DataFrame(rows),cal


def test_post_midnight_missing_data_cannot_cancel_existing_forecast_features():
    data,cal=fixture_data()
    normal,_,_=prepare_snapshots(data,cal)
    cut=local_time('2024-03-05','00:00')
    altered=data[data.timestamp<=cut].copy()
    changed,ledger,_=prepare_snapshots(altered,cal)
    before=normal['midnight'][-1]; after=changed['midnight'][-1]
    for key in ['valid','anchor','atr','observed','contract']:
        assert before[key]==after[key]
    assert after['valid']
    assert after['hod'] is None and not after['training_valid']
    assert not ledger.iloc[-1].target_complete


def test_forecast_count_separate_from_unknown_target():
    result=evaluate([dict(hod=None,lod=None,hod_zone=(100,101),lod_zone=(98,99),anchor=100,atr=2)])
    assert result['valid_predictions']==1
    assert result['missing_predictions']==0
    assert result['unscorable_targets']==1
    assert result['joint_accuracy']==0


def test_extra_bar_invariance_is_not_permission_to_ignore_new_extrema():
    data,cal=fixture_data()
    t=local_time('2024-03-05','17:00')
    extra=dict(timestamp=t,available_at=t+pd.Timedelta(minutes=5),contract='NQH4',
               open=100.,high=101.,low=99.,close=100.,volume=1)
    altered=pd.concat([data,pd.DataFrame([extra])],ignore_index=True)
    _,strict,_=prepare_snapshots(altered,cal)
    _,robust,_=prepare_snapshots(altered,cal,quality_policy='extrema_invariant_v3')
    assert not strict.iloc[-1].target_complete
    assert robust.iloc[-1].target_complete
    altered.loc[altered.timestamp==t,'high']=102.
    _,changed,_=prepare_snapshots(altered,cal,quality_policy='extrema_invariant_v3')
    assert not changed.iloc[-1].target_complete


def test_bounded_missing_tr_is_explicit_stale_proxy_and_expires():
    state=WilderState(3,max_missing=3)
    for tr in [10,10,10]: state.update(tr)
    for age in [1,2,3]:
        state.update(float('nan'))
        assert state.value==10 and state.missing_age==age
    state.update(float('nan'))
    assert state.value is None
    for tr in [20,20,20]: state.update(tr)
    assert state.value==20 and state.missing_age==0


def test_vendor_embargo_does_not_erase_current_forecast_features():
    data,cal=fixture_data()
    # Same fixture prices relocated to a known degraded date and its warmup.
    cal=build_calendar('2020-01-02','2020-02-28')
    rows=[]
    for day in cal.to_dict('records'):
        if day['is_open']:
            for t in expected_grid(day):
                rows.append(dict(timestamp=t,available_at=t+pd.Timedelta(minutes=5),contract='NQH0',
                                 open=100.,high=101.,low=99.,close=100.,volume=10))
    ex,ledger,_=prepare_snapshots(pd.DataFrame(rows),cal,quality_policy='extrema_invariant_v3')
    by=ledger.set_index('session')
    assert by.loc['2020-02-27','vendor_degraded_date_embargo']
    assert not by.loc['2020-02-27','target_complete']
    assert next(r for r in ex['globex_open'] if r['session']=='2020-02-27')['valid']


def test_bounded_proxy_still_causal_after_future_corruption():
    data,cal=fixture_data()
    cutoff=local_time('2024-03-05','00:00')
    before,_,_=prepare_snapshots(data,cal,quality_policy='extrema_invariant_v3',max_missing_tr=14)
    after,_,_=prepare_snapshots(data[data.timestamp<=cutoff],cal,quality_policy='extrema_invariant_v3',max_missing_tr=14)
    for key in ['anchor','atr','valid','observed','volatility_missing_age']:
        assert before['midnight'][-1][key]==after['midnight'][-1][key]


def test_parquet_straddling_group_is_never_admitted(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from scripts.rebuild_databento_preholdout import select_preholdout_groups
    path=tmp_path/'boundary.parquet'
    schema=pa.schema([('ts_event',pa.timestamp('ns',tz='UTC'))])
    with pq.ParquetWriter(path,schema) as writer:
        for dates in [['2024-12-29T00:00:00Z'],['2024-12-30T00:00:00Z','2025-01-01T00:00:00Z'],['2025-01-02T00:00:00Z']]:
            writer.write_table(pa.Table.from_pandas(pd.DataFrame({'ts_event':pd.to_datetime(dates).astype('datetime64[ns, UTC]')}),schema=schema))
    raw=pq.ParquetFile(path)
    allowed,quarantined=select_preholdout_groups(raw)
    assert allowed==[0] and quarantined==[1]
    assert raw.read_row_groups(allowed).column('ts_event').to_pylist()[0].year==2024
