"""Matched controls for the last closed session's phase variance shares."""
import numpy as np
import pandas as pd
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.models.joint_density_v9 import JointDensityDistribution

SHARES=('prior_phase_00_0930_share','prior_phase_0930_1600_share','prior_phase_1600_end_share')
AVAILABLE='prior_phase_available';FIELDS=(AVAILABLE,*SHARES)


def check_prior_context(row):
    for field in ['prior_phase_source_end','prior_phase_source_latest','prior_phase_available_at']:
        if row.get(field) is not None and pd.Timestamp(row[field])>pd.Timestamp(row['cutoff']):
            raise ValueError('Future prior-phase source context')
    flag=row['features'].get(AVAILABLE)
    if flag not in (None,0,1):raise ValueError('Binary prior-phase availability required')
    values=[row['features'].get(k) for k in SHARES]
    if flag==1:
        if row.get('prior_phase_source_contract') is not None and row.get('contract') is not None and row['prior_phase_source_contract']!=row['contract']:
            raise ValueError('Prior-phase source contract mismatch')
        if any(v is None or not np.isfinite(v) or v<0 or v>1 for v in values) or sum(values)>1+1e-12:
            raise ValueError('Valid prior-phase shares required when available')
    elif any(v is not None and np.isfinite(v) for v in values):
        raise ValueError('Unavailable prior-phase shares must stay missing')


class PriorPhaseRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','blank','availability','values'):raise ValueError('Unknown frozen prior-phase context')
        super().__init__([c for c in columns if c not in FIELDS] if kind=='baseline' else columns,'scott')
        self.kind=kind

    def mask(self,row):
        f=dict(row['features'])
        if self.kind in ('baseline','blank'):
            for k in FIELDS:f[k]=None
        elif self.kind=='availability':
            for k in SHARES:
                value=f.get(k)
                f[k]=0. if value is not None and np.isfinite(value) else None
        return {**row,'features':f}

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for row in [*history,current]:check_prior_context(row)
        result=super().forecast([self.mask(r) for r in history],self.mask(current),width_model)
        return {**result,'metadata':{**result['metadata'],'prior_phase_mode':self.kind,
            'prior_phase_share_policy':'last_closed_same_contract_full_session_log_RV_phase_shares',
            'prior_phase_known_share_values_zero_in_availability':self.kind=='availability',
            'prior_phase_context_available':bool(current['features'].get(AVAILABLE)==1)}}
