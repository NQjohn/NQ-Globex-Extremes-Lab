"""Research ports of the designated Nahom rebuilds, not historical originals.

Input bars must be one outright contract, complete and in timestamp order.
Never group across a rollover. Outputs become known at bar close.
"""
import numpy as np
import pandas as pd


def powell_events(bars, seconds=300):
    """Closed-bar OB and strong-third-candle FVG; no resting-order inference."""
    if seconds <= 0:
        raise ValueError('Positive bar duration required')
    d = bars.copy()
    if not d.timestamp.is_monotonic_increasing or d.timestamp.duplicated().any():
        raise ValueError('Ordered unique timestamps required')
    if 'contract' in d and d.contract.nunique() > 1:
        raise ValueError('Reset state at contract change')
    o, h, l, c = (d[k] for k in ['open', 'high', 'low', 'close'])
    strong = (c-o).abs() > (h-l)*.5
    d['bull_ob'] = (c.shift() < o.shift()) & (c > h.shift())
    d['bear_ob'] = (c.shift() > o.shift()) & (c < l.shift())
    d['bull_fvg'] = strong & (l > h.shift(2))
    d['bear_fvg'] = strong & (h < l.shift(2)) & ~d.bull_fvg
    d['fvg_low'] = np.where(d.bull_fvg, h.shift(2), np.where(d.bear_fvg, h, np.nan))
    d['fvg_high'] = np.where(d.bull_fvg, l, np.where(d.bear_fvg, l.shift(2), np.nan))
    d['fvg_ce'] = (d.fvg_low+d.fvg_high)/2
    d['available_at'] = d.timestamp + pd.Timedelta(seconds=seconds)
    return d


def atp_levels(high, low, bar_count, available_at, cutoff):
    """Completed overnight range only. Caller verifies full range coverage.

    Default reference window is 20:00–00:00 America/Chicago, hence completion
    at 01:00 New York. No partial-window substitution at midnight.
    """
    end, cut = pd.Timestamp(available_at), pd.Timestamp(cutoff)
    if end.tzinfo is None or cut.tzinfo is None:
        raise ValueError('Timezone-aware availability required')
    if end > cut or bar_count <= 1:
        return None
    if not np.isfinite([high, low]).all() or high < low:
        raise ValueError('Invalid overnight range')
    r = high-low
    return {'upper_1_5': high+1.5*r, 'upper_2': high+2*r,
            'lower_1_5': low-1.5*r, 'lower_2': low-2*r,
            'available_at': end.isoformat()}
