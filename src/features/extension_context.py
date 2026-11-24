"""Price-path and known-period context; every helper fences its own cutoff."""
import numpy as np
import pandas as pd

PATH_COLUMNS=['path_range','path_position','path_age_high','path_age_low','path_first_high',
    'path_first_low','path_high_updates','path_low_updates','path_rv','path_up_rv','path_down_rv',
    'path_efficiency','path_skew','path_occupancy_high','path_occupancy_low','path_last_hour_return',
    'path_last_hour_rv','path_volume_tail_share','path_close_staleness_hours']
LIQUIDITY_COLUMNS=[f'{p}_{s}' for p in ['prior_day','prior_week','prior_month','week_to_date','month_to_date'] for s in ['high','low','mid']]+[
    'known_range_mean5','known_range_mean20','known_range_ratio5_20','pool_nearest_above','pool_nearest_below','pool_cluster_above','pool_cluster_below']


def path_features(bars,cutoff,start,stop,scale):
    f={k:np.nan for k in PATH_COLUMNS}
    if scale is None or not np.isfinite(scale) or scale<=0:return f,None
    z=bars[(bars.timestamp>=start)&(bars.available_at<=stop)&(bars.available_at<=cutoff)].copy()
    if not len(z):return f,None
    z=z.sort_values('timestamp');high=float(z.high.max());low=float(z.low.min());last=z.iloc[-1]
    duration=max((stop-start).total_seconds(),300)
    highs=z[z.high==high];lows=z[z.low==low]
    dif=z.close.diff();adj=z.timestamp.diff()==pd.Timedelta(minutes=5)
    changes=dif[adj].to_numpy(dtype=float)
    rv=float(np.sqrt(np.sum(changes**2)));up=float(np.sqrt(np.sum(np.maximum(changes,0)**2)))
    dn=float(np.sqrt(np.sum(np.minimum(changes,0)**2)))
    tol=max(.25,.05*scale)
    tail=z[z.available_at>stop-pd.Timedelta(hours=1)]
    td=tail.close.diff()[tail.timestamp.diff()==pd.Timedelta(minutes=5)].to_numpy(dtype=float)
    stdev=float(np.std(changes)) if len(changes) else 0.
    skew=float(np.mean(((changes-np.mean(changes))/stdev)**3)) if stdev>0 else 0.
    f.update(path_range=(high-low)/scale,path_position=(last.close-low)/max(high-low,.25),
        path_age_high=(stop-highs.iloc[-1].available_at).total_seconds()/duration,
        path_age_low=(stop-lows.iloc[-1].available_at).total_seconds()/duration,
        path_first_high=(highs.iloc[0].available_at-start).total_seconds()/duration,
        path_first_low=(lows.iloc[0].available_at-start).total_seconds()/duration,
        path_high_updates=float((z.high>z.high.cummax().shift()).sum())/len(z),
        path_low_updates=float((z.low<z.low.cummin().shift()).sum())/len(z),
        path_rv=rv/scale,path_up_rv=up/scale,path_down_rv=dn/scale,
        path_efficiency=(last.close-z.iloc[0].open)/max(float(np.abs(changes).sum()),.25),path_skew=skew,
        path_occupancy_high=float((z.close>=high-tol).mean()),path_occupancy_low=float((z.close<=low+tol).mean()),
        path_last_hour_return=(tail.iloc[-1].close-tail.iloc[0].open)/scale if len(tail) else np.nan,
        path_last_hour_rv=float(np.sqrt(np.sum(td**2)))/scale,
        path_volume_tail_share=float(tail.volume.sum()/max(float(z.volume.sum()),1)),
        path_close_staleness_hours=(cutoff-last.available_at).total_seconds()/3600)
    return f,last.available_at


def liquidity_features(records,cutoff,session,anchor,scale,observed=None,quant=None,current_contract=None):
    f={k:np.nan for k in LIQUIDITY_COLUMNS}
    if anchor is None or scale is None or not np.isfinite(scale) or scale<=0:return f,None
    # Never aggregate a complete week/month using rows that finish after cutoff.
    past=[p for p in records if p['end']<=cutoff]
    now=pd.Timestamp(session);week=str(now.to_period('W-SUN'));month=session[:7]
    previous_week=str((now-pd.Timedelta(days=7)).to_period('W-SUN'))
    previous_month=str(now.to_period('M')-1)
    buckets={'prior_day':past[-1:] if past else [],
        'prior_week':[p for p in past if p['week']==previous_week],
        'prior_month':[p for p in past if p['month']==previous_month],
        'week_to_date':[p for p in past if p['week']==week],
        'month_to_date':[p for p in past if p['month']==month]}
    levels=[]
    for name,rows in buckets.items():
        if rows and all(p['hod'] is not None and p['lod'] is not None and
            (current_contract is None or p.get('contract')==current_contract) for p in rows):
            hi=max(p['hod'] for p in rows);lo=min(p['lod'] for p in rows)
        elif not rows and name in ['week_to_date','month_to_date'] and observed is not None:
            hi,lo=observed
        else:continue
        if name in ['week_to_date','month_to_date'] and observed is not None:
            hi=max(hi,observed[0]);lo=min(lo,observed[1])
        for side,value in [('high',hi),('low',lo),('mid',(hi+lo)/2)]:
            f[name+'_'+side]=(value-anchor)/scale;levels.append((value-anchor)/scale)
    means={}
    for n in [5,20]:
        rows=past[-n:]
        if len(rows)==n and all(p['hod'] is not None and p['lod'] is not None for p in rows):
            means[n]=np.mean([p['hod']-p['lod'] for p in rows]);f[f'known_range_mean{n}']=means[n]/scale
    if means.get(20,0)>0 and 5 in means:f['known_range_ratio5_20']=means[5]/means[20]
    if quant and quant.get('quant_vwap') is not None and quant.get('quant_sd') is not None:
        v=quant['quant_vwap'];sd=quant['quant_sd']
        if np.isfinite(v) and np.isfinite(sd):levels.extend(v+s*sd for s in [-3,-2,-1,0,1,2,3])
    above=[p for p in levels if p>=0];below=[-p for p in levels if p<=0]
    if above:
        f['pool_nearest_above']=min(above);f['pool_cluster_above']=sum(abs(p-min(above))<=.05 for p in above)
    if below:
        f['pool_nearest_below']=min(below);f['pool_cluster_below']=sum(abs(p-min(below))<=.05 for p in below)
    return f,max((p['end'] for p in past),default=None)
