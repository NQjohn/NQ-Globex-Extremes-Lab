import copy
import numpy as np
import pandas as pd
import pytest
import scripts.build_prior_phase_v42 as builder
from src.data.cme_calendar import expected_grid
from src.features.prior_phase_v42 import COLUMNS,make_phase_profile,features_at,augment_rows


def calendar(day,pause=False,close='17:00',verified=True):
    sid=pd.Timestamp(day)
    start=(sid-pd.Timedelta(days=1)+pd.Timedelta(hours=18)).tz_localize('America/New_York').tz_convert('UTC')
    end=pd.Timestamp(day+' '+close,tz='America/New_York').tz_convert('UTC')
    segments=[(start,end)]
    if pause:
        segments=[(start,pd.Timestamp(day+' 16:15',tz='America/New_York').tz_convert('UTC')),
            (pd.Timestamp(day+' 16:30',tz='America/New_York').tz_convert('UTC'),end)]
    return dict(session=day,start=start,end=end,segments=segments,is_open=True,verified=verified)


def snapshot(c,**changes):
    return {**dict(session=c['session'],mode='globex_open',contract='NQ_A',end=c['end'],cutoff=c['start'],
        valid=True,training_valid=True,features={'old':3.},hod=110.,lod=90.,observed=None,atr=10.),**changes}


def bars(c):
    grid=expected_grid(c);rows=[];last_time=None;previous=100.
    for t in grid:
        local=t.tz_convert('America/New_York');minute=local.hour*60+local.minute
        phase=0 if minute>=1080 else 1 if minute<570 else 2 if minute<960 else 3
        increment=.001*(phase+1)
        # A large gap price jump must never enter a close-to-close return.
        opening=previous if last_time is not None and t-last_time==pd.Timedelta(minutes=5) else 10000.+len(rows)
        close=opening*np.exp(increment)
        rows.append(dict(timestamp=t,available_at=t+pd.Timedelta(minutes=5),contract='NQ_A',
            open=opening,close=close,high=max(opening,close),low=min(opening,close),volume=1.))
        previous=close;last_time=t
    return pd.DataFrame(rows)


@pytest.mark.parametrize('day',['2022-03-14','2022-11-07'])
def test_exact_phase_shares_and_dst_use_ny_bar_start(day):
    c=calendar(day);profile=make_phase_profile(bars(c),c,snapshot(c))
    counts=np.array([72,114,78,12]);rv=counts*np.array([1.,4.,9.,16.])
    assert profile['available'] and profile['phase_bar_counts']==counts.tolist()
    assert np.allclose([profile['features'][k] for k in COLUMNS[1:]],(rv/rv.sum())[1:],rtol=0,atol=1e-12)
    assert profile['source_latest']==c['end'] and profile['features'][COLUMNS[0]]==1.


def test_pause_exclusion_and_gap_return_do_not_create_variance():
    c=calendar('2020-01-06',pause=True);d=bars(c)
    # An actual print inside the documented pause is intentionally not a sample.
    paused=d.iloc[[0]].copy();paused['timestamp']=c['segments'][0][1]
    paused['available_at']=paused.timestamp+pd.Timedelta(minutes=5);paused['open']=1.;paused['close']=1e9
    profile=make_phase_profile(pd.concat([d,paused],ignore_index=True),c,snapshot(c))
    counts=np.array([72,114,78,9]);rv=counts*np.array([1.,4.,9.,16.])
    assert profile['available'] and profile['ignored_pause_bars']==1 and profile['outside_bars']==0
    assert profile['phase_bar_counts']==counts.tolist()
    assert np.allclose([profile['features'][k] for k in COLUMNS[1:]],(rv/rv.sum())[1:],rtol=0,atol=1e-12)


def test_early_close_truncates_clock_bins_without_inventing_tail():
    c=calendar('2024-11-28',close='13:00',verified=False)
    p=make_phase_profile(bars(c),c,snapshot(c))
    assert p['available'] and not p['calendar_verified']
    assert p['phase_bar_counts']==[72,114,42,0]
    assert p['features']['prior_phase_1600_end_share']==0.


def test_latest_invalid_session_is_not_replaced_by_an_older_good_one():
    first=calendar('2022-01-07');latest=calendar('2022-01-10');current=calendar('2022-01-11')
    good=make_phase_profile(bars(first),first,snapshot(first))
    bad=make_phase_profile(bars(latest),latest,snapshot(latest,training_valid=False))
    f,meta=features_at(snapshot(current,cutoff=current['start']),[first,latest,current],
        {first['session']:good,latest['session']:bad})
    assert f==dict(zip(COLUMNS,[0.,None,None,None]))
    assert meta['prior_phase_source_session']==latest['session'] and meta['prior_phase_reason']=='prior_training_invalid'
    assert meta['prior_phase_source_latest']==latest['end']


