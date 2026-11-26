"""Signed observed intersession price gap; never an official settlement gap."""
import copy
import numpy as np
import pandas as pd
from src.data.cme_calendar import expected_grid

COLUMNS=['intersession_gap_available','intersession_gap_closed_hours','intersession_gap_signed_atr']


def gap_features(current,calendar_records,bars,daily):
    cut=pd.Timestamp(current['cutoff']);sid=current['session']
    if sid>='2025-01-01':raise ValueError('Final reserve is closed')
    f=dict(zip(COLUMNS,[0.,None,None]))
    meta=dict(intersession_gap_prior_session=None,intersession_gap_prior_contract=None,
        intersession_gap_prior_end=None,intersession_gap_current_start=None,
        intersession_gap_source_latest=None,intersession_gap_available_at=None,
        intersession_gap_calendar_verified=None,intersession_gap_reason='calendar_missing')
    now=next((c for c in calendar_records if c['session']==sid and c['is_open']),None)
    if now is None:return f,meta
    start=pd.Timestamp(now['start']);meta['intersession_gap_current_start']=start
    # Select actual previous calendar session before inspecting its price quality.
    closed=[c for c in calendar_records if c['is_open'] and pd.Timestamp(c['end'])<=start]
    prior=max(closed,key=lambda c:pd.Timestamp(c['end'])) if closed else None
    if prior is None:meta['intersession_gap_reason']='no_prior_session';return f,meta
    end=pd.Timestamp(prior['end']);assert end<=start<=cut
    meta.update(intersession_gap_prior_session=prior['session'],intersession_gap_prior_end=end,
        intersession_gap_calendar_verified=bool(now['verified'] and prior['verified']))
    f[COLUMNS[1]]=float((start-end).total_seconds()/3600)
    snapshot=daily.get(prior['session']);contract=current.get('contract')
    if snapshot is None:meta['intersession_gap_reason']='prior_snapshot_missing';return f,meta
    assert snapshot['session']==prior['session'] and snapshot['mode']=='globex_open'
    assert pd.Timestamp(snapshot['end'])==end
    meta['intersession_gap_prior_contract']=snapshot.get('contract')
    if not snapshot.get('training_valid'):meta['intersession_gap_reason']='prior_training_invalid';return f,meta
    if contract is None or snapshot.get('contract')!=contract:
        meta['intersession_gap_reason']='contract_mismatch';return f,meta
    # Filter by publication availability before inspecting any numerical prices.
    visible=bars[(bars.contract==contract)&(bars.available_at<=cut)]
    old=visible[(visible.timestamp>=pd.Timestamp(prior['start']))&(visible.available_at<=end)]
    grid=expected_grid(prior)
    pause=pd.Series(False,index=old.index)
    segments=sorted(prior['segments'],key=lambda pair:pair[0])
    for (_,left),(right,_) in zip(segments,segments[1:]):pause|=(old.timestamp>=left)&(old.timestamp<right)
    unexpected=~old.timestamp.isin(grid)&~pause
    old=old[old.timestamp.isin(grid)].sort_values('timestamp',kind='stable')
    if old.timestamp.duplicated().any() or unexpected.any():
        meta['intersession_gap_reason']='prior_duplicate_or_unexpected';return f,meta
    # Compare exact instants, not Arrow/pandas timezone and unit metadata.
    actual_ns=pd.DatetimeIndex(old.timestamp).tz_convert('UTC').as_unit('ns').asi8
    expected_ns=pd.DatetimeIndex(grid).tz_convert('UTC').as_unit('ns').asi8
    if len(old)!=len(grid) or not np.array_equal(actual_ns,expected_ns):
        meta['intersession_gap_reason']='prior_grid_incomplete';return f,meta
    if not (old.available_at==old.timestamp+pd.Timedelta(minutes=5)).all():
        meta['intersession_gap_reason']='prior_availability_invalid';return f,meta
    if not len(old) or old.iloc[-1].timestamp!=end-pd.Timedelta(minutes=5):
        meta['intersession_gap_reason']='prior_end_bar_missing';return f,meta
    first=visible[visible.timestamp==start]
    if len(first)!=1:meta['intersession_gap_reason']='current_open_bar_missing_or_duplicate';return f,meta
    first=first.iloc[0]
    if first.available_at!=start+pd.Timedelta(minutes=5):
        meta['intersession_gap_reason']='current_availability_invalid';return f,meta
    latest=max(old.available_at.max(),first.available_at)
    assert latest<=cut
    meta['intersession_gap_source_latest']=latest;meta['intersession_gap_available_at']=latest
    atr=current.get('atr');opening=first.open;closing=old.iloc[-1].close
    if not all(v is not None and np.isfinite(v) and v>0 for v in [atr,opening,closing]):
        meta['intersession_gap_reason']='invalid_atr_or_boundary_price';return f,meta
    with np.errstate(over='ignore',invalid='ignore'):
        value=(float(opening)-float(closing))/float(atr)
    if not np.isfinite(value):meta['intersession_gap_reason']='numeric_invalid';return f,meta
    f[COLUMNS[0]]=1.;f[COLUMNS[2]]=value;meta['intersession_gap_reason']='available'
    return f,meta


def augment_rows(rows,calendar_records,bars):
    records=calendar_records.to_dict('records') if isinstance(calendar_records,pd.DataFrame) else list(calendar_records)
    assert all(c['session']<'2025-01-01' for c in records)
    assert not len(bars) or bars.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z')
    daily={r['session']:r for r in rows if r['mode']=='globex_open'}
    assert len(daily)==sum(r['mode']=='globex_open' for r in rows)
    # Session-indexed slices avoid repeatedly scanning the whole licensed cache.
    d=bars.copy()
    local=d.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    d['_session']=(local+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    grouped={sid:g.drop(columns='_session') for sid,g in d.groupby('_session',sort=False)}
    by_session={c['session']:c for c in records if c['is_open']};empty=bars.iloc[:0]
    output=[];counts={}
    for row in rows:
        assert not set(row['features'])&set(COLUMNS)
        now=by_session.get(row['session'])
        previous=[c for c in records if c['is_open'] and now is not None and pd.Timestamp(c['end'])<=pd.Timestamp(now['start'])]
        prior=max(previous,key=lambda c:pd.Timestamp(c['end'])) if previous else None
        pieces=[grouped.get(row['session'],empty)]
        if prior is not None:pieces.append(grouped.get(prior['session'],empty))
        features,meta=gap_features(row,records,pd.concat(pieces,ignore_index=True),daily)
        assert not set(meta)&set(row)
        new=copy.deepcopy(row);new['features'].update(features);new.update(meta);output.append(new)
        mode=counts.setdefault(row['mode'],dict(rows=0,available=0,reasons={}))
        mode['rows']+=1;mode['available']+=int(features[COLUMNS[0]]==1.)
        reason=meta['intersession_gap_reason'];mode['reasons'][reason]=mode['reasons'].get(reason,0)+1
    return output,counts
