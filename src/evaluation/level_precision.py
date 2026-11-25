"""Point-level diagnostics separate from fixed-zone joint coverage."""
import numpy as np
import pandas as pd


def precision(rows, tolerances=(1, 2, 3, 5, 10, 25)):
    errors = {side: [] for side in ['hod', 'lod']}
    pairs = []
    for r in rows:
        pair = []
        for side in errors:
            z = r.get(side+'_zone'); truth = r.get(side)
            error = abs(truth-sum(z)/2) if z is not None and truth is not None else np.inf
            pair.append(error)
            if np.isfinite(error): errors[side].append(error)
        pairs.append(pair)
    a = np.asarray(pairs)
    summary = {}
    for t in tolerances:
        h, l = a[:, 0] <= t, a[:, 1] <= t
        summary[str(t)] = dict(hod_count=int(h.sum()), lod_count=int(l.sum()),
            joint_count=int((h & l).sum()), joint_rate=float((h & l).mean()))
    return dict(denominator=len(rows), within_points=summary,
        absolute_center_error_quantiles={side: np.quantile(v, [.25, .5, .75, .9]).tolist() if v else None
                                         for side, v in errors.items()})


def reaction_bounds(bars, level, side, anchor, target=10., horizon_minutes=30):
    """First approach contact, 5s OHLC bounds; no fill or exact MAE assertion.

    bars start after publication and end by session close, same contract only.
    A target in the contact candle has unknown ordering. Lower adverse bound
    excludes the first target candle; upper includes it. Missing print intervals
    are not interpolated, and horizons ending at close are censored.
    """
    h, l, c = (bars[k].to_numpy() for k in ['high', 'low', 'close'])
    if not len(h): return {'status': 'no_bars'}
    prev = np.r_[anchor, c[:-1]]
    contact = (l <= level) & (h >= level) & (prev <= level if side == 'hod' else prev >= level)
    indices = np.flatnonzero(contact)
    if not len(indices): return {'status': 'no_approach_touch'}
    i = indices[0]
    times = bars.timestamp
    # A gap opening beyond the level can place the candle's adverse extreme
    # before its first observable contact. Do not claim its MAE as post-contact.
    if (bars.open.iloc[i] > level if side == 'hod' else bars.open.iloc[i] < level):
        return dict(contact_at=times.iloc[i].isoformat(), level=level, side=side,
                    status='gap_contact_order_ambiguous')
    end = times.iloc[i]+pd.Timedelta(minutes=horizon_minutes)
    stop = int(times.searchsorted(end, side='right'))
    adverse = np.maximum((h if side == 'hod' else -l)[i:stop] - (level if side == 'hod' else -level), 0.)
    favorable = level-l[i:stop] if side == 'hod' else h[i:stop]-level
    hit = np.flatnonzero(favorable >= target)
    base = dict(contact_at=times.iloc[i].isoformat(), level=level, side=side)
    if len(hit) and hit[0] == 0:
        return dict(**base, status='contact_bar_order_ambiguous')
    if len(hit):
        j = hit[0]
        return dict(**base, status='reaction_observed',
                    adverse_lower=float(adverse[:j].max()), adverse_upper=float(adverse[:j+1].max()))
    status = 'censored_at_session_end' if times.iloc[-1] < end else 'no_reaction_in_horizon'
    return dict(**base, status=status, adverse_lower=float(adverse.max()), adverse_upper=float(adverse.max()))
