"""Last actually closed session's realized-variance allocation, never backfilled."""
import copy
import numpy as np
import pandas as pd
from src.data.cme_calendar import expected_grid
from src.features.market_math import log_increments

COLUMNS=['prior_phase_available','prior_phase_00_0930_share','prior_phase_0930_1600_share',
    'prior_phase_1600_end_share']
PHASE_NAMES=['18_00','00_0930','0930_1600','1600_end']


def missing_features():return dict(zip(COLUMNS,[0.,None,None,None]))


def phase_ids(timestamps):
    local=pd.DatetimeIndex(timestamps).tz_convert('America/New_York')
    minutes=np.asarray(local.hour*60+local.minute)
    return np.where(minutes>=18*60,0,np.where(minutes<9*60+30,1,np.where(minutes<16*60,2,3)))


def make_phase_profile(bars,calendar_row,prior_globex_snapshot):
    """Build one outcome-known profile; caller gates its use by calendar end.

    Original v8 daily admission is mandatory. Calendar filtering and the exact
    v8 increment function are reused; no current ATR or cross-contract return.
    """
    c=dict(calendar_row);sid=c['session'];end=pd.Timestamp(c['end'])
    assert c['is_open'] and sid<'2025-01-01' and end.tzinfo is not None
    snapshot=prior_globex_snapshot
    contract=None if snapshot is None else snapshot.get('contract')
    grid=expected_grid(c)
    d=bars[bars.contract==contract].copy() if contract is not None else bars.iloc[:0].copy()
    if len(d):
        assert d.timestamp.dt.tz is not None and d.available_at.dt.tz is not None
        assert d.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z'),'Final reserve is closed'
    # Post-close observations cannot change availability at the declared close.
    d=d[(d.timestamp>=pd.Timestamp(c['start']))&(d.available_at<=end)]
    in_grid=d[d.timestamp.isin(grid)].sort_values('timestamp',kind='stable')
    ignored_pause=pd.Series(False,index=d.index)
    segments=sorted(c['segments'],key=lambda pair:pair[0])
    for (_,left_end),(right_start,_) in zip(segments,segments[1:]):
        ignored_pause|=(d.timestamp>=left_end)&(d.timestamp<right_start)
    unexpected=(~d.timestamp.isin(grid))&~ignored_pause
    latest=in_grid.available_at.max() if len(in_grid) else None
    if latest is not None and latest>end:raise ValueError('Prior source availability exceeds session end')
    record=dict(session=sid,contract=contract,end=end,source_latest=latest,
        expected_bars=len(grid),observed_bars=len(in_grid),outside_bars=int(unexpected.sum()),
        ignored_pause_bars=int(ignored_pause.sum()),
        calendar_verified=bool(c['verified']),available=False,reason=None,features=missing_features(),
        phase_bar_counts=[0,0,0,0])
    if snapshot is None:record['reason']='prior_snapshot_missing';return record
    assert snapshot['mode']=='globex_open' and snapshot['session']==sid
    assert pd.Timestamp(snapshot['end'])==end
    if contract is None:record['reason']='prior_contract_missing';return record
    if not snapshot['training_valid']:record['reason']='prior_training_invalid';return record
    if d.timestamp.duplicated().any():record['reason']='prior_duplicate_source_bars';return record
    if unexpected.any():record['reason']='prior_unexpected_source_bars';return record
    if len(in_grid)!=len(grid) or not pd.DatetimeIndex(in_grid.timestamp).equals(grid):
        record['reason']='prior_grid_incomplete';return record
    if not (in_grid.available_at==in_grid.timestamp+pd.Timedelta(minutes=5)).all():
        record['reason']='prior_bar_availability_invalid';return record
    prices=in_grid[['open','close']].to_numpy(dtype=float)
    if not np.isfinite(prices).all() or (prices<=0).any():
        record['reason']='prior_increment_prices_invalid';return record
    increments=log_increments(in_grid)
    if not np.isfinite(increments).all():record['reason']='prior_increments_nonfinite';return record
    squared=increments*increments;total=float(np.sum(squared))
    if not np.isfinite(total) or total<=0:record['reason']='prior_total_rv_nonpositive';return record
    ids=phase_ids(in_grid.timestamp)
    shares=np.array([float(np.sum(squared[ids==k])/total) for k in range(4)])
    assert np.isfinite(shares).all() and (shares>=0).all() and (shares<=1+1e-12).all()
    assert abs(float(shares.sum())-1)<1e-12
    record.update(available=True,reason=None,features=dict(zip(COLUMNS,[1.,*shares[1:].tolist()])),
        phase_bar_counts=np.bincount(ids,minlength=4).tolist())
    return record


