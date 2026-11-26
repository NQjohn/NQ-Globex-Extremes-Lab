"""Matched signed-gap context controls on unchanged022 Scott geometry."""
import numpy as np
import pandas as pd
from src.features.intersession_gap_v47 import COLUMNS
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle


def check_gap(row):
    for key in ['intersession_gap_prior_end','intersession_gap_current_start',
                'intersession_gap_source_latest','intersession_gap_available_at']:
        if row.get(key) is not None and pd.Timestamp(row[key])>pd.Timestamp(row['cutoff']):
            raise ValueError('Future intersession gap source')
    f=row['features'];flag=f.get(COLUMNS[0]);hours=f.get(COLUMNS[1]);gap=f.get(COLUMNS[2])
    if flag not in (None,0,1):raise ValueError('Binary gap availability required')
    if hours is not None and (not np.isfinite(hours) or hours<0):raise ValueError('Nonnegative closed hours required')
    if flag==1:
        if hours is None or gap is None or not np.isfinite(gap):raise ValueError('Finite signed gap required')
    elif gap is not None:raise ValueError('Unavailable signed gap must be missing')


class GapRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','blank','quality','values'):raise ValueError('Unknown intersession gap context')
        super().__init__([c for c in columns if c not in COLUMNS] if kind=='baseline' else columns,'scott')
        self.kind=kind

    def mask(self,row):
        f=dict(row['features'])
        if self.kind in ('baseline','blank'):
            for key in COLUMNS:f[key]=None
        elif self.kind=='quality' and f.get(COLUMNS[2]) is not None:f[COLUMNS[2]]=0.
        return {**row,'features':f}

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for row in [*history,current]:check_gap(row)
        result=super().forecast([self.mask(r) for r in history],self.mask(current),width_model)
        return {**result,'metadata':{**result['metadata'],'intersession_gap_mode':self.kind,
            'intersession_gap_context_available':current['features'].get(COLUMNS[0])==1,
            'intersession_gap_is_official_settlement':False,'intersession_gap_receipts_certified':False}}
