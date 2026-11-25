"""Six ordered, fully closed hourly prefixes; no cross-contract aggregation."""
import numpy as np
import pandas as pd

SUFFIXES=['return','range','high_z','low_z','close_z','rv','volume_share','efficiency']
COLUMNS=[f'prefix_h{i}_{s}' for i in range(6) for s in SUFFIXES]


def hourly_prefix(bars,current):
    out={k:np.nan for k in COLUMNS}
    if current['mode']!='midnight': return out,None
    cut=pd.Timestamp(current['cutoff']); atr=current.get('atr'); anchor=current.get('anchor')
    if atr is None or anchor is None or not np.isfinite(atr) or atr<=0: return out,None
    start=cut-pd.Timedelta(hours=6)
    z=bars[(bars.contract==current['contract'])&(bars.timestamp>=start)
        &(bars.bar_end<=cut)&(bars.available_at<=cut)].sort_values('timestamp')
    if z.empty: return out,None
    total=float(z.volume.sum())
    for i in range(6):
        begin=start+pd.Timedelta(hours=i); end=begin+pd.Timedelta(hours=1)
        a=z[(z.timestamp>=begin)&(z.bar_end<=end)]
        expected=pd.date_range(begin,periods=12,freq='5min')
        if len(a)!=12 or not np.array_equal(a.timestamp.to_numpy(),expected.to_numpy()): continue
        if not (a.bar_end.to_numpy()==(expected+pd.Timedelta(minutes=5)).to_numpy()).all(): continue
        prices=a.close.to_numpy(dtype=float)
        moves=np.diff(np.r_[float(a.iloc[0].open),prices])
        net=prices[-1]-float(a.iloc[0].open)
        vals=[net/atr,(a.high.max()-a.low.min())/atr,
            (a.high.max()-anchor)/atr,(a.low.min()-anchor)/atr,(prices[-1]-anchor)/atr,
            np.sqrt(np.sum(moves*moves))/atr,
            float(a.volume.sum())/total if total>0 else np.nan,
            net/max(float(np.abs(moves).sum()),.25)]
        out.update({f'prefix_h{i}_{s}':float(v) for s,v in zip(SUFFIXES,vals)})
    return out,z.available_at.max()
