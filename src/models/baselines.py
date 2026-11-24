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


def predict(history, anchor, scale, cap, kind="atr_median", observed=None):
    """History columns: normalized HOD, LOD distances from publication anchor."""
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
