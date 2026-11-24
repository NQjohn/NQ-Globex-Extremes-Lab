"""Conservatively lagged public VXN/VIX factors; historical vintages uncertified."""
import numpy as np
import pandas as pd

IV_COLUMNS=['log_vxn','vxn_vix_ratio','vxn_change5','vxn_gk','vxn_yz','vxn_har','iv_age_days']

def prepare_iv(data):
    d=data.copy();d['observation_date']=pd.to_datetime(d.observation_date)
    if (d.observation_date>=pd.Timestamp('2025-01-01')).any():raise ValueError('External feature date fence')
    for k in ['VXNCLS','VIXCLS']:d[k]=pd.to_numeric(d[k],errors='coerce')
    d=d.dropna(subset=['VXNCLS','VIXCLS']).sort_values('observation_date')
    if d.observation_date.duplicated().any():raise ValueError('Duplicate IV date')
    # Two business dates plus 18h, not a claim of exact historical release times.
    dates=d.observation_date+pd.offsets.BDay(2)+pd.Timedelta(hours=18)
    d['available_at']=dates.dt.tz_localize('America/New_York').dt.tz_convert('UTC')
    d['change5']=np.log(d.VXNCLS/d.VXNCLS.shift(5))
    return d

def iv_snapshot(d,cutoff,anchor,scale,features):
    past=d[d.available_at<=cutoff]
    f={k:np.nan for k in IV_COLUMNS}
    if not len(past):return f,None,None
    last=past.iloc[-1]
    f.update(log_vxn=np.log(last.VXNCLS),vxn_vix_ratio=last.VXNCLS/last.VIXCLS,
        vxn_change5=last.change5,iv_age_days=(cutoff-last.available_at).total_seconds()/86400)
    har=features.get('kestrel_har')
    if anchor and scale and har is not None and np.isfinite(har) and har>0:
        sigma=har*scale/anchor
        m=np.exp(-5.336721041096)*last.VXNCLS**1.032*sigma**(-.479)
        for k in ['gk','yz','har']:
            value=features.get('kestrel_'+k)
            if value is not None and np.isfinite(value):f['vxn_'+k]=value*m
    return f,last.available_at,last.observation_date.strftime('%Y-%m-%d')
