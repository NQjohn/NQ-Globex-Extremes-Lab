import numpy as np
from src.prediction.zones import zone


def maximum_mass(values, cap):
    """Exact marginal empirical optimum on a 0.25 grid, deterministic ties."""
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if not len(x):
        raise ValueError("No training targets")
    ticks = int(np.floor(cap / .25))
    # Each sample enters a grid interval at ceil(sample/tick)-width.
    lower = np.unique(np.ceil(x / .25) * .25 - ticks * .25)
    ordered = np.sort(x)
    counts = np.searchsorted(ordered, lower + ticks * .25, side="right") - np.searchsorted(ordered, lower, side="left")
    lo = lower[int(np.argmax(counts))]
    return float(lo), float(lo + ticks * .25)


def joint_maximum_mass(points,cap,observed=None):
    """Exact maximum-count fixed-width rectangle on paired projected samples.

    Observed extrema censor predictive samples, never labels or saved zones.
    Ties use ascending grid starts; no random fitting or future observations.
    """
    x=np.asarray(points,dtype=float).copy()
    if x.ndim!=2 or x.shape[1]!=2 or not len(x) or not np.isfinite(x).all():
        raise ValueError('Finite paired historical samples required')
    if observed is not None:
        x[:,0]=np.maximum(x[:,0],observed[0])
        x[:,1]=np.minimum(x[:,1],observed[1])
    ticks=int(np.floor(cap/.25)); span=ticks*.25
    starts=np.unique(np.ceil(x[:,0]/.25)*.25-span)
    # Sweep H starts and increment contiguous candidate-L ranges. This is the
    # same exact rectangle optimum without sorting the L subset for every H.
    lowers=np.unique(np.ceil(x[:,1]/.25)*.25-span)
    order=np.argsort(x[:,0],kind='stable'); x=x[order]
    first=np.searchsorted(lowers,x[:,1]-span,side='left')
    last=np.searchsorted(lowers,x[:,1],side='right')
    origins=np.searchsorted(lowers,np.ceil(x[:,1]/.25)*.25-span)
    counts=np.zeros(len(lowers),dtype=np.int64)
    active_starts=np.zeros(len(lowers),dtype=np.int64)
    left=right=0; best=None; best_count=-1
    for lo in starts:
        while right<len(x) and x[right,0]<=lo+span:
            counts[first[right]:last[right]]+=1
            active_starts[origins[right]]+=1
            right+=1
        while left<right and x[left,0]<lo:
            counts[first[left]:last[left]]-=1
            active_starts[origins[left]]-=1
            left+=1
        candidate_counts=np.where(active_starts>0,counts,-1)
        j=int(np.argmax(candidate_counts)); count=int(candidate_counts[j])
        if count<0:
            continue
        if count>best_count:
            best_count=count
            lower=float(lowers[j])
            best=((float(lo),float(lo+span)),(lower,lower+span))
    if best is None:
        return ((float(starts[0]),float(starts[0]+span)),(float(lowers[0]),float(lowers[0]+span)))
    return best


def predict(history, anchor, scale, cap, kind="atr_median", observed=None):
    """History columns: normalized HOD, LOD distances from publication anchor."""
    if kind in {'joint_clipped_mass','conditional_joint_mass'}:
        return joint_maximum_mass(anchor+np.asarray(history)*scale,cap,observed)
    if kind == "atr_half":
        centers = anchor + .5 * scale, anchor - .5 * scale
        zones = [zone(c, cap) for c in centers]
    elif kind in {"atr_median", "empirical_mass"}:
        if kind == "atr_median":
            zones = [zone(anchor + np.median(history[:, j]) * scale, cap) for j in (0, 1)]
        else:
            zones = [maximum_mass(anchor + history[:, j] * scale, cap) for j in (0, 1)]
    else:
        raise ValueError("Unknown baseline")
    if observed is not None:
        # Only exclude impossible future HOD/LOD candidates; never move after publication.
        from math import ceil, floor
        hi, low = observed
        h, l = zones
        if h[1] < hi:
            upper = ceil(hi / .25) * .25
            h = (upper - (h[1] - h[0]), upper)
        if l[0] > low:
            lower = floor(low / .25) * .25
            l = (lower, lower + (l[1] - l[0]))
        zones = [h, l]
    return zones
