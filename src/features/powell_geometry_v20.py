"""Research geometry from the personal Powell port; no inferred resting orders."""
import numpy as np
import pandas as pd
from src.features.nahom import powell_events

FAMILIES=['fvg_bull','fvg_bear','ob_bull','ob_bear']
SUFFIXES=['count24','active80','nearest_z','nearest_width','nearest_age','nearest_above','nearest_below']
COLUMNS=['powell_log_bars80','powell_staleness_minutes']+[f'powell_{g}_{s}' for g in FAMILIES for s in SUFFIXES]


def powell_geometry(bars,current):
    f=dict.fromkeys(COLUMNS,np.nan)
    if current['mode']!='midnight':return f,None
    cut=pd.Timestamp(current['cutoff']);atr=current.get('atr');anchor=current.get('anchor')
    if cut.tzinfo is None:raise ValueError('Aware cutoff required')
    if atr is None or anchor is None or not np.isfinite([atr,anchor]).all() or atr<=0:return f,None
    z=bars[(bars.contract==current['contract'])&(bars.timestamp>=cut-pd.Timedelta(hours=80,minutes=10))
        &(bars.available_at<=cut)&(bars.timestamp+pd.Timedelta(minutes=5)<=cut)].sort_values('timestamp').copy()
    if len(z)<3:return f,None
    close=z.timestamp+pd.Timedelta(minutes=5)
    source=z.available_at.where(z.available_at>=close,close).reset_index(drop=True);z=z.reset_index(drop=True)
    d=powell_events(z)
    adjacent=d.timestamp.diff()==pd.Timedelta(minutes=5)
    triple=adjacent&adjacent.shift(1,fill_value=False)
    future_low=np.r_[np.minimum.accumulate(d.low.to_numpy()[::-1])[::-1][1:],np.inf]
    future_high=np.r_[np.maximum.accumulate(d.high.to_numpy()[::-1])[::-1][1:],-np.inf]
    # "Future" here means later CLOSED input bars, all explicitly <=current cutoff.
    high=d.high.to_numpy();low=d.low.to_numpy()
    prior_high=np.r_[np.nan,high[:-1]];prior_low=np.r_[np.nan,low[:-1]]
    present=d.timestamp>=cut-pd.Timedelta(hours=80)
    f['powell_log_bars80']=float(np.log1p(present.sum()))
    f['powell_staleness_minutes']=(cut-source.iloc[-1]).total_seconds()/60
    for family in FAMILIES:
        form,side=family.split('_');bull=side=='bull'
        flag=d[f'{side}_{form}'].to_numpy()&(triple.to_numpy() if form=='fvg' else adjacent.to_numpy())
        lower=d.fvg_low.to_numpy() if form=='fvg' else prior_low
        upper=d.fvg_high.to_numpy() if form=='fvg' else prior_high
        center=(lower+upper)/2
        # Source OB flags supply no zone coordinates: preceding full bar range
        # is OUR explicit geometry, not a claim about original Powell drawings.
        full=(future_low<=lower) if bull else (future_high>=upper)
        active=flag&present.to_numpy()&~full
        f[f'powell_{family}_count24']=float(np.sum(flag&(d.timestamp>=cut-pd.Timedelta(hours=24)).to_numpy()))
        f[f'powell_{family}_active80']=float(active.sum())
        ids=np.flatnonzero(active)
        if not len(ids):continue
        dist=(center[ids]-anchor)/atr
        j=int(ids[np.argmin(np.abs(dist))]);distance=float((center[j]-anchor)/atr)
        used=source.iloc[max(0,j-(2 if form=='fvg' else 1)):j+1].max()
        f[f'powell_{family}_nearest_z']=distance
        f[f'powell_{family}_nearest_width']=float((upper[j]-lower[j])/atr)
        f[f'powell_{family}_nearest_age']=(cut-used).total_seconds()/(80*3600)
        above=dist[dist>=0];below=dist[dist<=0]
        f[f'powell_{family}_nearest_above']=float(above.min()) if len(above) else np.nan
        f[f'powell_{family}_nearest_below']=float(below.max()) if len(below) else np.nan
    return f,source.max()
