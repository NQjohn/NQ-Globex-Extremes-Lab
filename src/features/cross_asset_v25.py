"""Partial cross-asset context. Local M1 bid bars, assumed 60s delivery lag."""
import numpy as np
import pandas as pd

SYMBOLS=('EURUSD','XAUUSD','GER40')
NAMES=('return_360_bps','return_60_bps','rv_360_bps','range_360_bps',
       'position_360','coverage_360','staleness_minutes')
COLUMNS=tuple(f'cross_{s.lower()}_{k}' for s in SYMBOLS for k in NAMES)
LAG_SECONDS=60


def cross_asset_features(bars,cutoff,symbol):
    if symbol not in SYMBOLS:raise ValueError('Unapproved cross asset')
    cut=pd.Timestamp(cutoff)
    if cut.tzinfo is None:raise ValueError('Naive publication timestamp')
    if cut>=pd.Timestamp('2025-01-01',tz='UTC'):raise ValueError('Final reserve closed')
    prefix=f'cross_{symbol.lower()}_';f={prefix+k:np.nan for k in NAMES}
    # M1 timestamp is the bar OPEN. No midnight-start bar or incomplete minute.
    available=bars.index+pd.Timedelta(minutes=1,seconds=LAG_SECONDS)
    z=bars[(bars.index>=cut-pd.Timedelta(hours=6))&(available<=cut)].copy()
    if not len(z):return f,None
    if z.index.tz is None or z.index.has_duplicates or not z.index.is_monotonic_increasing:
        raise ValueError('Invalid cross-asset time index')
    # Select only needed OHLC fields; spread and volume never enter the design.
    z=z[['open','high','low','close']]
    a=z.to_numpy(dtype=float)
    if not np.isfinite(a).all() or (a<=0).any() or (z.high<z.low).any() or (z.high<z[['open','close']].max(axis=1)).any() or (z.low>z[['open','close']].min(axis=1)).any():
        raise ValueError('Invalid cross-asset OHLC')
    latest=z.index[-1]+pd.Timedelta(minutes=1,seconds=LAG_SECONDS)
    stale=(cut-latest).total_seconds()/60
    # 359 possible starts with a full minute and60s assumed delivery lag.
    f[prefix+'coverage_360']=len(z)/359
    f[prefix+'staleness_minutes']=stale
    if len(z)<20 or stale>10:return f,latest
    high=float(z.high.max());low=float(z.low.min());last=float(z.close.iloc[-1])
    inc=np.log(z.close).diff();adj=z.index.to_series().diff()==pd.Timedelta(minutes=1)
    tail=z[z.index>=cut-pd.Timedelta(hours=1)]
    f.update({prefix+'return_360_bps':float(np.log(last/z.open.iloc[0])*1e4),
        prefix+'rv_360_bps':float(np.sqrt(np.sum(inc[adj]**2))*1e4),
        prefix+'range_360_bps':float(np.log(high/low)*1e4),
        prefix+'position_360':(last-low)/(high-low) if high>low else .5,
        prefix+'return_60_bps':float(np.log(tail.close.iloc[-1]/tail.open.iloc[0])*1e4) if len(tail)>=20 else np.nan})
    return f,latest
