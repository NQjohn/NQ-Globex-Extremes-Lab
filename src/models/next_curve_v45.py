"""Matched controls for observed current-prefix cross-maturity bar proxies."""
import numpy as np
import pandas as pd
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

AVAILABLE='next_curve_available'
QUALITY=('next_curve_pair_fraction','next_curve_bucket_age_minutes')
VALUES=('next_curve_last_gap_atr','next_curve_mean_gap_atr','next_curve_gap_change_atr','next_curve_log_paired_volume_ratio')
FIELDS=(AVAILABLE,*QUALITY,*VALUES)


def check_curve_context(row):
    for key in ['next_curve_source_latest','next_curve_source_available_at']:
        if row.get(key) is not None and pd.Timestamp(row[key])>pd.Timestamp(row['cutoff']):
            raise ValueError('Future next-curve source context')
    f=row['features'];flag=f.get(AVAILABLE)
    if flag not in (None,0,1):raise ValueError('Binary next-curve availability required')
    fraction=f.get(QUALITY[0]);age=f.get(QUALITY[1])
    if fraction is not None and (not np.isfinite(fraction) or not 0<=fraction<=1):raise ValueError('Aligned pair fraction in zero-one required')
    if age is not None and (not np.isfinite(age) or age<0):raise ValueError('Nonnegative source bucket age required')
    if flag==1:
        if fraction is None or fraction<=0 or age is None:raise ValueError('Observed alignment quality required when available')
        for key in VALUES[:2]:
            if f.get(key) is None or not np.isfinite(f[key]):raise ValueError('Finite observed last/mean gaps required')
        for key in VALUES[2:]:
            if f.get(key) is not None and not np.isfinite(f[key]):raise ValueError('Optional drift/paired-volume inputs must be finite')
    elif any(f.get(key) is not None for key in VALUES):raise ValueError('Unavailable curve values must remain missing')


class NextCurveRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','blank','quality','values'):raise ValueError('Unknown frozen next-curve context')
        super().__init__([c for c in columns if c not in FIELDS] if kind=='baseline' else columns,'scott')
        self.kind=kind

    def mask(self,row):
        features=dict(row['features'])
        if self.kind in ('baseline','blank'):
            for key in FIELDS:features[key]=None
        elif self.kind=='quality':
            for key in VALUES:
                value=features.get(key);features[key]=0. if value is not None and np.isfinite(value) else None
        return {**row,'features':features}

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for row in [*history,current]:check_curve_context(row)
        result=super().forecast([self.mask(r) for r in history],self.mask(current),width_model)
        return {**result,'metadata':{**result['metadata'],'next_curve_mode':self.kind,
            'next_curve_context_available':bool(current['features'].get(AVAILABLE)==1),
            'next_curve_within_5s_bucket_proxy':True,'next_curve_assumed_delay_seconds':60,
            'next_curve_receipts_certified':False,'next_curve_security_master_certified':False}}
