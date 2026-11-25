"""Separate advance-calendar features; all listed dates require known edition."""
import numpy as np
import pandas as pd

KINDS=['CPI','NFP','PPI']
COLUMNS=['advance_bls_known']+[f'advance_{k}_{s}' for k in KINDS for s in ['today','days_until','days_since']]


def advance_features(session,cutoff,schedules):
    d=pd.Timestamp(session).normalize();cut=pd.Timestamp(cutoff)
    f=dict.fromkeys(COLUMNS,np.nan);f['advance_bls_known']=0.
    cfg=schedules['bls'].get(str(d.year))
    if cfg is None:return f,None
    known=pd.Timestamp(cfg['conservative_known_at'])
    if known>cut:return f,None
    f['advance_bls_known']=1.
    for kind in KINDS:
        dates=[pd.Timestamp(year=d.year,month=m,day=day) for m,day in enumerate(cfg[kind],1)]
        future=[(v-d).days for v in dates if v>=d];past=[(d-v).days for v in dates if v<=d]
        f[f'advance_{kind}_today']=float(d in dates)
        f[f'advance_{kind}_days_until']=float(min(min(future),31)) if future else np.nan
        f[f'advance_{kind}_days_since']=float(min(min(past),31)) if past else np.nan
    return f,known
