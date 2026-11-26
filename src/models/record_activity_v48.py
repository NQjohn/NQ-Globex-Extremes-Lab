"""Matched record-activity context on original022 forest and Scott placement."""
import numpy as np
import pandas as pd
from src.features.record_activity_v48 import COLUMNS
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle


def check_activity(row):
    for key in ['record_activity_source_latest','record_activity_available_at']:
        if row.get(key) is not None and pd.Timestamp(row[key])>pd.Timestamp(row['cutoff']):
            raise ValueError('Future record activity source')
    f=row['features'];flag=f.get(COLUMNS[0]);coverage=f.get(COLUMNS[1]);level=f.get(COLUMNS[2]);concentration=f.get(COLUMNS[3])
    if flag not in (None,0,1):raise ValueError('Binary record activity availability required')
    if coverage is not None and (not np.isfinite(coverage) or not 0<=coverage<=1):raise ValueError('Zero-one coverage required')
    if flag==1:
        if coverage!=1 or level is None or not np.isfinite(level) or not 0<=level<=1:raise ValueError('Complete finite activity level required')
        if concentration is None:
            if level!=0:raise ValueError('Positive activity concentration required')
        elif not np.isfinite(concentration) or not -1e-12<=concentration<=71+1e-12:raise ValueError('Finite bounded concentration required')
    elif level is not None or concentration is not None:raise ValueError('Unavailable activity values must be missing')


class RecordActivityRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','blank','quality','values'):raise ValueError('Unknown record activity context')
        super().__init__([c for c in columns if c not in COLUMNS] if kind=='baseline' else columns,'scott');self.kind=kind

    def mask(self,row):
        f=dict(row['features'])
        if self.kind in ('baseline','blank'):
            for key in COLUMNS:f[key]=None
        elif self.kind=='quality':
            for key in COLUMNS[2:]:
                if f.get(key) is not None:f[key]=0.
        return {**row,'features':f}

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for row in [*history,current]:check_activity(row)
        result=super().forecast([self.mask(r) for r in history],self.mask(current),width_model)
        return {**result,'metadata':{**result['metadata'],'record_activity_mode':self.kind,
            'record_activity_context_available':current['features'].get(COLUMNS[0])==1,
            'record_activity_is_transaction_count':False,'record_activity_unique_seconds_certified':False,
            'record_activity_receipts_certified':False}}