def test_roll_mismatch_does_not_search_for_an_older_matching_contract():
    first=calendar('2022-01-07');latest=calendar('2022-01-10');current=calendar('2022-01-11')
    old=make_phase_profile(bars(first),first,snapshot(first));old['contract']='NQ_B'
    recent=make_phase_profile(bars(latest),latest,snapshot(latest))
    f,meta=features_at(snapshot(current,contract='NQ_B'),[first,latest,current],
        {first['session']:old,latest['session']:recent})
    assert f[COLUMNS[0]]==0. and meta['prior_phase_source_session']==latest['session']
    assert meta['prior_phase_reason']=='prior_contract_mismatch'


def test_current_future_profile_and_current_truth_do_not_affect_features():
    prior=calendar('2022-01-03');current=calendar('2022-01-04')
    p=make_phase_profile(bars(prior),prior,snapshot(prior))
    class Protected(dict):
        def get(self,key,*args):
            assert key!=current['session'],'Unclosed current profile was read'
            return super().get(key,*args)
    profiles=Protected({prior['session']:p})
    clean=snapshot(current,cutoff=current['start']);poison={**clean,'hod':-1e30,'lod':1e30,'atr':None,'valid':False}
    a,am=features_at(clean,[prior,current],profiles);b,bm=features_at(poison,[prior,current],profiles)
    assert a==b and am==bm and a[COLUMNS[0]]==1.


def test_post_end_poison_is_excluded_before_quality_or_rv():
    c=calendar('2024-11-28',close='13:00');d=bars(c)
    baseline=make_phase_profile(d,c,snapshot(c))
    future=d.iloc[[-1]].copy();future['timestamp']=c['end']
    future['available_at']=c['end']+pd.Timedelta(minutes=5);future['open']=1.;future['close']=1e50
    duplicate_late=d.iloc[[-1]].copy();duplicate_late['available_at']=c['end']+pd.Timedelta(hours=1)
    p=make_phase_profile(pd.concat([d,future,duplicate_late],ignore_index=True),c,snapshot(c))
    assert p==baseline


@pytest.mark.parametrize('failure',['missing','duplicate','extra','availability','zero_rv'])
def test_source_coverage_and_positive_rv_are_mandatory(failure):
    c=calendar('2022-01-03');d=bars(c)
    reason={'missing':'prior_grid_incomplete','duplicate':'prior_duplicate_source_bars',
        'extra':'prior_unexpected_source_bars','availability':'prior_bar_availability_invalid',
        'zero_rv':'prior_total_rv_nonpositive'}[failure]
    if failure=='missing':d=d.iloc[1:]
    elif failure=='duplicate':d=pd.concat([d,d.iloc[[0]]],ignore_index=True)
    elif failure=='extra':
        extra=d.iloc[[0]].copy();extra['timestamp']+=pd.Timedelta(minutes=1);extra['available_at']+=pd.Timedelta(minutes=1)
        d=pd.concat([d,extra],ignore_index=True)
    elif failure=='availability':d.loc[d.index[0],'available_at']+=pd.Timedelta(minutes=1)
    else:d['open']=d['close']=100.
    p=make_phase_profile(d,c,snapshot(c))
    assert not p['available'] and p['reason']==reason and p['features']==dict(zip(COLUMNS,[0.,None,None,None]))


def test_augmentation_preserves_all_legacy_rows_values_and_quality():
    first=calendar('2022-01-03');second=calendar('2022-01-04')
    rows=[]
    for c in [first,second]:
        for mode in ['globex_open','midnight']:
            e=snapshot(c,mode=mode,cutoff=c['start'] if mode=='globex_open' else pd.Timestamp(c['session'],tz='America/New_York').tz_convert('UTC'))
            if c is second:e.update(hod=None,lod=None,training_valid=False)
            rows.append(e)
    old=copy.deepcopy(rows);d=pd.concat([bars(first),bars(second)],ignore_index=True)
    out,audit=builder.reconstruct(rows,d,[first,second])
    assert rows==old and len(out)==len(rows)==4
    for before,after in zip(rows,out):
        for k,v in before.items():assert after[k]==v if k!='features' else all(after[k][name]==value for name,value in v.items())
    assert out[-1]['hod'] is None and not out[-1]['training_valid']
    assert out[-1]['features'][COLUMNS[0]]==1.
    assert audit['legacy_rows_and_values_preserved'] and audit['latest_closed_selection_without_backfill']


def test_immutable_writes_and_final_fence(tmp_path,monkeypatch):
    monkeypatch.setattr(builder,'ROOT',tmp_path);value={'profile':dict(zip(COLUMNS,[0.,None,None,None]))}
    builder.immutable_json('fixture.json',value);raw=(tmp_path/'fixture.json').read_bytes()
    builder.immutable_json('fixture.json',copy.deepcopy(value));assert (tmp_path/'fixture.json').read_bytes()==raw
    with pytest.raises(AssertionError,match='Immutable rebuild'):builder.immutable_json('fixture.json',{})
    c=calendar('2025-01-01')
    with pytest.raises(ValueError,match='Final reserve'):features_at(snapshot(c),[],{})
