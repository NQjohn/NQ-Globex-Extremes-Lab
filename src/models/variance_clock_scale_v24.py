"""Publication-time variance-clock normalization; original caps and ATR preserved."""
import numpy as np
import pandas as pd
from src.models.extension_distributions import MonthlyDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle


def clock_scale(row,kind):
    if kind not in ('atr','clock','updated'):raise ValueError('Unknown frozen clock scale')
    if kind=='atr':return 1.,False
    features=row['features'];sigma=features.get('clock_expected_sigma')
    if sigma is None or not np.isfinite(sigma) or sigma<=0:return 1.,True
    missing=False
    if kind=='updated':
        ratio=features.get('clock_prefix_ratio')
        if ratio is None or not np.isfinite(ratio) or ratio<0:ratio=1.;missing=True
        # Equal weight on prior variance rate and prefix variance-rate surprise.
        sigma=sigma*np.sqrt((1.+np.clip(ratio,.25,4.))/2.)
    return float(np.clip(sigma,.05,4.)),missing


class ClockDistribution:
    def __init__(self,columns,kind):
        if kind not in ('atr','clock','updated'):raise ValueError('Unknown frozen clock scale')
        self.kind=kind;self.model=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)

    def samples(self,history,current,min_train=60):
        cut=pd.Timestamp(current['cutoff'])
        if current['mode']!='midnight' or current['session']>='2025-01-01':raise ValueError('Final reserve or wrong mode')
        if any(pd.Timestamp(p['end'])>cut for p in history):raise ValueError('Future labels')
        if any(p['session']>='2025-01-01' for p in history):raise ValueError('Final reserve history')
        for p in [*history,current]:
            if p.get('feature_source_latest') is not None and pd.Timestamp(p['feature_source_latest'])>pd.Timestamp(p['cutoff']):
                raise ValueError('Future source feature')
        factor,missing=clock_scale(current,self.kind)
        scales=[clock_scale(p,self.kind) for p in history]
        scaled=[{**p,'atr':p['atr']*s} for p,(s,_) in zip(history,scales)]
        query={**current,'atr':current['atr']*factor}
        y,w,prob,meta=self.model.samples(scaled,query,min_train)
        # Selector always sees original ATR units, never a changed zone width.
        return y*factor,w,prob,{**meta,'variance_clock_scale':self.kind,
            'variance_clock_factor':factor,'variance_clock_missing_current':missing,
            'variance_clock_missing_history':sum(m for s,m in scales)}


class VarianceClockRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        super().__init__(columns,'scott')
        self.model=ClockDistribution(columns,kind)
