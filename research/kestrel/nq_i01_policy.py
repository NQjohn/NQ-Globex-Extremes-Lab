"""Irreversible first-event state; accepts no final extreme or future label."""
from copy import deepcopy
import numpy as np

METHODS=['first_rejection','effort_rejection','matched_running_extreme']


def hour_normalizers(history,start):
    past=history[-20:]
    if any(r['end']>=start for r in past):raise ValueError('Unclosed normalizer source')
    norm={};counts={}
    for hour in range(24):
        values=[r['volumes'][hour] for r in past if hour in r['volumes']];counts[hour]=len(values)
        norm[hour]=float(np.median(values)) if len(values)>=10 and np.median(values)>0 else None
    return norm,counts


class PolicyState:
    def __init__(self,session_end):
        self.cutoff=session_end-3600
        self.signals={m:{} for m in METHODS}

    def step(self,events,time,current_close,observed_high,observed_low):
        if time>self.cutoff:return
        for side in ['H','L']:
            eligible=[e for e in events if e['side']==side and e['status']=='confirmed' and e['available_at']==time]
            for method in METHODS[:2]:
                if side in self.signals[method]:continue
                choices=eligible if method=='first_rejection' else [e for e in eligible if e.get('effort_ratio') is not None and e['effort_ratio']>=1.5 and e['body_fraction']<=.25]
                if not choices:continue
                e=min(choices,key=lambda e:e['horizon'])
                r=dict(side=side,emitted_at=time,center=float(e['wick']),current_close=float(current_close),event=deepcopy(e))
                self.signals[method][side]=r
                if method=='effort_rejection':
                    self.signals['matched_running_extreme'][side]={**deepcopy(r),'center':float(observed_high if side=='H' else observed_low)}
        assert all(len(v)<=2 for v in self.signals.values())
