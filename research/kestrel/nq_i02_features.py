"""Publication-only nine-feature interface; no final target or day event count."""
from copy import deepcopy
import math
import numpy as np
import pandas as pd


def candidate(side,event,time,start,end,scale,observed,last_seen,current_close,complete):
    if event['available_at']!=time or event['reference_available_at']>event['sweep_start']:raise ValueError('Noncausal event')
    center=float(observed[side]);features=None;reason=None
    if not complete:reason='incomplete_prefix'
    elif scale is None or not np.isfinite(scale) or scale<=0:reason='invalid_D20'
    else:
        if last_seen[side]>time:raise ValueError('Future observed-extreme age')
        distance=center-current_close if side=='H' else current_close-center
        extension=center-event['reference'] if side=='H' else event['reference']-center
        ratio=event.get('effort_ratio');known=ratio is not None and np.isfinite(ratio) and ratio>=0
        stamp=pd.Timestamp(time,unit='s',tz='UTC').tz_convert('America/New_York');angle=2*math.pi*(stamp.hour*60+stamp.minute)/1440
        features=[(time-start)/(end-start),(time-last_seen[side])/(end-start),distance/scale,extension/scale,
                  math.log1p(ratio) if known else 0.,float(known),math.sin(angle),math.cos(angle),event['horizon']/4]
        if not np.isfinite(features).all():features=None;reason='nonfinite_features'
    return dict(side=side,emitted_at=float(time),center=center,current_close=float(current_close),event=deepcopy(event),features=features,feature_reason=reason,last_observed_extreme_available_at=last_seen[side])
