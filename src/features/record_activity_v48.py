"""Observed OHLCV1s record activity, never transaction counts or order flow."""
import copy
import numpy as np
import pandas as pd

COLUMNS=['record_activity_available','record_activity_coverage','record_activity_level','record_activity_concentration']


def activity_features(row,bars):
    """Read only source timestamps, contract and record counts, never prices/labels."""
    sid=row['session'];cut=pd.Timestamp(row['cutoff'])
    if sid>='2025-01-01':raise ValueError('Final reserve is closed')
    f=dict(zip(COLUMNS,[0.,None,None,None]))
    meta=dict(record_activity_source_latest=None,record_activity_available_at=None,
        record_activity_observed_slots=0,record_activity_expected_slots=None,
        record_activity_reason='no_current_closed_prefix')
    if row['mode']!='midnight':return f,meta
    start=cut-pd.Timedelta(hours=6)
    grid=pd.date_range(start,cut-pd.Timedelta(minutes=5),freq='5min')
    assert len(grid)==72
    meta['record_activity_expected_slots']=72
    # Fence source rows before accessing their numeric record counts.
    d=bars[(bars.contract==row.get('contract'))&(bars.timestamp>=start)&(bars.timestamp<cut)
        &(bars.available_at<=cut)&(bars.timestamp+pd.Timedelta(minutes=5)<=cut)].copy()
    on_grid=d.timestamp.isin(grid)
    observed=d.loc[on_grid,'timestamp'].nunique()
    f[COLUMNS[1]]=float(observed/72);meta['record_activity_observed_slots']=int(observed)
    if len(d):
        latest=d.available_at.max();meta['record_activity_source_latest']=latest;meta['record_activity_available_at']=latest
        assert latest<=cut
    if d.timestamp.duplicated().any():meta['record_activity_reason']='duplicate_timestamp';return f,meta
    if not on_grid.all():meta['record_activity_reason']='non_grid_timestamp';return f,meta
    if not (d.available_at==d.timestamp+pd.Timedelta(minutes=5)).all():
        meta['record_activity_reason']='availability_not_barend';return f,meta
    d=d.sort_values('timestamp',kind='stable')
    if len(d)!=72 or not np.array_equal(pd.DatetimeIndex(d.timestamp).tz_convert('UTC').as_unit('ns').asi8,
                                        grid.tz_convert('UTC').as_unit('ns').asi8):
        meta['record_activity_reason']='incomplete_grid';return f,meta
    counts=d.printed_seconds.to_numpy(dtype=float)
    if not (np.isfinite(counts)&(counts>=0)&(counts<=300)&(counts==np.floor(counts))).all():
        meta['record_activity_reason']='invalid_record_count';return f,meta
    total=float(np.sum(counts));level=total/(72*300)
    concentration=72*float(np.sum(counts*counts))/(total*total)-1 if total>0 else None
    f.update(dict(zip(COLUMNS,[1.,f[COLUMNS[1]],level,concentration])))
    meta['record_activity_reason']='available' if total>0 else 'available_zero_total_concentration_unknown'
    return f,meta


def augment_rows(rows,bars):
    assert not len(bars) or bars.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z')
    # Preserve original licensed source; only these four metadata/count columns enter.
    d=bars[['timestamp','available_at','contract','printed_seconds']].copy()
    local=d.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    d['_session']=(local+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups={sid:g.drop(columns='_session') for sid,g in d.groupby('_session',sort=False)}
    output=[];counts={}
    for row in rows:
        assert not set(row['features'])&set(COLUMNS)
        features,meta=activity_features(row,groups.get(row['session'],d.iloc[:0]))
        assert not set(row)&set(meta)
        result=copy.deepcopy(row);result['features'].update(features);result.update(meta);output.append(result)
        mode=counts.setdefault(row['mode'],dict(rows=0,available=0,reasons={}))
        mode['rows']+=1;mode['available']+=int(features[COLUMNS[0]]==1.)
        reason=meta['record_activity_reason'];mode['reasons'][reason]=mode['reasons'].get(reason,0)+1
    return output,counts
