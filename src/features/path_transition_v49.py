"""Causal archive components for observed same-contract path transitions."""
import numpy as np
import pandas as pd
from scripts.audit_path_transition_feasibility_v49 import blocks_for


def calendar_blocks(header,calendar_record):return blocks_for(header,calendar_record)


def observed_block(bars,block,contract):
    """Fence metadata first; read numerical OHLC only after exact-grid admission."""
    end=pd.Timestamp(block['end']);start=pd.Timestamp(block['start'])
    d=bars[(bars.contract==contract)&(bars.timestamp>=start)&(bars.timestamp<end)&(bars.available_at<=end)]
    grid=pd.date_range(start,end-pd.Timedelta(minutes=5),freq='5min')
    if d.timestamp.duplicated().any():return None,'duplicate_timestamp'
    d=d.sort_values('timestamp',kind='stable')
    actual=pd.DatetimeIndex(d.timestamp).tz_convert('UTC').as_unit('ns').asi8
    target=grid.tz_convert('UTC').as_unit('ns').asi8
    if len(d)!=len(grid) or not np.array_equal(actual,target):return None,'incomplete_or_non_grid'
    if not (d.available_at==d.timestamp+pd.Timedelta(minutes=5)).all():return None,'availability_not_barend'
    values=d[['open','high','low','close']].to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values<=0).any():return None,'invalid_prices'
    o,h,l,c=values.T
    if (h<np.maximum(o,c)).any() or (l>np.minimum(o,c)).any() or (h<l).any():return None,'incoherent_OHLC'
    return dict(open=float(o[0]),high=float(h.max()),low=float(l.min()),close=float(c[-1]),
        source_latest=d.available_at.max()),None


def known_initial(header,bars,initial_block):
    result=dict(available=False,reason=None,signature=initial_block['signature'],source_latest=None)
    price,reason=observed_block(bars,initial_block,header.get('contract'))
    if reason:result['reason']=reason;return result
    result['source_latest']=price['source_latest'];atr=header.get('atr')
    if atr is None or not np.isfinite(atr) or atr<=0:result['reason']='invalid_ATR';return result
    prefix=[header.get('anchor'),*(header.get('observed') or [None,None])]
    if len(prefix)!=3 or any(v is None for v in prefix) or not np.isfinite(prefix).all() or (np.asarray(prefix)<=0).any():
        result['reason']='invalid_prefix_snapshot';return result
    if price['close']!=header['anchor']:result['reason']='anchor_mismatch';return result
    if price['high']>header['observed'][0] or price['low']<header['observed'][1]:result['reason']='prefix_mismatch';return result
    with np.errstate(over='ignore',invalid='ignore',divide='ignore'):
        C=(price['close']-price['open'])/atr;U=(price['high']-price['open'])/atr;D=(price['open']-price['low'])/atr
    with np.errstate(over='ignore',invalid='ignore'):valid=np.isfinite([C,U,D,U+D]).all()
    if not valid:result['reason']='nonfinite_normalization';return result
    result.update(available=True,reason=None,C=C,U=U,D=D,
        close=price['close'],high=price['high'],low=price['low'])
    return result


def closed_future(header,bars,blocks,initial,training_valid):
    result=dict(available_at=header['end'],training_valid=bool(training_valid),complete=False,reason=None,blocks=[])
    if not initial['available']:result['reason']='initial_invalid';return result
    if not training_valid:result['reason']='training_invalid';return result
    atr=header['atr'];previous_close=initial['close']
    for block in blocks:
        price,reason=observed_block(bars,block,header.get('contract'))
        if reason:result['reason']=reason;return result
        with np.errstate(over='ignore',invalid='ignore',divide='ignore'):
            G=(price['open']-previous_close)/atr;C=(price['close']-price['open'])/atr
            U=(price['high']-price['open'])/atr;D=(price['open']-price['low'])/atr
        with np.errstate(over='ignore',invalid='ignore'):valid=np.isfinite([G,C,U,D,U+D]).all()
        if not valid:result['reason']='nonfinite_normalization';return result
        result['blocks'].append(dict(signature=block['signature'],G=G,C=C,U=U,D=D,source_latest=price['source_latest']))
        previous_close=price['close']
    result.update(complete=True,reason=None)
    return result


def make_archive_row(row,calendar_record,bars):
    if row['mode']!='midnight' or row['session']>='2025-01-01':raise ValueError('Wrong mode or final reserve')
    header={key:row.get(key) for key in ['session','mode','contract','cutoff','end','anchor','atr','observed','feature_source_latest']}
    if pd.Timestamp(header['end'])!=pd.Timestamp(calendar_record['end']):raise ValueError('Calendar end mismatch')
    blocks=calendar_blocks(header,calendar_record)
    initial=known_initial(header,bars,blocks[0])
    # Initial is built independently before any future/training-valid inspection.
    future=closed_future(header,bars,blocks[1:],initial,row.get('training_valid',False))
    return dict(header=header,known_initial=initial,calendar=dict(future_blocks=blocks[1:]),private_future=future)
