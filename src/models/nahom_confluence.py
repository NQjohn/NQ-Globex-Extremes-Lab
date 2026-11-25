"""Fixed, causal geometric hypotheses for the designated Nahom rebuilds."""
import numpy as np
import pandas as pd
from src.features.nahom import powell_events


def powell_levels(bars, seconds=300):
    z = powell_events(bars, seconds)
    records = []
    for flag, side, price in [('bull_ob', 'lod', z.low.shift()),
                              ('bear_ob', 'hod', z.high.shift()),
                              ('bull_fvg', 'lod', z.fvg_ce),
                              ('bear_fvg', 'hod', z.fvg_ce)]:
        mask = z[flag].to_numpy()
        for value, timestamp in zip(price.to_numpy()[mask], z.available_at[mask]):
            records.append(dict(side=side, price=float(value), kind=flag,
                                available_at=timestamp))
    return sorted(records, key=lambda r: (r['available_at'], r['kind'], r['price']))


def completed_ranges(bars):
    """Exact default ATP window on 5m bars; no imputed or partial ranges."""
    wall = bars.timestamp.dt.tz_convert('America/Chicago')
    z = bars.loc[wall.dt.hour >= 20].copy()
    z['night'] = wall.loc[z.index].dt.strftime('%Y-%m-%d')
    out = []
    for night, g in z.groupby('night'):
        start = pd.Timestamp(night, tz='America/Chicago')+pd.Timedelta(hours=20)
        grid = pd.date_range(start, periods=48, freq='5min').tz_convert('UTC')
        if len(g) == 48 and set(g.timestamp) == set(grid):
            out.append(dict(high=float(g.high.max()), low=float(g.low.min()),
                            available_at=start+pd.Timedelta(hours=4)))
    return out


def centers(kind, overnight, events, cutoff, cap, lookback_hours=24, max_age_hours=80):
    """Returns centers plus latest input time; never consumes outcome labels.

    Gate abstentions remain failures in all-session coverage. Snap shifts only
    when same-side Powell level is within half the permitted width. Rank chooses
    one of the two ATP ratios by nearest Powell distance, ties favor 1.5.
    """
    cutoff = pd.Timestamp(cutoff)
    known = [r for r in overnight if r['available_at'] <= cutoff and
             cutoff-r['available_at'] <= pd.Timedelta(hours=max_age_hours)]
    recent = [r for r in events if cutoff-pd.Timedelta(hours=lookback_hours) < r['available_at'] <= cutoff]
    if kind not in {'atp_control', 'powell_only', 'atp_powell_gate', 'atp_powell_snap', 'atp_powell_rank'}:
        raise ValueError('Unknown hypothesis')
    r = max(known, key=lambda v: v['available_at']) if known else None
    out = {}; used = []
    if kind != 'powell_only' and r is None:
        return None, None
    for side in ['hod', 'lod']:
        same = [v for v in recent if v['side'] == side]
        if kind == 'powell_only':
            if not same: return None, None
            v = same[-1]; out[side] = v['price']; used.append(v['available_at'])
            continue
        base = r['high'] if side == 'hod' else r['low']
        sign = 1 if side == 'hod' else -1
        price = base+sign*1.5*(r['high']-r['low'])
        used.append(r['available_at'])
        if same and kind != 'atp_control':
            ratios = [1.5, 2.] if kind == 'atp_powell_rank' else [1.5]
            options = [(abs(v['price']-(base+sign*a*(r['high']-r['low']))), a, -v['available_at'].value, v)
                       for a in ratios for v in same]
            delta, a, _, v = min(options, key=lambda t: t[:3])
            if delta <= cap/2:
                price = v['price'] if kind == 'atp_powell_snap' else base+sign*a*(r['high']-r['low'])
                used.append(v['available_at'])
            elif kind == 'atp_powell_gate': return None, None
        elif kind == 'atp_powell_gate': return None, None
        out[side] = price
    return out, max(used)
