"""Matched controls for initial annual planned BEA dates, not actual releases."""
import numpy as np
import pandas as pd
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

KNOWN='planned_bea_known'
VALUES=tuple(f'planned_bea_{family}_{suffix}' for family in ('GDP','PIO') for suffix in ('today','days_until','days_since'))
FIELDS=(KNOWN,*VALUES)


def check_planned_context(row):
    if row.get('planned_bea_source_known_at') is not None and pd.Timestamp(row['planned_bea_source_known_at'])>pd.Timestamp(row['cutoff']):
        raise ValueError('Future planned-BEA source context')
    flag=row['features'].get(KNOWN)
    if flag not in (None,0,1):raise ValueError('Binary planned-BEA known flag required')
    for key in VALUES:
        value=row['features'].get(key)
        if flag==1:
            if key.endswith('_today'):
                if value is None or not np.isfinite(value) or value not in (0,1):raise ValueError('Binary initial-planned-date flag required')
            elif value is not None and (not np.isfinite(value) or not 0<=value<=31):
                raise ValueError('Within-year planned-date distances capped31 required')
        elif value is not None:raise ValueError('Unknown planned-BEA inputs must remain missing')


class PlannedBEARectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','blank','availability','calendar'):raise ValueError('Unknown frozen planned-BEA context')
        super().__init__([c for c in columns if c not in FIELDS] if kind=='baseline' else columns,'scott')
        self.kind=kind

    def mask(self,row):
        features=dict(row['features'])
        if self.kind in ('baseline','blank'):
            for key in FIELDS:features[key]=None
        elif self.kind=='availability':
            for key in VALUES:
                value=features.get(key)
                features[key]=0. if value is not None and np.isfinite(value) else None
        return {**row,'features':features}

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for row in [*history,current]:check_planned_context(row)
        result=super().forecast([self.mask(r) for r in history],self.mask(current),width_model)
        return {**result,'metadata':{**result['metadata'],'planned_bea_mode':self.kind,
            'planned_bea_initial_planned_dates_only':True,
            'planned_bea_exact_historical_pdf_bytes_certified':False,
            'planned_bea_context_known':bool(current['features'].get(KNOWN)==1)}}