def features_at(current,calendar_records,profiles):
    """Select latest CLOSED open calendar date before any quality inspection."""
    cutoff=pd.Timestamp(current['cutoff'])
    if current['session']>='2025-01-01':raise ValueError('Final reserve is closed')
    closed=[c for c in calendar_records if c['is_open'] and pd.Timestamp(c['end'])<=cutoff]
    c=max(closed,key=lambda r:pd.Timestamp(r['end'])) if closed else None
    f=missing_features()
    meta=dict(prior_phase_source_session=None,prior_phase_source_contract=None,prior_phase_source_end=None,
        prior_phase_source_latest=None,prior_phase_available_at=None,prior_phase_reason='no_closed_prior_session',
        prior_phase_expected_bars=None,prior_phase_observed_bars=None,prior_phase_outside_bars=None,
        prior_phase_ignored_pause_bars=None,
        prior_phase_calendar_verified=None)
    if c is None:return f,meta
    sid=c['session'];end=pd.Timestamp(c['end'])
    meta.update(prior_phase_source_session=sid,prior_phase_source_end=end,prior_phase_available_at=end,
        prior_phase_expected_bars=len(expected_grid(c)),prior_phase_calendar_verified=bool(c['verified']))
    profile=profiles.get(sid)
    if profile is None:meta['prior_phase_reason']='prior_profile_missing';return f,meta
    assert profile['session']==sid and pd.Timestamp(profile['end'])==end<=cutoff
    latest=profile.get('source_latest')
    assert latest is None or pd.Timestamp(latest)<=end
    meta.update(prior_phase_source_contract=profile['contract'],prior_phase_source_latest=latest,
        prior_phase_expected_bars=profile['expected_bars'],prior_phase_observed_bars=profile['observed_bars'],
        prior_phase_outside_bars=profile['outside_bars'],prior_phase_reason=profile['reason'])
    meta['prior_phase_ignored_pause_bars']=profile['ignored_pause_bars']
    if current.get('contract') is None:meta['prior_phase_reason']='current_contract_missing';return f,meta
    if profile['contract']!=current['contract']:
        meta['prior_phase_reason']='prior_contract_mismatch';return f,meta
    if not profile['available']:return f,meta
    assert profile['reason'] is None
    return dict(profile['features']),meta


def augment_rows(rows,calendar_records,profiles):
    output=[];counts={}
    for original in rows:
        assert original['session']<'2025-01-01','Final reserve is closed'
        assert not set(original['features'])&set(COLUMNS),'Immutable source already augmented'
        f,meta=features_at(original,calendar_records,profiles)
        assert not set(original)&set(meta),'New metadata collides with source'
        result=copy.deepcopy(original);result['features'].update(f);result.update(meta)
        # Every pre-existing field/value is preserved, including truth quality.
        for field,value in original.items():
            if field=='features':assert all(result[field][k]==v for k,v in value.items())
            else:assert result[field]==value
        output.append(result)
        mode=counts.setdefault(original['mode'],dict(rows=0,available=0,missing=0,reasons={}))
        mode['rows']+=1;mode['available']+=int(f[COLUMNS[0]]==1.);mode['missing']+=int(f[COLUMNS[0]]==0.)
        if meta['prior_phase_reason']:
            why=meta['prior_phase_reason'];mode['reasons'][why]=mode['reasons'].get(why,0)+1
    return output,counts
