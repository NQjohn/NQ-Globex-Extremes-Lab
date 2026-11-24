"""Publication-time support alignment using known prefix extrema only."""
from math import ceil,floor


def align_to_observed(hod_zone,lod_zone,observed,tick=.25):
    if observed is None:return hod_zone,lod_zone
    high,low=observed;h=list(hod_zone);l=list(lod_zone)
    known_high=ceil(high/tick)*tick;known_low=floor(low/tick)*tick
    if h[0]<known_high:
        delta=known_high-h[0];h=[v+delta for v in h]
    if l[1]>known_low:
        delta=l[1]-known_low;l=[v-delta for v in l]
    return tuple(h),tuple(l)


def observed_only(observed,cap,tick=.25):
    high,low=observed;span=floor(cap/tick)*tick
    a=ceil(high/tick)*tick;b=floor(low/tick)*tick
    return (a,a+span),(b-span,b)
