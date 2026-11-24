import json
import numpy as np
import pandas as pd
import pytest
from src.features.volatility import atr, true_range
from src.prediction.zones import zone, width
from src.prediction.store import save_once
from src.data.pipeline import session_bounds, load_bars, load_schedule
from src.evaluation.metrics import evaluate, block_ci
from src.models.baselines import maximum_mass
from src.backtesting.walk_forward import build_examples, walk_forward
from src.data.pipeline import assign_sessions
from src.cli import json_safe


def test_wilder_seed_and_recursion():
    d = pd.DataFrame(dict(high=[12, 15, 14, 18], low=[8, 10, 11, 12], close=[10, 14, 12, 17]))
    assert true_range(d).tolist() == [4, 5, 3, 6]
    assert atr(d, 3).iloc[2] == 4
    assert atr(d, 3).iloc[3] == pytest.approx(14/3)
    assert atr(d, 3, 'sma').iloc[3] == pytest.approx(14/3)


@pytest.mark.parametrize('day,hour', [('2026-03-06',23),('2026-03-09',22),('2026-11-02',23)])
def test_globex_dst(day, hour):
    start, end = session_bounds(day)
    assert start.hour == hour
    assert end - start == pd.Timedelta(hours=23)
    assert start.tz_convert('America/New_York').hour == 18


def test_roll_gap_rejected():
    d = pd.DataFrame(dict(high=[12, 110],low=[8, 100],close=[10, 105],contract=['NQH6','NQM6']))
    with pytest.raises(ValueError, match='contract'):
        atr(d)


@pytest.mark.parametrize('cap', [0, .1, .25, 49.999999, 50, 50.13, 75.99])
def test_tick_and_total_cap(cap):
    for center in [100.124, 27000.125, 32101.999]:
        lo, hi = zone(center, cap)
        assert lo * 4 == round(lo * 4)
        assert hi * 4 == round(hi * 4)
        assert 0 <= hi - lo <= cap


def test_w4_alias_and_real_reference():
    assert width('W3', 24000, 420, 350) == width('W4',24000,420,350)
    with pytest.raises(ValueError):
        width('W3',27000,400,None)


def test_missing_forecast_counts_as_failure():
    rows=[dict(hod=110,lod=90,hod_zone=(109,111),lod_zone=(89,91)),
          dict(hod=110,lod=90,hod_zone=None,lod_zone=None),
          dict(hod=110,lod=90,hod_zone=(109,111),lod_zone=(91,93))]
    m=evaluate(rows)
    assert m['joint_accuracy'] == 1/3
    assert m['hod_accuracy'] == 2/3
    assert m['missing_predictions'] == 1
    assert m['partially_successful'] == 1


def test_forecast_immutable(tmp_path):
    p=tmp_path/'forecast.json'
    save_once(p, {'zone':[1,2]})
    with pytest.raises(FileExistsError):
        save_once(p, {'zone':[1,3]})
    assert json.loads(p.read_text())['zone']==[1,2]


def test_mass_interval():
    lo, hi=maximum_mass([100,100.25,100.5,101,200],.5)
    assert (lo,hi)==(100,100.5)


def test_no_current_session_atr_or_unclosed_bar():
    dates=pd.bdate_range('2026-01-05',periods=21)
    rows=[]; bars=[]
    for date in dates:
        sid=str(date.date()); start,end=session_bounds(sid)
        rows.append(dict(session=sid,start=start,end=end,open=100,high=105,low=95,close=100,contract='NQH6',complete=True))
        bars.extend([dict(session=sid,timestamp=start,available_at=start+pd.Timedelta(minutes=5),high=105,low=95,close=100,contract='NQH6'),
                     dict(session=sid,timestamp=end-pd.Timedelta(minutes=5),available_at=end,high=105,low=95,close=100,contract='NQH6')])
    daily=pd.DataFrame(rows); b=pd.DataFrame(bars)
    a=build_examples(daily,b,'globex_open')
    daily.loc[20,['high','low']]=[99999,1]
    b.loc[b.session==rows[-1]['session'],'close']=88888
    changed=build_examples(daily,b,'globex_open')
    assert a[-1]['atr']==changed[-1]['atr']==10
    assert a[-1]['anchor']==changed[-1]['anchor']==100


def test_bootstrap_deterministic():
    x=[0,1]*30
    assert block_ci(x,repetitions=50)==block_ci(x,repetitions=50)
    assert block_ci([1,0]) is None


def test_naive_input_rejected(tmp_path):
    p=tmp_path/'bars.csv'
    pd.DataFrame([dict(timestamp='2026-01-01 12:00',open=1,high=1,low=1,close=1,volume=1,contract='NQH6')]).to_csv(p,index=False)
    with pytest.raises(ValueError,match='timezone'):
        load_bars(p)


def test_unverified_calendar_rejected(tmp_path):
    p=tmp_path/'cal.csv'
    pd.DataFrame([dict(session='2026-01-01',start='2026-01-01T00:00:00Z',end='2026-01-01T01:00:00Z',source_url='test',verified=False)]).to_csv(p,index=False)
    with pytest.raises(ValueError,match='Unverified'):
        load_schedule(p)


def test_delayed_bar_stays_in_target_session(tmp_path):
    p=tmp_path/'bars.csv'
    pd.DataFrame([dict(timestamp='2026-11-23T21:55:00Z',received_at='2026-11-23T22:02:00Z',open=100,high=102,low=99,close=101,volume=2,contract='NQZ6')]).to_csv(p,index=False)
    bars=load_bars(p,5)
    schedule=pd.DataFrame([dict(session='2026-11-23',start=pd.Timestamp('2026-11-22T23:00:00Z'),end=pd.Timestamp('2026-11-23T22:00:00Z'))])
    assert assign_sessions(bars,schedule).session.iloc[0]=='2026-11-23'
    assert bars.available_at.iloc[0] > schedule.end.iloc[0]


def test_missing_values_serialize_without_fake_numbers():
    cleaned=json_safe({'atr':float('nan'),'time':pd.Timestamp('2026-11-23T22:00:00Z'),'x':(1,2)})
    assert cleaned['atr'] is None
    assert json.loads(json.dumps(cleaned,allow_nan=False))['x']==[1,2]
