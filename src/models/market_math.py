"""Frozen experimental scale forecasts; simulated paths are predictions, not data."""
import numpy as np
from src.models.extension_distributions import target_pairs,states,MonthlyDistribution


def scale_value(row,key):
    v=row['features'].get(key)
    ok=v is not None and np.isfinite(v) and v>0
    return float(v) if ok else 1.,not ok


class MathDistribution:
    def __init__(self,kind):
        self.kind=kind
        rng=np.random.default_rng(271828)
        self.normal=rng.normal(size=(512,288))
        self.mixture=np.sqrt(2/rng.chisquare(4,size=512))

    def samples(self,history,current,min_train=60):
        if any(p['end']>current['cutoff'] for p in history):raise ValueError('Future training labels')
        if self.kind=='scale_neighbors':
            h=history[-252:];sigma,fallback=scale_value(current,'ewma94')
            prior=np.asarray([scale_value(p,'ewma94')[0] for p in h])
            y=target_pairs(h)/prior[:,None]*sigma
            weight=np.ones(len(y))/len(y)
        else:
            h=history
            key='gjr_sigma' if self.kind=='brownian_t4' else 'ewma94'
            sigma,fallback=scale_value(current,key)
            share=current['features'].get('clock_remaining_share')
            if share is None or not np.isfinite(share):
                share=1. if current['mode']=='globex_open' else 17/23
                fallback=True
            # Finite-grid Brownian extrema in variance time. t4 is a shared
            # path-level inverse-chi-square scale mixture, NOT t4 iid ticks.
            paths=np.cumsum(self.normal,axis=1)/np.sqrt(288)
            if self.kind=='brownian_t4':paths=paths*self.mixture[:,None]
            high=np.maximum(paths.max(axis=1),0)*sigma*np.sqrt(max(share,0))
            low=np.minimum(paths.min(axis=1),0)*sigma*np.sqrt(max(share,0))
            if current['mode']=='midnight':
                known_h=(current['observed'][0]-current['anchor'])/current['atr']
                known_l=(current['observed'][1]-current['anchor'])/current['atr']
                y=np.column_stack([np.maximum(high-known_h,0),np.maximum(known_l-low,0)])
            else:y=np.column_stack([high,low])
            weight=np.ones(len(y))/len(y)
        prob=np.bincount(states(y),weights=weight,minlength=4) if current['mode']=='midnight' else None
        metadata=dict(training_samples=len(h),training_latest_end=max(p['end'] for p in h),
            model_fit_cutoff=current['cutoff'],calibration_samples=0,fallback=fallback,
            simulated_predictive_paths=self.kind!='scale_neighbors',scale_policy=self.kind)
        return y,weight,prob,metadata


class ScaledLeafDistribution:
    """Use causal volatility to normalize targets, leaving the width cap alone."""
    def __init__(self,columns,key,manage_threads=True):
        if key not in ['ewma94','gjr_sigma','har_range','mad20']:raise ValueError('Unknown frozen target scale')
        self.key=key
        self.model=MonthlyDistribution(columns,'leaf_forest',manage_threads=manage_threads)

    def samples(self,history,current,min_train=60):
        factor,missing=scale_value(current,self.key)
        scales=[scale_value(p,self.key) for p in history]
        scaled=[{**p,'atr':p['atr']*s[0]} for p,s in zip(history,scales)]
        query={**current,'atr':current['atr']*factor}
        y,w,prob,metadata=self.model.samples(scaled,query,min_train)
        # Runner projects in the ORIGINAL ATR units; convert back explicitly.
        meta=dict(metadata,target_scale=self.key,target_scale_factor=factor,
            target_scale_missing_train=sum(s[1] for s in scales),
            fallback=metadata['fallback'] or missing)
        return y*factor,w,prob,meta
