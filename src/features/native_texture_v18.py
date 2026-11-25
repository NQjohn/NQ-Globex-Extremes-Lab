"""Closed 5s OHLCV texture, explicitly not transaction flow or book depth."""
import numpy as np
import pandas as pd

LAG_SECONDS=60
SUFFIXES=['coverage','signed_candle_volume','close_location_volume','rv','bipower_gap_share',
          'return_lag1','sign_reversal','adjacent_efficiency','volume_near_high',
          'volume_near_low','top_decile_bar_volume','return_skew','rv_last15_share',
          'zero_candle_share','mean_bar_range','log_bar_volume']
COLUMNS=[f'native_{h}h_{s}' for h in [1,6] for s in SUFFIXES]


def native_texture(bars,current):
    f=dict.fromkeys(COLUMNS,np.nan)
    if current['mode']!='midnight':return f,None
    atr=current.get('atr');cut=pd.Timestamp(current['cutoff'])
    if cut.tzinfo is None or bars.timestamp.dt.tz is None:raise ValueError('Timezone-aware native timestamps required')
    if atr is None or not np.isfinite(atr) or atr<=0:return f,None
    z=bars[(bars.contract==current['contract'])&(bars.session==current['session'])].copy()
    z['assumed_available_at']=z.timestamp+pd.Timedelta(seconds=5+LAG_SECONDS)
    z=z[(z.timestamp>=cut-pd.Timedelta(hours=6))&(z.assumed_available_at<=cut)].sort_values('timestamp')
    if z.timestamp.duplicated().any():raise ValueError('Duplicate native timestamps')
    if z.empty:return f,None
    for hours in [1,6]:
        a=z[z.timestamp>=cut-pd.Timedelta(hours=hours)]
        prefix=f'native_{hours}h_';f[prefix+'coverage']=len(a)/(hours*720)
        if len(a)<120:continue
        c=a.close.to_numpy(dtype=float);o=a.open.to_numpy(dtype=float)
        hi=a.high.to_numpy(dtype=float);lo=a.low.to_numpy(dtype=float);v=a.volume.to_numpy(dtype=float)
        if not np.isfinite(np.r_[c,o,hi,lo,v]).all() or (v<0).any():raise ValueError('Invalid native OHLCV')
        time=a.timestamp.astype('datetime64[ns, UTC]').astype('int64').to_numpy();adj=np.diff(time)==pd.Timedelta(seconds=5).value
        d=np.diff(c)/atr;r=d[adj]
        if len(r)<60:continue
        total=v.sum();rv2=float(r@r);pair=adj[1:]&adj[:-1]
        x=d[:-1][pair];y=d[1:][pair]
        bp=float(np.pi/2*np.sum(np.abs(x*y)))
        denom=float(np.sqrt((x@x)*(y@y)))
        active=(x!=0)&(y!=0)
        location=(2*c-hi-lo)/np.maximum(hi-lo,.25)
        near=max(.25,.05*atr)
        tail=(a.timestamp.iloc[1:]>=cut-pd.Timedelta(minutes=15)).to_numpy()
        sd=float(np.std(r));mean=float(np.mean(r))
        vals=dict(signed_candle_volume=float(np.sum(np.sign(c-o)*v)/total) if total>0 else np.nan,
            close_location_volume=float(np.sum(location*v)/total) if total>0 else np.nan,
            rv=np.sqrt(rv2),bipower_gap_share=max(rv2-bp,0)/max(rv2,1e-20),
            return_lag1=float(x@y)/denom if denom>0 else np.nan,
            sign_reversal=float(np.mean(x[active]*y[active]<0)) if active.any() else np.nan,
            adjacent_efficiency=float(np.sum(r)/max(np.abs(r).sum(),1e-20)),
            volume_near_high=float(v[c>=hi.max()-near].sum()/total) if total>0 else np.nan,
            volume_near_low=float(v[c<=lo.min()+near].sum()/total) if total>0 else np.nan,
            top_decile_bar_volume=float(np.sort(v)[-max(1,int(np.ceil(len(v)*.1))):].sum()/total) if total>0 else np.nan,
            return_skew=float(np.mean(((r-mean)/sd)**3)) if sd>0 else 0.,
            rv_last15_share=float(np.sum(d[adj&tail]**2)/max(rv2,1e-20)),
            zero_candle_share=float(np.mean(c==o)),mean_bar_range=float(np.mean(hi-lo)/atr),
            log_bar_volume=float(np.log1p(np.mean(v))))
        f.update({prefix+k:v for k,v in vals.items()})
    return f,z.assumed_available_at.max()
