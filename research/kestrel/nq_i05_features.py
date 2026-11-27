"""Minute prefix only. No final target/first/current-day-quality parameter."""
import math
import numpy as np
import pandas as pd


def build_candidates(values,expected,start,end,scale,norms):
    # timestamp,O,H,L,C,V,available_at; one row per expected minute, NaNs for absent rows.
    assert len(values)==len(expected) and np.all(np.diff(expected)>0)
    candidates=[];clock={};first={};high=low=opening=None;last={};broken=False;invalid=0
    for t,row in zip(expected,values):
        pub=float(t+60)
        if pub>end-3600:break
        valid=bool(np.isfinite(row).all() and row[0]==t and row[6]==pub and row[5]>=0 and row[2]>=max(row[1],row[4]) and row[3]<=min(row[1],row[4]) and row[2]>=row[3])
        if not valid:broken=True;invalid+=1
        if broken:continue
        if opening is None:opening=float(row[1])
        if high is None or row[2]>=high:high=float(row[2]);last['H']=pub
        if low is None or row[3]<=low:low=float(row[3]);last['L']=pub
        stamp=pd.Timestamp(pub,unit='s',tz='UTC').tz_convert('America/New_York');hour=pd.Timestamp(t,unit='s',tz='UTC').tz_convert('America/New_York').hour
        normalizer=norms.get(hour);ratio=float(row[5]/normalizer) if normalizer is not None and np.isfinite(normalizer) and normalizer>0 else None
        for side,center in [('H',high),('L',low)]:
            distance=abs(center-float(row[4]))
            if distance>20+1e-8:continue
            features=None;reason=None
            if scale is None or not np.isfinite(scale) or scale<=0:reason='invalid_D20'
            else:
                angle=2*math.pi*(stamp.hour*60+stamp.minute)/1440;extension=center-opening if side=='H' else opening-center
                features=[(pub-start)/(end-start),(pub-last[side])/(end-start),distance/scale,extension/scale,math.log1p(ratio) if ratio is not None else 0.,float(ratio is not None),math.sin(angle),math.cos(angle),0.]
                if not np.isfinite(features).all():features=None;reason='nonfinite_features'
            r=dict(side=side,emitted_at=pub,center=center,current_close=float(row[4]),event=dict(kind='minute_near_running_extreme'),features=features,feature_reason=reason,last_observed_extreme_available_at=last[side])
            candidates.append(r)
            if side not in first:first[side]=r.copy()
            if stamp.hour==12 and stamp.minute==0:clock[side]=r.copy()
    return candidates,first,clock,dict(prefix_broken=broken,invalid_or_absent_before_cutoff=invalid)
